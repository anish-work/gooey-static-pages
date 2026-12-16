#!/usr/bin/env node
// Load every page the way gooey.ai serves it (scripts/proxy_preview.py) and compare it with master.
//
//   npm run build
//   node scripts/compare_pages.mjs --check-only                    # dist/ only, no screenshots: the smoke test CI runs
//   node scripts/compare_pages.mjs --phase phase-1                  # every route, master against dist/
//   node scripts/compare_pages.mjs --phase phase-1 sovereignty language/kinyarwanda
//
// Every route (each index.html in dist/) is loaded through the proxy imitation with and without its trailing slash,
// as a logged-in user. A load has a problem when the page throws an uncaught exception, or logs a console error or
// makes a request that fails or answers 4xx/5xx on the site itself (the proxy or the CDN); when the proxy found no
// <!-- GOOEY-BASE-HREF --> to replace; or when, in the HTML it served, the name it swapped in for >Login< is not in the
// header: #siteHeader (scripts/site_header.py's header) or #megaHeader (the MegaMenu).
// Problems fail the run. The same failures from other hosts (Google Fonts, Font Awesome) are printed as notes: they
// explain a screenshot difference, but a third party's outage shouldn't fail the check.
//
// Comparing (without --check-only), each load also happens on --base's version of the site (git archive of the ref,
// origin/master by default): its tree as it is when it has no build step (master), or its Astro build when it has one
// (a ref on the migration branch, such as the commit before a phase), at 1440x900 and 375x812. Each
// pair is screenshotted with lazy images loaded eagerly, after scrolling through the page (so scroll-triggered reveals
// have run) and waiting for its images to decode, with CSS animations stopped. review/<phase>/ gets a
// base | branch | difference image per pair, and report.md with the share of pixels that differ. Canvas and WebGL
// animations (the sovereignty globe) keep running, so they can differ between two loads of the same page; pages
// taller than 16000px are cut there.

