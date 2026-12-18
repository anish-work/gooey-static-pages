# Astro migration: plan and agent prompt

This file is both the plan for moving the site to Astro and the prompt an agent follows to do it.
The maintainer reviews every phase before the next one starts.

**Starting a phase.** Open a fresh agent session in this repo and paste:

```text
Read docs/astro-migration.md in full. Do Phase <N> only. Work on a branch named
astro/phase-<N>-<short-name> off astro-migration and open a PR into
astro-migration. Follow the rules and the review protocol in that file. Stop
when the PR is open and wait for my review.
```

---

## 1. Goal

- One `Header`, one `Footer` and one global stylesheet built on the `--gooey-*` tokens, used by every page.
- Page content kept in Markdown and data files wherever the page's shape allows, so editing copy doesn't mean editing
  a 2,000-line HTML file.
- Built with Astro, still hosted on Cloudflare Pages, still served through the gooey.ai proxy.
- Before cutover, the Python-generated language, model and paper pages move to Astro on one template, so a new language
  is a data run plus one content file, and their Python templates are removed.

## 2. Non-goals and anti-goals

- **No redesign.** A page must look and behave as it does on `master` unless a phase lists the difference and the
  maintainer approved it.
- **No server rendering.** Static output only: no `@astrojs/cloudflare` adapter, no `output: 'server'`, no Pages
  Functions or Workers.
- **No client framework** (React, Vue, Svelte). Pages ship HTML, CSS and the vanilla JS they already have.
- **No new top-level routes.** Every route that exists today keeps its exact URL.
- It's a failure even if it builds if any page breaks **through gooey.ai** (missing styles, images or fonts; broken
  Login swap). Past bugs of exactly this kind: PRs #29, #43, #44.

## 3. How the site works today (facts the build must preserve)

### Hosting

- Cloudflare Pages project `gooey-static-pages`. On every push to `master` it publishes the **repo root as it is**
  (no build step) to `https://gooey-static-pages.pages.dev`. Deploys do not wait for GitHub Actions.
- Branches inside `GooeyAI/gooey-static-pages` get preview deploys at `<hash>.gooey-static-pages.pages.dev`. PRs from
  forks get none.
- `pages.dev` redirects `/route` to `/route/` (308).

### The gooey.ai proxy

