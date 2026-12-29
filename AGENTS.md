# Instructions for agents working in this repo

This is a small set of static marketing/position pages (see README.md for
the deploy model — Cloudflare Pages, served through gooey.ai via a proxy).
Each top-level page (`sovereignty`, `rural-journalism`, `ecocost`, ...) is
`src/pages/<name>/index.astro`, served at `/<name>`; its images, scripts and other
assets are in `public/<name>/`. The generated routes under `/language/` are
described in section 5. Every page uses `src/layouts/BaseLayout.astro`.
`npm run build` (Astro; Node version in `.nvmrc`) builds the pages into `dist/`,
copies `public/` there, and copies the runtime assets, data and share images from
`language/` and `models/`.
The move to Astro and what is left of it are in `docs/astro-migration.md`.

Checks of what the site serves read `dist/`, so run `npm ci` once, then
`npm run build` before running them.

Seven things have already gone wrong once in this repo and are easy to get
wrong again, so they're enforced by scripts instead of just written down
here:

## 1. Pull the latest changes before editing anything

**Every agent must run `git pull --ff-only` before making any change in this
repository, even for a small follow-up edit.** Do not read the current checkout
and begin editing first. Check `git status`, preserve any existing user changes,
then pull. If local changes prevent the pull, do not overwrite, reset, or discard
them: preserve them safely (for example with a targeted stash), pull, restore
them, and resolve any conflict without losing either side. If that cannot be
done safely, stop and ask the user.

The pull must happen during the current user task; do not assume a pull from an
earlier session means the checkout is still current.

## 2. Every page's links must be real

A page must not ship with placeholder/dummy links (`href="#"`, an empty
`href`, `javascript:void(0)`, an `example.com`/`test.com`-style stand-in
domain, leftover `TODO`/`FIXME` text in a URL), and every link — internal or
external — must actually resolve.

Before opening a PR that adds or edits a page, run:

```bash
npm run build
python3 scripts/check_links.py --base origin/master
```