import { execFileSync, spawn } from "node:child_process";
import {
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { chromium } from "playwright";

const REPO = fileURLToPath(new URL("..", import.meta.url));
const DIST = join(REPO, "dist");
const USER = "Proxy Preview";
// Pages with no Login link and no header, until Phase 4 of docs/astro-migration.md decides otherwise.
const NO_HEADER = /^research\/papers\//;
const VIEWPORTS = {
  desktop: { width: 1440, height: 900 },
  phone: { width: 375, height: 812 },
};
const MAX_HEIGHT = 16000;

const { values: opts, positionals } = parseArgs({
  options: {
    "check-only": { type: "boolean", default: false },
    phase: { type: "string" },
    base: { type: "string", default: "origin/master" },
    jobs: { type: "string", default: "4" },
  },
  allowPositionals: true,
});
if (!opts["check-only"] && !opts.phase) {
  console.error(
    "give --phase <name> (screenshots go to review/<name>/), or --check-only",
  );
  process.exit(2);
}

function allRoutes(site) {
  return readdirSync(site, { recursive: true })
    .filter((f) => f === "index.html" || f.endsWith("/index.html"))
    .map((f) => dirname(f))
    .sort();
}

// What a checkout serves: its tree as it is before the move to Astro (master), or its build once it has one. The
// archive has no node_modules, so the build uses this checkout's; a base whose package-lock.json differs from this
// one's may build differently, so that is refused.
function builtSite(tree) {
  if (!existsSync(join(tree, "astro.config.mjs"))) return tree;
  if (
    readFileSync(join(tree, "package-lock.json"), "utf8") !==
    readFileSync(join(REPO, "package-lock.json"), "utf8")
  ) {
    throw new Error(
      `${opts.base} pins other dependencies than this checkout (package-lock.json); build it yourself`,
    );
  }
  symlinkSync(join(REPO, "node_modules"), join(tree, "node_modules"), "dir");
  execFileSync(
    process.execPath,
    [join(tree, "node_modules/astro/bin/astro.mjs"), "build", "--silent"],
    { cwd: tree, stdio: "inherit" },
  );
  return join(tree, "dist");
}

// Start scripts/proxy_preview.py on free ports; resolves to its proxy and CDN origins.
function serve(folder) {
  const proc = spawn(
    "python3",
    [
      join(REPO, "scripts/proxy_preview.py"),
      folder,
      "--port",
      "0",
      "--cdn-port",
      "0",
      "--user",
      USER,
    ],
    { stdio: ["ignore", "pipe", "inherit"] },
  );
  return new Promise((resolve, reject) => {
    proc.once("exit", (code) =>
      reject(new Error(`proxy_preview.py exited (${code})`)),
    );
    proc.stdout.once("data", (line) => {
      const [, proxy, , cdn] = String(line).trim().split(" ");
      resolve({ proxy, cdn, stop: () => proc.kill() });
    });
  });
}

// Open route through a server; returns the page, and the problems and notes seen while loading it.
async function load(context, server, route, slash) {
  const page = await context.newPage();
  const problems = [];
  const notes = [];
  const own = (url) =>
    !url || url.startsWith(server.proxy) || url.startsWith(server.cdn);
  const report = (url, message) => (own(url) ? problems : notes).push(message);
  page.on("console", (m) => {
    if (m.type() === "error")
      report(m.location().url, `console error: ${m.text()}`);
  });
  page.on("pageerror", (e) =>
    problems.push(`uncaught exception: ${e.message}`),
  );
  page.on("response", (r) => {
    if (r.status() >= 400) report(r.url(), `HTTP ${r.status()}: ${r.url()}`);
  });
  page.on("requestfailed", (r) => {
    // ERR_ABORTED: the page itself cancelled the request (a media preload replaced by another, say)
    if (r.failure()?.errorText !== "net::ERR_ABORTED")
      report(r.url(), `request failed (${r.failure()?.errorText}): ${r.url()}`);
  });
  const response = await page.goto(
    `${server.proxy}/${route}${slash ? "/" : ""}`,
    { waitUntil: "load", timeout: 60_000 },
  );
  await page
    .waitForLoadState("networkidle", { timeout: 15_000 })
    .catch(() => {});
  // The HTML as the proxy served it, before page scripts ran (sovereignty removes the swapped-in name on purpose).
  const html = await response.text();
  if (!html.includes("window.__gtagCalls"))
    problems.push("the proxy found no <!-- GOOEY-BASE-HREF --> to replace");
  const header = await page.evaluate((html) => {
    const doc = new DOMParser().parseFromString(html, "text/html");
    const found =
      doc.getElementById("siteHeader") ?? doc.getElementById("megaHeader");
    return found?.textContent ?? null;
  }, html);
  if (header === null) {
    if (!NO_HEADER.test(route))
      problems.push("no header (#siteHeader or #megaHeader)");
  } else if (!header.includes(`Hi, ${USER}`)) {
    problems.push("the proxy swapped >Login< somewhere other than the header");
  }
  return { page, problems, notes };
}

// Scroll to the bottom and back so scroll-triggered reveals and lazy images run, then screenshot the whole page.
async function screenshot(page) {
  // A lazy image loads only once it is scrolled near, so one can still be empty when the screenshot is taken.
  await page.evaluate(() =>
    document.querySelectorAll('img[loading="lazy"]').forEach((img) => {
      img.loading = "eager";
    }),
  );
  // Instant: pages with html { scroll-behavior: smooth } would otherwise animate each step, the next step would cancel
  // it, and the page would never get far enough down for its scroll reveals to run.
  await page.evaluate(async () => {
    for (
      let y = 0;
      y < document.documentElement.scrollHeight;
      y += innerHeight / 2
    ) {
      scrollTo({ top: y, behavior: "instant" });
      await new Promise((r) => setTimeout(r, 40));
    }
    scrollTo({ top: 0, behavior: "instant" });
  });
  await page
    .waitForLoadState("networkidle", { timeout: 10_000 })
    .catch(() => {});
  // Wait for the images on screen to decode (hidden ones, such as other carousel slides, may never load).
  await page.evaluate(() =>
    Promise.race([
      Promise.all(
        [...document.images]
          .filter((img) => img.getClientRects().length)
          .map((img) => img.decode().catch(() => {})),
      ),
      new Promise((resolve) => setTimeout(resolve, 10_000)),
    ]),
  );
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);
  const height = await page.evaluate(
    () => document.documentElement.scrollHeight,
  );
  const width = page.viewportSize().width;
  const clip =
    height > MAX_HEIGHT ? { x: 0, y: 0, width, height: MAX_HEIGHT } : undefined;
  return {
    png: await page.screenshot({
      fullPage: true,
      animations: "disabled",
      clip,
    }),
    height,
  };
}