Code: [`GooeyAI/GooeyAI` `routers/static_pages.py`](https://github.com/GooeyAI/GooeyAI/blob/master/routers/static_pages.py),
called last by `recipe_or_handle_or_static` in `routers/root.py`, after workflow pages and profile handles.
`settings.CLOUDFLARE_PAGES_URL` (env var, default `https://gooey-static-pages.pages.dev`) is the host it reads from.
For a path that no Gooey route matched:

1. **`pages-sitemap.xml`:** fetched and returned from gooey.ai itself (crawlers only accept a sitemap from the host
   its URLs are on). Returns 503 if the fetch fails, the body is empty, or the response's content type doesn't
   contain `xml`.
2. **Any other path with a file extension:** 308 redirect to `CLOUDFLARE_PAGES_URL/<path>`.
3. **No extension:** `GET CLOUDFLARE_PAGES_URL/<path>` (following redirects, `Cache-Control: no-cache`). Non-2xx
   becomes a 404. Then:
   - replace the **first** `<!-- GOOEY-BASE-HREF -->` with `<base href="<final URL after redirects>" />` followed by
     the Gooey app's Google tag (`gtag.html`). The base is the page's own folder with a trailing slash. Page scripts
     rely on that tag: `language/assets/language-links.js` records CTA clicks only when `gtag` exists;
   - if a user is logged in, replace the **first** `>Login<` with `>Hi, <name><`;
   - return the HTML, so the address bar keeps the gooey.ai URL.

**This code changes.** The sitemap and Google tag rules were added in early December 2026. At the start of every
phase, re-read `routers/static_pages.py` and update this section and `scripts/proxy_preview.py` if it changed.

### What every built page must therefore satisfy

1. It is written to `<route>/index.html` (Astro `build.format: 'directory'`).
2. Its `<head>` contains `<!-- GOOEY-BASE-HREF -->` **before** any stylesheet, script or asset reference. Hand-written
   pages have no `<base>` of their own. Generated pages put their own `<base href="/language/">` (or `/models/`,
   `/research/`) **before** the placeholder; Phase 4 keeps that or replaces it. Astro's HTML compression must not strip the
   comment. Check the built HTML; if it is stripped, emit it with `<Fragment set:html="<!-- GOOEY-BASE-HREF -->" />`.
3. The header's login link contains the literal text `>Login<`, and nothing earlier in the document does.
   Exception: the research paper pages (`research/papers/<slug>/`) have no Login link and no footer today. They stay
   that way until Phase 4 decides otherwise, and checks must list them as exempt rather than fail on them.
4. Every asset URL resolves under that `<base>`: paths relative to the page's folder, or root-absolute paths (such as
   Astro's `/_astro/…` or shared `/fonts/…`), which resolve against the `pages.dev` origin of the injected base. Prove
   each kind through the proxy imitation (section 5) rather than assuming.
5. Pages with `scripts/site_header.py`'s header keep its behaviour: `#siteHeader` gets `.scrolled` on scroll, and
   pages define `--pad-x` and `--site-header-h`. Pages built with Astro carry the MegaMenu instead
   (`src/components/Header.astro`), whose Login button must be the first `>Login<` in the page: the proxy swaps it
   for "Hi, <name>", as on the older header.

### The pages

| Kind | Routes | Source today |
|---|---|---|
| Hand-written | `sovereignty` (5,331 lines), `ecocost` (2,077), `research` index (1,669), `language-evaluation` (1,372), `lokalibrary` (1,069), `digital-public-good` (604) | the folder's `index.html`, edited by hand |
| Generated | `language/<slug>/` (+ `ai-agent/`, `speech-to-text/`), `models/<model>/<lang>/`, `research/papers/<slug>/` | `scripts/build_language_pages.py`, `build_model_pages.py`, `build_papers.py` with `language/_src/*.tmpl` |

Python that writes into hand-written pages or next to them today:

| Script | Writes |
|---|---|
| `build_static_seo.py` | the block between `<!-- SEO: generated … -->` and `<!-- /SEO -->` in each hand-written page, from `scripts/static_seo.json` and the rules in `scripts/seo.py` (title ≤ 60 chars, description 120–155) |
| `sync_research.py` | `<script type="application/json" id="research-data">` in `research/index.html`, and `research/data/*.csv`, from the Google Sheet (since Phase 3: `src/data/research.json`, which the page renders into that block) |
| `build_papers.py` | `research/papers/<slug>/index.html`, and the `PAPER_PAGES` manifest between `/* BEGIN PAPER PAGES` and `/* END PAPER PAGES */` in `research/index.html` (since Phase 3: `src/data/paper-pages.json`) |
| `build_og_images.py` | `og-<hash>.jpg` next to each page (needs Pillow and a Chromium browser) |
| `build_sitemap.py` | `pages-sitemap.xml` at the root, read from every page's canonical link |

### Shared styling as it is today

- **Header:** one canonical copy in `scripts/site_header.py` (`HEADER_HTML`, `HEADER_CSS`), pasted into every page.
  `check_site_header.py` fails on drift.
- **Footer:** no shared source, and three designs. `site-footer` with an acknowledgement block (sovereignty,
  language-evaluation); with a logo link (ecocost, lokalibrary); with the wordmark (digital-public-good); research has
  none. Generated pages use their own `page-footer` from the templates.
- **Tokens:** every hand-written page defines `--gooey-*` tokens in its own `:root`. Only 10 `--gooey-*` tokens appear on
  all six pages (`font-sans`, `font-serif`, `ink`, `ink-muted`, `line`, `line-soft`, `line-strong`, `surface-50`,
  `surface-100`, `white`), plus the header's `--pad-x` and `--site-header-h`. Conflicts: `--maxw` is 1120px on some
  pages and 1320px on others; some colours are written as `#fff` on one page and `rgb(255,255,255)` on another.
- **Generated pages' styling:** `language/assets/language-page.css` has its own Domine `@font-face` and its own
  `--maxw` (1120px, and 1032px in two sections). Language, agent, speech-to-text and model pages use a `page-footer`
  from their templates; research paper pages have no footer.
- **Fonts:** `Domine-VariableFont_wght.ttf` is committed seven times (`<page>/assets/fonts/`). Inter comes from Google
  Fonts, with different weight lists per page. Five pages load the Font Awesome kit
  `https://kit.fontawesome.com/8af9787bd5.js` (not language-evaluation).
- **Hard-coded host:** `scripts/seo.py` (`ASSETS`) writes `https://gooey-static-pages.pages.dev/` into every page's
  `og:image`, and those URLs are already in shared posts. The host must keep serving them.

### Related open PRs

#31, #32 and #27 propose shared Web Components under `_shared/`, loaded at runtime. This plan replaces that approach.
Phase 0 settles them.

## 4. Rules for the agent

1. **Sync first.** Before each phase: `git status`, then `git pull --ff-only` on `astro-migration`, per `AGENTS.md`.
   Never discard local changes.
2. **Branches.** `astro-migration` is the integration branch. It was cut from `master` with this file as its first
   commit. Each phase is one branch,
   named `astro/phase-<N>-<short-name>`, and one PR into `astro-migration`. Never push to or merge into `master`
   (until Phase 7, after cutover, which works on `master` through PRs). Never merge a PR; the maintainer does.
3. **Keep up with master.** Contributors keep editing pages on `master` during the migration. At the start of every
   phase, merge `master` into the **phase branch** as its own merge commit, so the maintainer reviews it in the phase
   PR. If a page that has already been ported changed on `master`, re-apply that change to the ported version in a
   separate commit and list it in the PR.
4. **Astro setup.** `output: 'static'` (the default), `build.format: 'directory'`, `trailingSlash: 'always'`. Node
   `>= 22.23.4` (what `astro@7.4.14` requires) pinned in `.nvmrc`. Exact versions in `package.json`; commit the
   lockfile. No dependency beyond `astro` and the dev tools named in section 5 without asking. Ask before adding
   `@astrojs/mdx`.
5. **Porting existing HTML.** Keep existing inline `<script>` tags as they are with `is:inline`, so Astro doesn't bundle
   them or change how they run. Page `<style>` blocks get `is:global` unless a phase deliberately scopes them.
6. **No silent visual change.** Every difference a screenshot comparison shows is either fixed or listed in the PR as
   intended, with the reason.
7. **Don't touch generated pages** (`language/`, `models/`, `research/papers/`) or their builders until Phase 4,
   except for path changes Phase 1 needs.
8. **Stop and ask** when: a decision is marked as the maintainer's; parity can't be kept; or a step needs the
   Cloudflare dashboard, GitHub settings, or gooey-server. Write those steps as a runbook in the PR for the maintainer.
9. **Report honestly.** Paste real command output. Say what you didn't verify.

## 5. Review tooling (built in Phase 1, used by every phase)

1. **`scripts/proxy_preview.py`.** A local imitation of `serve_static_file` (section 3), standard library only. It
   serves a folder (`dist/` or a `master` checkout) as the "CDN" on one port, including the `/route` to `/route/`
   redirect, and runs the "proxy" on another port. It follows all three path rules: the sitemap is proxied with the
   503 rule, other file paths get a 308, and pages are fetched and rewritten. It replaces `<!-- GOOEY-BASE-HREF -->`
   with the base tag plus a stub `gtag` that records calls in `window.__gtagCalls`, and replaces `>Login<` the way the
   real proxy does, with an optional fake logged-in name.
2. **`scripts/compare_pages.mjs`** (Playwright, a dev dependency). For every route, or the routes given:
   - load the page through the proxy imitation from both the `master` build and the branch build, with and without the
     trailing slash, at 1440×900 and 375×812;
   - save side-by-side screenshots and a pixel-diff percentage to `review/<phase>/` (gitignored);
   - fail on console errors, uncaught exceptions, or failed requests (4xx/5xx) for the page's own assets.

   Animated sections (the sovereignty globe, scroll reveals, charts) may need animations disabled or a wait before the
   screenshot; document what was done.
3. **`scripts/compare_tree.py`.** Compares the files the site serves on `master` with `dist/`, by path and content
   hash. It prints added, removed and changed files, ignoring repo-only files (`scripts/`, `docs/`, `.github/`,
   root `*.md`, `language/_src/`, `node_modules/`). CI ran it in Phase 1 only (Phase 2 decision 7).

## 6. Phases

Every phase ends with a PR that follows the review protocol (section 7). Then the agent stops.

### Phase 0: Prerequisites (maintainer, no code)

- Create a second Cloudflare Pages project (for example `gooey-static-pages-astro`) on the same repo:
  production branch `astro-migration`, build command `npm run build`, output folder `dist`, Node version as pinned in
  `.nvmrc`. Limit its preview builds to branches matching `astro/*` (Cloudflare's branch deployment controls).
  Otherwise it builds every contributor branch, which has no `package.json`, and shows them a failing check for the
  whole migration. Its `pages.dev` URL is only a review site; production keeps running on the existing project until
  Phase 6. It is needed by the end of Phase 2; Phases 1–2 can be reviewed locally.
- Turn on branch protection for `master` (needs an org admin).
- Decide on #31, #32 and #27 (likely close them, with a note to the author pointing at this plan).

### Phase 1: Project structure, no visible change

**Goal:** Astro builds the site, and `dist/` serves exactly what `master` serves today.

- Branch `astro/phase-1-structure` off `astro-migration`, and merge `master` into it first (rule 3).
- Add `package.json`, the lockfile, `astro.config.mjs`, `.nvmrc`, `src/` and `public/`.
- Move the six hand-written page folders, **unchanged**, into `public/<route>/` (including `research/`, which brings
  `research/papers/` with it). Move `pages-sitemap.xml` into `public/`.
- Leave `language/` and `models/` where they are. After `astro build`, copy them into `dist/` without
  `language/_src/`. `language/data/` must stay: pages fetch from it at runtime.
- Update every script's paths: builders write to the new locations, and checks that read pages read `dist/` after a
  build.
- CI (`.github/workflows/checks.yml`): set up Node from `.nvmrc`, `npm ci`, `npm run build`, then run the existing
  checks against `dist/`, plus `compare_tree.py` and the proxy smoke test (`compare_pages.mjs` in check-only mode).
- Build the review tooling (section 5).
- Update `README.md` and `AGENTS.md` only as far as the paths changed.

**Done when:** `compare_tree.py` reports zero added, removed or changed served files; every existing check passes;
all 42 pages load through the proxy imitation, with and without the trailing slash, with no console errors or failed
requests; `pages-sitemap.xml` is served through the imitation.

**Review focus:** `git diff -M --stat` (should be almost all renames), the `compare_tree.py` output, the script path
changes, and the CI diff.

### Phase 2: Tokens, global CSS, Header, Footer, layout

**Goal:** the shared building blocks exist, and one page proves them.

- `src/styles/tokens.css`: every `--gooey-*` token used by the six pages. Also take an inventory of the tokens in the
  generated pages' CSS (`language/assets/*.css`, the paper pages' inline CSS), so each conflict is decided once, not
  again in Phase 4; generated pages don't switch to `tokens.css` until Phase 4. List every conflict for the
  maintainer, with the pages on each side and a proposal (for example `--maxw` as a per-template setting, not a
  global).
- `src/styles/global.css`: one `@font-face` for Domine from a single `public/fonts/` copy, plus only the base rules that
  are identical on all pages. Inter keeps coming from Google Fonts, with one weight list (`400;500;600;700`).
- `src/components/Header.astro`: markup and CSS taken exactly from `scripts/site_header.py`, including `>Login<` and the
  scroll listener. The page title is a prop.
- `src/components/Footer.astro`: show the maintainer screenshots of the three footer designs and a proposal (one
  design, or one component with variants). **Maintainer decides; don't pick silently.**
- `src/components/Seo.astro`: renders the same tags `build_static_seo.py` writes today. Default: `build_static_seo.py`
  writes the computed tags to `src/data/seo.json`, and the component renders them, so `seo.py` stays the single source
  of the rules until Phase 4.
- `src/layouts/BaseLayout.astro`: `<head>` (placeholder first, then SEO, fonts, global CSS), Header, `<slot />`, Footer.
- Generated pages still get their header from `site_header.py`. Change `check_site_header.py` to compare the header
  markup in **every page in `dist/` that carries the shared header**, whitespace-normalised, so the Astro header and
  the Python copy can't drift apart. Pages without it (the research paper pages) are an explicit list in the check, so
  a page that loses its header by accident still fails.
- Proof page: port `digital-public-good` onto `BaseLayout` (body markup unchanged, page CSS minus what the shared files
  now provide).

**Maintainer decisions:** footer design; each token conflict.

**Decided in Phase 2:**

1. **Footer:** one design on every page: sovereignty's layout (an optional acknowledgements block, then a brand row),
   with the robot-beside-wordmark logo in the brand row. `Footer.astro` takes the text after "© 2026 Gooey.AI —" as a
   prop and the acknowledgements as its slot. **The header uses the same logo** on every page that has it,
   `assets/gooey-logo-horizontal.png` next to each page (it was the stacked `gooey-logo.png`). Share cards keep the
   stacked logo, so no `og:image` URL changes.
2. **Tokens:** every `--gooey-*` token is in `src/styles/tokens.css`, including those only one page uses. Open for the
   designer, before Phase 4: `--gooey-blue` and `--gooey-blue-soft` are sovereignty's `#789ed6` and `#b8d4ee` there, but
   `language/assets/language-page.css` uses the same names for the brand indigo `#2f2db5` and `#f0efff`.
3. **Greys on the generated pages:** in Phase 4 they adopt the shared values: `--gooey-ink-muted` `#4b587a` (was
   `#565a66`), `--gooey-ink-soft` `#5a6275` (`#717580`), `--gooey-surface-50` `#fbfaf8` (`#fafafa`), `--gooey-surface-200`
   `#f1eeea` (`#ededed`), `--gooey-line-default` `#d9d9d9` (`#d1d3d9`), `--gooey-line-soft` `#e6e6e6` (`#e0e1e5`).
4. **`--maxw`** stays in each page's own `:root` (1320px on most pages, 1120px on digital-public-good, 1032px on
   language pages).