This checks every `<a href>` on every page: placeholder patterns fail
immediately; internal/relative links are resolved the same way the gooey.ai
proxy resolves them (respecting a page's own `<base href>`, see README.md)
and must point at a file that exists; external `http(s)` links get a live
request. It does **not** require external links to be on a gooey.ai domain —
these pages cite outside sources (news, papers, orgs) constantly, and that's
expected. "Related to Gooey, not dummy" means real and reachable, not
restricted to Gooey's own domain. A 404/410 or a dead domain fails the
check; rate-limiting/5xx/timeouts from someone else's server are printed as
warnings but don't fail it, since blocking a PR on a third party's flaky
server helps no one — use `--offline` to skip live checks entirely (e.g. if
you have no network).

With `--base origin/master` (what CI passes on a PR), a dead external link
only fails the check on a page **your branch changed**. On pages you didn't
touch it is printed as a warning: when an outside site dies (as script-ed.org
did on 2026-12-03), it would otherwise turn every open PR red and look like a
merge conflict. Fix those in their own PR. Placeholder links and broken
internal links still fail on every page. Without `--base`, every page is
checked strictly (as CI does on pushes to master).

This runs in CI on every PR (`.github/workflows/checks.yml`) — but run it
yourself first, it's faster than waiting on CI.

Write an in-page link as `href="#id"`. It would resolve against the page's `<base>` and leave the page, so `BaseLayout`
gives it the page's own URL.
`scripts/compare_pages.mjs --check-only` fails if one still leaves the page.

## 3. A new page's Gooey URL must not clash with an existing route

Creating a page folder in `src/pages/` does not guarantee that its matching Gooey URL is
available. Gooey application routes — including profiles, workflows, and other
pages — take precedence over the static-page proxy. For example, a new
`lokalibrary/` folder cannot appear at `gooey.ai/lokalibrary` if that URL is
already assigned to a profile.

**Before opening a PR that adds or renames a top-level page**, run:

```bash
npm run build
python3 scripts/check_route_clashes.py
```

The check requests every prospective `gooey.ai/<folder>` URL. It accepts a 404
(the slug is free and the new page is not deployed yet) or a page already
proxied to the matching folder in this repository. Any other successful page is
an existing Gooey route and fails as a collision. Do not merge the static page
until that existing route has been renamed or a different folder/URL slug has
been chosen. Never infer that a route is free merely because its raw
`gooey-static-pages.pages.dev` URL works.

This runs in CI on every PR (`.github/workflows/checks.yml`).

## 4. Every page carries the MegaMenu, kept in one place

The header is the **MegaMenu** (the Figma file "MegaMenu"): `src/components/Header.astro`, through `BaseLayout`, with its
content in `src/data/mega-menu.ts`.

The gooey.ai proxy replaces the first `>Login<` in a page with `>Hi, <first name><`. On the MegaMenu that is the Login
button in the bar, shown at every width, so a signed-in visitor sees "Hi, <name>" there. Nothing before `<Header />` may
contain `>Login<`, and the button stays on one line (`<!-- prettier-ignore -->`): Prettier would split its text.

**Adding a new top-level page:** create `src/pages/<name>/index.astro` on `BaseLayout` (see
`src/pages/digital-public-good/index.astro`): it brings the MegaMenu, the footer, the tokens and the SEO tags. Put the
page's assets in `public/<name>/`, including `assets/gooey-logo-horizontal.png`, which the footer loads relative to the
page. Put each content column in `max-width: var(--maxw); margin: 0 auto; padding-inline: var(--pad-x)` (Bootstrap's `.container`
steps, from `tokens.css`), and the text after "© 2026 Gooey.AI —" in the `footer-note` slot (it may hold links).

**Changing the MegaMenu:** edit `src/data/mega-menu.ts` (links and copy) or `src/components/Header.astro` (layout and
behaviour). Its icons are Figma's exports in `public/mega-menu/`, unedited; its photos are in
`src/assets/mega-menu/` and resized at build time. Every link must resolve (section 2).

Verify with:

```bash
npm run build
python3 scripts/check_site_header.py
```

It fails if a page lacks the MegaMenu or its Login button isn't the first `>Login<`. This also runs in CI on every PR.

## 5. `/language/<name>` pages are generated — don't edit their HTML

The language evaluation pages (`language/kinyarwanda/`, `swahili/`, `kikuyu/`, ...) share one Astro route and set of
section components. Each language is **one content file** plus its data; no page has HTML of its own.

- `/language/<slug>/` is an Astro page: `src/pages/language/[slug]/index.astro` on `BaseLayout` (MegaMenu, shared
  footer), a list of sections, each a component in `src/components/language/hub/` (`Hero`, `Leaderboard` with
  `Chart`, `Picks`, `Tradeoff`, `Chains`, `Labs`, `Samples`, `More`, `WorkWithUs`). Every value it shows (numbers,
  chart positions, FAQ answers, SEO tags) is computed by `scripts/build_language_pages.py` (`hub_parts`) and written
  to `src/data/prepared/language/<slug>.json` by `python3 scripts/prepare_pages.py`. Commit that JSON;
  `prepare_pages.py --check` fails in CI when it is stale.
- The prepared JSON in `src/data/prepared/{language,ai-agent,speech-to-text,model}/` is data, not HTML: values used across
  the page (`lang`, `updated`, `links`, ...), then one entry per section in page order, typed by its component's props.
  Python computes and formats values (scores like `"7.1"`, chart positions, which card is selected); wording and markup
  live in the components. To change what a section says or how it looks, edit its component or stylesheet; to change
  a number, edit the source data or its Python computation. The only existing HTML values are FAQ questions and
  answers (`scripts/language_faq.py` generates them with links; `Faq.astro` inserts them with `set:html`) and `seo`
  (head tags from `scripts/seo.py`, rendered by `BaseLayout`). Don't add HTML strings to the JSON. Keep text next to an
  `{expression}` inside an inline element on one line with `<!-- prettier-ignore -->`: Prettier's line breaks can
  become visible spaces.
- Shared components in `src/components/language/`: `Icon.astro` and `Flag.astro` (the model and EcoCost pages' line
  icons and region flags), `Faq.astro`, `LanguageFooter.astro` (the footer's other languages,
  from `language_list`), `VoiceNote.astro` (the hub and speech-to-text hero voice note, played by `initVoiceNote` in
  `language/assets/language-samples.js`; its waveform is `WAVE` in `build_language_pages.py`, which the model pages
  use too), and `Art.astro` (an illustration or its labelled placeholder).
- Layout/CSS: `language/assets/language-page.css`. Charts, table, scatter, samples:
  `language/assets/language-page.js`. Change these once and every page follows.
- One language: `language/_src/languages/<slug>.json`: names, hero, chart settings, `picks` (the "Which chain
  should you pick?" columns: title, icon and the chain for Voice calls and for WhatsApp), `labs` (ids from
  `language/_src/labs.json`), and the `faq`, `agent` and `stt` blocks. `scripts/language_faq.py` generates the
  standard questions and answers from benchmark data and the verified dataset context in `faq` (not manually
  maintained answers or hosting claims). The shared evaluation-method answer includes a clinical-safety caveat on
  every language page. Numbers come from `language/data/<code>/` (evaluation, pricing and EcoCost JSON), so counts
  and charts can't disagree with the data.
- Footer language list: `language/_src/languages.json`.
- A model or speech engine the pages don't know yet (logo, maker, short name, label size, ring colour) is added once
  to `language/_src/registry.json`; the check tells you what is missing. A model is sovereign-deployable when
  `models.json` marks it `open`, a speech engine when the registry gives it `self_host`.
- A language that arrives from `master` in the old layout (`language/_src/<slug>/` with `page.json`, `.frag` files
  and so on) is converted with `python3 scripts/convert_language.py <slug>`.

Each language also has an `ai-agent` page (`language/<slug>/ai-agent/`), an Astro page
(`src/pages/language/[slug]/ai-agent/index.astro`, sections in `src/components/language/ai-agent/`) filled from the
content file's `agent` block (through `agent_parts` and `prepare_pages.py`, like the language page) and the shared
`language/assets/language-agent.{css,js}`. Its illustrations are `language/assets/ai-agent/hero.*` and
`channel.*` (webp, jpg or png); a labelled placeholder shows until they exist.

A language can also have a `speech-to-text` page (`language/<slug>/speech-to-text/`), an Astro page
(`src/pages/language/[slug]/speech-to-text/index.astro`, sections in `src/components/language/speech-to-text/`)
filled from the content file's `stt` block (which recognizers to show, the chain whose runs supply each one's
transcripts, the API preset, and wording) through `stt_parts` and `prepare_pages.py`. Its shared stylesheet and
script are `language/assets/language-stt.{css,js}`. Card facts, averages and FAQ numbers are computed from the
language's data. Its hero reuses the language page's voice note (`VoiceNote.astro`), and its
"Sample transcriptions" player uses the language page's sample questions (`samples.json`) and the sample cards'
audio player (`renderTranscriptPlayer` in `language/assets/language-samples.js`): pick a voice note and a
recognizer, and its transcript appears as the clip plays. What each recognizer heard is saved by
`python3 scripts/fetch_language_transcripts.py [slug]` to `language/data/<code>/transcripts-<snapshot>.json`; the
expert transcript is the question's `target` in `evaluation-<snapshot>.json`, and the build compares the two word by word. Its step-1 illustration is
`language/assets/speech-to-text/step1.*` (webp, jpg or png); a labelled placeholder shows until it exists. The
language page's "Speech to text" card links to it once the `stt` block exists, and shows "Results coming soon" until then.