// base | branch | difference (differing pixels red over a faded base), as a JPEG, and the share of pixels that differ.
async function difference(page, a, b) {
  return page.evaluate(
    async ([a, b]) => {
      const image = async (b64) =>
        createImageBitmap(
          await (await fetch(`data:image/png;base64,${b64}`)).blob(),
        );
      const [ia, ib] = await Promise.all([image(a), image(b)]);
      const w = Math.max(ia.width, ib.width);
      const h = Math.max(ia.height, ib.height);
      const pixels = (img) => {
        const ctx = new OffscreenCanvas(w, h).getContext("2d");
        ctx.drawImage(img, 0, 0);
        return ctx.getImageData(0, 0, w, h).data;
      };
      const [pa, pb] = [pixels(ia), pixels(ib)];
      const out = new OffscreenCanvas(w * 3, h);
      const ctx = out.getContext("2d");
      ctx.drawImage(ia, 0, 0);
      ctx.drawImage(ib, w, 0);
      const diff = ctx.createImageData(w, h);
      let differing = 0;
      for (let i = 0; i < pa.length; i += 4) {
        const same =
          pa[i] === pb[i] &&
          pa[i + 1] === pb[i + 1] &&
          pa[i + 2] === pb[i + 2] &&
          pa[i + 3] === pb[i + 3];
        if (!same) differing++;
        const grey = 255 - (255 - (pa[i] + pa[i + 1] + pa[i + 2]) / 3) * 0.25;
        diff.data.set(same ? [grey, grey, grey, 255] : [255, 0, 0, 255], i);
      }
      ctx.putImageData(diff, w * 2, 0);
      const jpeg = await new Promise((resolve) => {
        const reader = new FileReader();
        out.convertToBlob({ type: "image/jpeg", quality: 0.8 }).then((blob) => {
          reader.onload = () => resolve(reader.result.split(",")[1]);
          reader.readAsDataURL(blob);
        });
      });
      return { percent: (100 * differing) / (w * h), jpeg };
    },
    [a.toString("base64"), b.toString("base64")],
  );
}

async function pool(tasks, jobs, run) {
  const results = [];
  let next = 0;
  await Promise.all(
    Array.from({ length: jobs }, async () => {
      while (next < tasks.length) {
        const i = next++;
        results[i] = await run(tasks[i]);
      }
    }),
  );
  return results;
}