5. **Inter** loads `400;500;600;700` on every page, so text that asked for 700 where it wasn't loaded gets bolder.
6. **CSS is inlined** into each page (`build.inlineStylesheets: 'always'`), as the hand-written pages always were. Images
   a component imports (the footer logo) and the shared Domine font are root-absolute (`/_astro/`, `/fonts/`); through
   the proxy they resolve against the `<base href>` origin, `pages.dev`.
7. **`compare_tree.py` leaves CI** after Phase 1: every later phase changes served files on purpose. It stays a local
   tool whose output goes in each PR's evidence.
8. **The tokens are gooey-server's.** They were renamed from `--gy-*` to the main app's `--gooey-*` names on every page,
   and `tokens.css` holds the server's whole set. Where the two disagree, this repo's value stays, marked "open", until
   the team decides; `docs/design-tokens.md` lists each one. `scripts/check_tokens.py` (in CI) fails on raw values in
   `src/`, so each page that moves to Astro in a later phase moves onto the tokens too.

**Done when:** `digital-public-good` matches `master` in the comparison except for listed intended differences, and
everything from Phase 1 still passes.

### Phase 3: Port the other small pages onto the layout

**Goal:** `lokalibrary`, `language-evaluation`, `ecocost` and the `research` index render through `BaseLayout`, with
their body markup unchanged. One commit per page.