Every link to a Gooey.AI run or workflow must be the specific one, never a generic page like `gooey.ai/bulk/`
or `gooey.ai/speech/`; ask the team for it. `hero.bulk_url` in the content file is the language's own evaluation
run, and the build fails if it is generic. The chains table links each chain to the saved workflow the
evaluation ran, listed in `language/data/<code>/workflows-<snapshot>.json` by
`python3 scripts/fetch_language_workflows.py [slug]` (re-run it when the evaluation run changes). A workflow
edited after the evaluation (`retitled`) links to the evaluation's own run of it instead, so the link shows the
model that was scored.

Each model has a page per language (`models/<model-slug>/<language-slug>/`, e.g.
`models/gpt-5-6-sol/kinyarwanda/`), an Astro page (`src/pages/models/[model]/[language]/index.astro`, sections in
`src/components/language/model/`) filled from `language/_src/models.json` (maker, open weights, hosting regions,
optional previous version) and the language's data, through `model_parts` in `scripts/build_model_pages.py` and
`prepare_pages.py` (`src/data/prepared/model/<model>/<language>.json`), with `language/assets/language-model.{css,js}`.
`models/` is its own top-level route, so it needs `models/assets/gooey-logo-horizontal.png` for the footer, and
gooey.ai must proxy it like `language`. A model page's "What changed since <previous model>" section (`Changed.astro`)
appears only when `models.json` lists the model it replaced (`replaces`) and an archived snapshot of the language (the
content file's `archive`) ran that model on the same questions; otherwise it is left out. See the docstring of
`scripts/build_model_pages.py`.

Each model with an `ecocost` id in `models.json` also has an EcoCost page (`models/<model-slug>/ecocost/`), an Astro
page too (`src/pages/models/[model]/ecocost/index.astro`, sections in `src/components/language/model-ecocost/`). It is
filled from `models.json` and `language/_src/models-ecocost.json` (written by `scripts/fetch_model_ecocost.py`) through
`ecocost_parts` in `scripts/build_model_ecocost.py` and `prepare_pages.py`
(`src/data/prepared/model-ecocost/<model>.json`), with `language/assets/model-ecocost.{css,js}`. The script formats
figures the same way as the Python, so change both together.

Links between the page kinds are relative paths, so `check_links.py` can verify them.
`language/assets/language-links.js` rewrites them to `gooey.ai` URLs when a page is served through the proxy.
`check_language_pages.py` also fails if a generated page is not linked from another one, or lacks the links it
should have (model page to its language page and agent page; language page to its agent page, speech-to-text
page and every model page; speech-to-text page to its language page and agent page; model page to its EcoCost page and
back).

After any of those change:

```bash
python3 scripts/prepare_pages.py            # rewrite these pages' prepared JSON
python3 scripts/build_og_images.py          # render any share image whose card changed
npm run build
python3 scripts/check_language_pages.py     # fail if a page is missing, or has a broken link or asset
python3 scripts/check_og_images.py          # fail if a page's share image is missing
```

Search and sharing tags on every generated page (language, ai-agent, speech-to-text, model and research paper
pages) come from `scripts/seo.py`: description, canonical `gooey.ai/.../` URL, Open Graph and X tags, icons, and
JSON-LD (WebPage or ScholarlyArticle, BreadcrumbList, a FAQPage built from the page's own FAQ, and a Dataset on a
language page). Each page's 1200x630 share card is drawn from its own numbers and saved next to it as
`og-<hash>.jpg`; the hash changes when the card does, so a page can't point at a stale image without CI failing.
Titles are kept to 60 characters and descriptions to 120-155, the lengths Google shows in full; the build fails
outside those limits. Each page kind lists its wordings fullest first with shorter fallbacks (`seo.fit`), and a
research paper's `description` is written in `src/content/papers/<slug>.md`.
`build_og_images.py` needs Pillow and a Chromium-family browser (set `OG_BROWSER` to choose one).

A research paper (`/research/papers/<slug>/`) is one Markdown file, `src/content/papers/<slug>.md`: details in TOML
front matter (checked by `src/content.config.ts`), text in the body. `src/lib/paper-markdown.mjs` turns its figures,
quotations and section numbers into HTML, `src/pages/research/papers/[slug]/index.astro` is the page, and
`scripts/build_papers.py` computes its search tags for `prepare_pages.py`. README.md says how to write and add one.

**Raw evaluation CSVs are private: never commit one here.** `language/` is served, and this repo is public. They live in
a separate private repo, `GooeyAI/language-eval`, as `<language>/<YYYY-MM-DD>.csv`, one file per evaluation, never
overwritten. A script run locally turns one into `language/data/<code>/evaluation-<date>.json`, which holds the scores
and only the questions the pages show; everything here, CI included, reads that JSON. `check_language_pages.py` fails
if a CSV is under `language/`, for example after merging a branch that still has them.

After changing a language's sample questions or `hero.voice.question`, run
`python3 scripts/import_evaluation.py ../language-eval/<language>/<date>.csv` again. It keeps the scores already
published for that date (`--rescore` recomputes them).

To add a new evaluation of a language that has pages: commit its CSV to `language-eval`, run step 1 below with it,
then in the content file set `snapshot` and `updated`, and add the old evaluation to `archive`.

To add a language:

1. `python3 scripts/build_language_data.py --csv ../language-eval/<language>/<YYYY-MM-DD>.csv --code <xxx> --lang <Name> --samples 3,9,14`
   writes `language/data/<xxx>/` (evaluation, pricing and EcoCost JSON, sample cards) from the evaluator CSV
   and the public run pages it links to.
2. Copy an existing `language/_src/languages/<slug>.json` to `<new slug>.json` and edit its wording, chart settings,
   `picks`, `labs` and `agent` block. Ask the team for the language's bulk evaluation run URL and set it as
   `hero.bulk_url`, then run `python3 scripts/fetch_language_workflows.py <slug>`.
3. Add the language's name to `language/_src/languages.json` if it isn't there (the footer's language list).
4. Run the commands above (`prepare_pages.py`, `build_og_images.py`, `npm run build`) and commit what they write.

## 6. Every page's title, description and share image come from one place

Search and sharing tags (title, description, canonical URL, Open Graph and X tags, icons, JSON-LD and a 1200x630
share card) are written by `scripts/seo.py` for every page, so they follow the same rules everywhere: titles of at
most 60 characters, descriptions of 120-155, and a share card rendered from the page's own content.

- **Generated pages** (`/language`, `/models`, `/research/papers`) get them from their builders (see section 5).
- **Top-level pages** get them from `scripts/static_seo.json`: `build_static_seo.py` writes the tags to
  `src/data/seo.json`, and `src/components/Seo.astro` renders them. Edit the config, not `seo.json`. **A new top-level
  page must get an entry there**; the check fails until it has one.

After changing a page's entry, title, numbers or share picture:

```bash
python3 scripts/build_static_seo.py         # rewrite src/data/seo.json
python3 scripts/build_og_images.py          # render any share card that changed
python3 scripts/build_static_seo.py --check # fail if a page's tags are stale or missing
npm run build
python3 scripts/check_og_images.py          # fail if a page's share image is missing
```

Both checks run in CI.

`public/pages-sitemap.xml` lists every page at its canonical gooey.ai URL, with the page's own `dateModified` as
`<lastmod>` (no date is guessed). It is generated by `python3 scripts/build_sitemap.py`, which finds pages by
walking the built site (`dist/`), so **run `npm run build` and then re-run it after adding, removing or rebuilding a
page**; CI fails (`--check`) if it is stale,
or if a page's canonical URL is missing or doesn't match its folder. gooey.ai's own sitemap belongs to the Gooey
app (gooey-server), which should list this file.

## 7. Every colour, font, size and space comes from a design token

The design system is gooey-server's: the `--gooey-*` tokens of the main Gooey.AI app. `src/styles/tokens.css` holds the
same set under the same names; `docs/design-tokens.md` says where the two still differ. Pages drifted apart when each
wrote its own hex values and pixel sizes, so whenever you write or change CSS:

- **Use a `--gooey-*` token for every colour, font family, font size, font weight, line height, letter spacing, border
  radius and spacing** (margin, padding, gap, inset, top/right/bottom/left): `color: var(--gooey-ink)`,
  `gap: var(--gooey-space-3)`, `font-size: var(--gooey-text-md)`, `font-weight: var(--gooey-weight-semibold)`,
  `line-height: var(--gooey-leading-tight)`, `border-radius: var(--gooey-radius-xs)`. Never a hex, `rgb()`,
  `hsl()`, colour name, or a px/rem/em value for any of those. `0`, `auto` and percentages are fine.
- **If no token fits, stop and ask.** Don't write the raw value, don't round to the nearest token without saying so,
  and don't add a token on your own. Say which token is closest and what the design asked for.
- **Don't invent or redefine tokens.** A token is added to `tokens.css` only once the team agrees: with gooey-server's
  exact name and value if the server has it, otherwise in the file's "only on these pages" block and in
  `docs/design-tokens.md`. A page never redefines a token (`:root { --gooey-ink: ... }`) or keeps a scale of its own
  (`--space-2: 8px`). It may alias a token for a role (`--text-primary: var(--gooey-ink)`) and keep layout values
  the server has no token for (`--maxw`, `--section-space`; the list is `LAYOUT` in `scripts/check_tokens.py`).
- **Don't resolve an "open" token yourself.** Where gooey-server and this repo disagree, `tokens.css` keeps this
  repo's value and says "open"; the decision is the team's.
- Widths, heights, border widths, breakpoints and durations aren't tokens.

```bash
python3 scripts/check_tokens.py
```

It checks every `<style>` block and `style=""` in `src/` (no build needed), and fails on a raw value or on a
`var(--gooey-*)` that `tokens.css` doesn't define; that includes the MegaMenu (`Header.astro`). The
generated pages' stylesheets in `language/assets/` aren't on tokens yet and aren't checked: when you edit one, use
the tokens its own `:root` already defines and add no new raw values. Colours and SVG label sizes in a page's scripts
(sovereignty's charts) aren't checked either. A value with no token goes in the script's
`EXCEPTIONS`, with its reason, only after the team has decided it. This runs in CI on every PR.

## Before opening a PR for a new or edited page

1. Before making any change, run `git status` and `git pull --ff-only` as
   described above.
2. `npm ci` (once) and `npm run build`: the checks below that read pages read `dist/`
3. `python3 scripts/check_route_clashes.py`
4. `python3 scripts/check_links.py --base origin/master`
5. `python3 scripts/check_site_header.py` (every page has a header)
   `python3 scripts/check_tokens.py` (any change to CSS under `src/`)
   `python3 scripts/check_language_pages.py` and `python3 scripts/test_language_faq.py`
   (for `/language/<name>` pages, or any change to `language/_src/` or `scripts/language_faq.py`)
   `python3 scripts/build_static_seo.py --check`, `python3 scripts/check_og_images.py` and
   `python3 scripts/build_sitemap.py --check` (every page)
   `node scripts/compare_pages.mjs --check-only` (CI runs it during the migration; see `docs/astro-migration.md`,
   section 5), and `python3 scripts/compare_tree.py` to see which served files your change touched (not in CI)
   `npx prettier --write <files>` for each file you changed in `src/` or `scripts/*.mjs`: Prettier's defaults, as
   `.prettierrc.json` and `.prettierignore` set them up (the rest of the repo isn't formatted). Not
   `npm run format` yet: it would also reformat files you didn't touch, until the one-off reformat of `src/` after
   Phase 3 of `docs/astro-migration.md` merges. After that, CI can run `npm run format:check`.
6. Actually load the page in a browser and check it — these scripts catch
   drift and dead links, not visual regressions. `python3 scripts/proxy_preview.py dist` serves the build the way
   gooey.ai does.