async function main() {
  const routes = positionals.length
    ? positionals.map((r) => r.replace(/^\/+|\/+$/g, ""))
    : allRoutes(DIST);
  const branch = await serve(DIST);
  const servers = [branch];
  const browser = await chromium.launch();
  let failed = 0;
  try {
    if (opts["check-only"]) {
      const context = await browser.newContext({ viewport: VIEWPORTS.desktop });
      const tasks = routes.flatMap((route) =>
        [false, true].map((slash) => ({ route, slash })),
      );
      await pool(tasks, Number(opts.jobs), async ({ route, slash }) => {
        const label = `/${route}${slash ? "/" : ""}`;
        try {
          const { page, problems, notes } = await load(
            context,
            branch,
            route,
            slash,
          );
          await page.close();
          if (problems.length) failed++;
          console.log(
            `${problems.length ? "FAIL" : "ok  "} ${label}` +
              problems.map((p) => `\n  ${p}`).join("") +
              notes.map((n) => `\n  note: ${n}`).join(""),
          );
        } catch (e) {
          failed++;
          console.log(`FAIL ${label}\n  ${e.message.split("\n")[0]}`);
        }
      });
      console.log(
        `${tasks.length - failed} of ${tasks.length} loads ok (${routes.length} routes, with and without the trailing slash)`,
      );
      return;
    }

    const out = join(REPO, "review", opts.phase);
    const baseSite = join(out, "base-site");
    rmSync(out, { recursive: true, force: true });
    mkdirSync(baseSite, { recursive: true });
    execFileSync("tar", ["-x", "-C", baseSite], {
      input: execFileSync("git", ["archive", opts.base], {
        cwd: REPO,
        maxBuffer: 2 ** 31,
      }),
    });
    const base = await serve(builtSite(baseSite));
    servers.push(base);
    const tasks = routes.flatMap((route) =>
      Object.keys(VIEWPORTS).flatMap((viewport) =>
        [false, true].map((slash) => ({ route, viewport, slash })),
      ),
    );
    const rows = await pool(
      tasks,
      Number(opts.jobs),
      async ({ route, viewport, slash }) => {
        const label = `/${route}${slash ? "/" : ""} ${viewport}`;
        const context = await browser.newContext({
          viewport: VIEWPORTS[viewport],
        });
        try {
          const a = await load(context, base, route, slash);
          const b = await load(context, branch, route, slash);
          const [shotA, shotB] = [
            await screenshot(a.page),
            await screenshot(b.page),
          ];
          const { percent, jpeg } = await difference(
            a.page,
            shotA.png,
            shotB.png,
          );
          const file = `${route.replaceAll("/", "__")}.${viewport}${slash ? ".slash" : ""}.jpg`;
          writeFileSync(join(out, file), Buffer.from(jpeg, "base64"));
          if (b.problems.length) failed++;
          const cut =
            Math.max(shotA.height, shotB.height) > MAX_HEIGHT
              ? ` (cut at ${MAX_HEIGHT}px)`
              : "";
          const remarks = [
            ...b.problems.map((p) => `branch: ${p}`),
            ...a.problems.map((p) => `master: ${p}`),
            ...b.notes.map((n) => `branch note: ${n}`),
            ...a.notes.map((n) => `master note: ${n}`),
          ];
          console.log(
            `${b.problems.length ? "FAIL" : "ok  "} ${label}: ${percent.toFixed(3)}% of pixels differ${cut}` +
              remarks.map((r) => `\n  ${r}`).join(""),
          );
          return {
            label,
            percent,
            file,
            heights: [shotA.height, shotB.height],
            remarks,
          };
        } catch (e) {
          failed++;
          console.log(`FAIL ${label}\n  ${e.message.split("\n")[0]}`);
          return { label, error: e.message.split("\n")[0] };
        } finally {
          await context.close().catch(() => {});
        }
      },
    );
    const lines = [
      "| Page | Pixels that differ | Height (master, branch) | Image | Problems and notes |",
      "|---|---|---|---|---|",
      ...rows.map((r) =>
        r.error
          ? `| ${r.label} | | | | ${r.error} |`
          : `| ${r.label} | ${r.percent.toFixed(3)}% | ${r.heights.join(", ")} | ${r.file} | ${r.remarks.join("<br>")} |`,
      ),
    ];
    writeFileSync(
      join(out, "report.md"),
      `# ${opts.phase}: ${opts.base} against dist/\n\n${lines.join("\n")}\n`,
    );
    console.log(
      `${tasks.length - failed} of ${tasks.length} comparisons without problems; images and report.md in ${out}`,
    );
  } finally {
    await browser.close();
    servers.forEach((s) => s.stop());
    process.exitCode = failed ? 1 : 0;
  }
}

await main();