- Each page becomes `src/pages/<route>/index.astro`; its assets stay in `public/<route>/`.
- Page CSS keeps only the rules that the tokens, global CSS, Header and Footer don't already provide.
- Each page takes the MegaMenu header from `BaseLayout` (decided 2026-12-14: every page built with Astro has it; the
  rest keep `site_header.py`'s header until they move) and leaves `PAGES` in `scripts/site_header.py`.
- `research`: `sync_research.py` writes `src/data/research.json` and `build_papers.py` writes
  `src/data/paper-pages.json`, instead of editing HTML. The page renders the same `research-data` JSON block and
  `PAPER_PAGES` object, so its client JS is unchanged.
- `build_static_seo.py` stops writing into HTML once no page needs the block.

**Decided in Phase 3 (2026-12-16):**

1. **Raw values round to the nearest token**; a value halfway between two takes the larger. Colours with no token go to
   the nearest one (`docs/design-tokens.md`, section G); alpha colours become `color-mix()` of a token.
2. **Nothing viewport-fluid.** Each `clamp()` or `vw` size is sampled at Bootstrap's breakpoints (576, 768, 992, 1200,
   1400px), rounded to a token, and stepped with `@media (min-width)` rules. So hero h1s are 32px
   (`--gooey-text-2xl`) on every page, as large as section titles; research's lockup was up to 64px.
3. **One content column, like Bootstrap's `.container`,** on every Astro page: `--pad-x` 12px, and `--maxw` 100% stepping
   to 540, 720, 960, 1140 and 1320px, both in `tokens.css` (replaces Phase 2 decision 4). The MegaMenu's desktop bar
   and panels use the same column, not Figma's 1200px, so they line up with the content. The bar needs 964px, so
   between 1080 and 1199px (a 936px column) its menu items' side padding drops from 12px to 8px, and a signed-in
   name longer than about "Hi, Asha" ends in "…". Below 1080px the phone bar stays full width, as in Figma.
4. **Hero top:** 80px from the page top on every ported page, an exception in `check_tokens.py` (`HERO_TOP`).
5. **Geometry that must line up is kept exact:** language-evaluation's timeline (icon, line, indent) and its lightbox
   close button, as exceptions; skip links hide with `top: -100%`.
6. **The footer note is a slot** (`footer-note` in `BaseLayout`), so it can carry links (replaces the prop of Phase 2
   decision 1). Research gets the footer too, with "Gooey.AI Research".
7. **Assets only the old header or `@font-face` used are removed** from each ported page's folder. Research keeps its
   Domine copy: the paper pages load it through `<base href="/research/">`.

**Done when:** all five pages pass the comparison (differences listed and explained) and the proxy smoke test.

**Review focus:** one before/after screenshot pair per page (desktop and phone), and lines of CSS removed per page.

### Phase 4: Language and model pages on one template

**Goal:** every page Python generates today (language, ai-agent, speech-to-text, model, model EcoCost and research
paper pages) is built by Astro from content and data files, on the shared chrome. Adding a language means running the
data script and writing **one** content file: no HTML fragment, no registration in `site_header.py` or
`languages.json`. Its numbers and SEO tags come from one preparation script, run locally and committed, which CI
checks for staleness (decided 2026-12-17). This comes before cutover (decided 2026-12-16), so `master` merges into
`astro-migration` as all-Astro.

**Constraint from doing it before cutover:** contributors keep adding languages and models on `master` (#78–#81 added
model EcoCost pages during Phase 3). So Astro reads **the same input files the Python builders read**
(`language/_src/<slug>/*.json`, `language/_src/models*.json`, `language/data/<code>/`, `scripts/papers_content.py`'s
data), and a language or model added on `master` ports itself when `master` is merged in (rule 3). Only changes to the
`.tmpl`/`.frag` files and the language CSS/JS on `master` need re-applying by hand. Ask contributors to keep those
small until this phase merges.

**Step A, a written proposal only (review gate).**

- **Content model.** The fields of one language (today `page.json`, `agent.json`, `faq.json`, `stt.json`, and the
  HTML in `picks.frag`, `featured.frag`, `voice-note.frag`) and of one model (`models.json`, `models-ecocost.json`):
  what each page kind reads, which fields are required, which are derived from `language/data/`. The `.frag` HTML
  becomes structured fields where its shape repeats across languages; say plainly where it doesn't.
- **Schemas** in `src/content.config.ts` (Astro content collections over those files), so a missing or misspelled
  field fails the build with a clear message. Which of `check_language_pages.py`'s invariants become schema rules (a
  generic Gooey.AI run link, missing `hero.bulk_url`, title and description lengths) and which stay checks on
  `dist/` (every page linked from another, the required cross-links).
- **Routes** from the collections with `getStaticPaths`: `language/[slug]/`, `language/[slug]/ai-agent/`,
  `language/[slug]/speech-to-text/` (only for a language with speech-to-text data), `models/[model]/[language]/`,
  `models/[model]/ecocost/`, `research/papers/[slug]/`. The footer's language list, the sitemap and the header checks
  are derived from the same collections.
- **Data preparation:** CSV and run data into numbers, FAQ answers, transcripts and workflows. Default: it stays in
  Python and writes JSON that Astro reads, since its numbers are already checked. Moving it to TypeScript is the
  alternative. Give the trade-offs.
- **SEO and share images:** `seo.py`'s rules (titles to 60 characters, descriptions 120–155, JSON-LD) either stay in
  Python and write per-page tags as `build_static_seo.py` does, or move to TypeScript. `build_og_images.py` stays in
  Python unless there's a reason. Propose one, so the number of commands a new language needs is clear.
- **Chrome** (decided 2026-12-16): the MegaMenu, the shared Footer and `tokens.css`, as on every Astro page. The
  language list goes into the Footer's slot. The greys adopt the shared values (Phase 2 decision 3). **Maintainer
  decision before Step B:** `--gooey-blue` and `--gooey-blue-soft` mean sovereignty's light blues in `tokens.css` but
  the brand indigo on these pages (Phase 2 decision 2). Show screenshots of both. The paper pages have no header,
  footer or Login link today; they get the MegaMenu and Footer too (decided 2026-12-17).
- **`<base>` and links:** generated pages carry `<base href="/language/">` (or `/models/`, `/research/`) before the
  placeholder, their links between kinds are relative, and `language-links.js` rewrites them for gooey.ai. Keep that,
  or move to root-absolute links. Prove the choice through the proxy imitation.
- **CSS and JS:** ~7,000 lines of per-kind CSS and JS (`language/assets/language-*.{css,js}`, `model-*.{css,js}`)
  onto the tokens, and which parts become components.
- **The "add a language" flow**, step by step, as `AGENTS.md` section 5 will say it.

**Step B, after approval: one page kind per PR, in this order:** language → ai-agent → speech-to-text → model →
model EcoCost → paper. Shipping more language pages is the priority, so the language page goes first. Each PR:

- renders its kind in Astro from the collections, and compares it against the Python output of the same commit
  (`compare_pages.mjs`, and a DOM compare of `<main>`), listing every difference (the chrome is intended);
- removes that kind's Python rendering, its `.tmpl`/`.frag` files, its `PAGES` entries in `site_header.py`, and the
  template checks that no longer apply, and stops `astro.config.mjs` copying that kind's folder;
- keeps CTA click tracking working: through the proxy imitation, `language-links.js` still calls `gtag`.

**Step C: prove the flow.** Add a language, real or a fixture removed afterwards, using only the documented steps, and
list what it took. Rewrite `AGENTS.md` section 5 to match.

**Done when:**
- no page is rendered from a Python string template;
- each page kind matches its pre-port output except for listed differences;
- every invariant `check_language_pages.py` enforced is still enforced;
- adding a language takes the data script plus one content file;
- every check passes.

### Phase 5: Sovereignty and rural-journalism

Port the last two hand-written pages onto `BaseLayout`, as in Phase 3:
- `sovereignty`: 27 sections, `globe.js`, `art.js`, `world-110m.geojson`, `globe-grid.bin`. It gets its own phase
  because of its size and interactivity.
- `rural-journalism`: added on `master` during Phase 3.

Same rules as Phase 3 (Phase 3 decisions 1–7). After this phase, every page is built by Astro, so `site_header.py`,
`check_site_header.py`'s older-header path and `build_static_seo.py`'s HTML-writing path are removed.

**Done when:** both pages pass the comparison (differences listed and explained) and the proxy smoke test, and no page
carries the older header.

### Phase 6: Cutover

The agent writes the runbook and runs the checks; the maintainer and an admin do the dashboard steps. The switch
happens on the **existing** project, so `gooey-static-pages.pages.dev` keeps serving. That keeps every `og:image`
already shared working, and needs no change to gooey-server or `CLOUDFLARE_PAGES_URL`.

1. Merge `master`, and re-apply page and template changes made on `master` since their port. Agree a short freeze on
   hand-written pages with contributors.
2. Check the review project's build of `astro-migration` end to end one last time.
3. In one window, with no other merges: pause the existing project's automatic deploys; set its build command to
   `npm run build`, output folder `dist`, and the Node version; merge `astro-migration` into `master`; resume deploys
   so the merge builds. Without the settings change, the old project would publish `src/` and `public/` as they are,
   and every page would stop working.
4. Check every route on gooey.ai, with and without the trailing slash and logged in and out: styles, images, fonts,
   Login swap, Google tag, share images, `pages-sitemap.xml`.
5. Rollback, if needed: Cloudflare's "Rollback" to the last pre-merge deployment (instant), then revert the merge
   and restore the old settings before the next push.
6. Delete the review project. Update `README.md` and `AGENTS.md` for the new workflow (`npm install`,
   `npm run dev`, where content lives).

### Phase 7: Templates and Markdown content for the hand-written pages (after cutover)

Works on `master` through PRs, once Astro is live.

**Step A, a written proposal only (review gate).** Classify the seven hand-written pages (each an `.astro` file since Phases 3 and 5) into 3–4 templates; rural-journalism is still to place. Starting
point to confirm or correct:

| Template | Pages | Shape |
|---|---|---|
| Program | lokalibrary, ecocost, language-evaluation | hero, then titled sections (Overview, Partners, Key aspects, Timeline, Get involved) with repeated items |
| Statement | digital-public-good | hero, founder letter, numbered sections, commitment |
| Hub | research | hero plus lists driven by Sheet data (papers, profiles, articles) |
| Essay | sovereignty | long scrollytelling `.step` sections, author list, interactive globe and charts |

For each template, the proposal gives: its sections; the fields of each; what lives in the Markdown body, in
frontmatter, in a data file, or in a page-specific component; and a mapping of every section of every page to it.
Interactive parts stay components (the ecocost playground, sovereignty globe, research filter chips,
language-evaluation charts). Say plainly where Markdown doesn't fit. If a template would have only one page, say
whether it should be a template at all.

**Step B, after approval.**

- Astro content collections: `src/content/pages/<route>.md`, one schema per template in `src/content.config.ts`, so a
  missing or misspelled field fails the build with a clear message.
- Templates in `src/layouts/templates/`. Page-specific components in `src/components/<route>/`.
- Rendered output must match the live pages.
- `AGENTS.md`: how to edit a page's text, how to add a page from a template, and the proxy rules.

**Done when:** the comparison against the live pages shows no unexplained difference, and a non-developer could
edit any page's copy from its `.md` file.

## 7. Review protocol (every phase)

The PR into `astro-migration` (or `master` in Phase 7) contains:

1. **Summary.** What changed and why, in plain words. What is intentionally different, and why.
2. **Walkthrough, in dependency order.** For each non-mechanical file: what it does, what it replaces, and what could
   break. Mechanical moves go together in one block (`git diff -M --stat`).
3. **Evidence.** Commands run, with their real output: build, every check, `compare_tree.py`, the proxy smoke test,
   and screenshot comparisons with diff percentages.
4. **Decisions needed** from the maintainer, as a numbered list.
5. **Not verified.** Anything not checked, and why.

Commits are small and in dependency order (config before components, components before pages), so the PR can be
read commit by commit. Then **stop**. The next phase starts only after the maintainer approves.
