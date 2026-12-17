# Phase 4, Step A: language, model and paper pages on Astro (proposal)

This is the written proposal that Phase 4 of `docs/astro-migration.md` asks for before any porting code. It covers
every Step A bullet. Decisions the maintainer must make are collected in section 11. Nothing here changes a page yet.

Sources surveyed: `language/_src/` (four languages: hausa, kikuyu, kinyarwanda, swahili), `scripts/build_*.py`,
`language_faq.py`, `seo.py`, `check_language_pages.py`, `language/assets/`, `language/data/`, the Astro layout and
components, and `origin/master` at `b5ea49c` (model EcoCost pages, #78–#81, which this branch doesn't have yet).

## 1. What is generated today

| Kind | Route | Builder | Template | Per-page input | Pages |
|---|---|---|---|---|---|
| Language | `language/<slug>/` | `build_language_pages.py` `render` | `body.tmpl`, `faq.tmpl`, `voice-note.frag` | `page.json`, `faq.json`, `picks.frag`, `featured.frag` | 4 |
| AI agent | `language/<slug>/ai-agent/` | `render_agent` | `agent.tmpl` | `agent.json` | 4 |
| Speech to text | `language/<slug>/speech-to-text/` | `render_stt` | `stt.tmpl` | `stt.json` | 1 (kinyarwanda) |
| Model | `models/<model>/<lang>/` | `build_model_pages.py` | `model.tmpl`, `model-changed.tmpl` | `models.json` + the language's files | 23 |
| Model EcoCost (master only) | `models/<model>/ecocost/` | `build_model_ecocost.py` | `model-ecocost.tmpl` | `models.json`, `models-ecocost.json` | 6 |
| Paper | `research/papers/<slug>/` | `build_papers.py` | inline `PAGE`/`STYLE` strings | `papers_content.py` `PAPERS` | 4 |

Every kind computes its numbers from `language/data/<code>/` (summary CSV, pricing, EcoCost, workflows, transcripts,
samples), and its SEO tags and share card through `scripts/seo.py`.

Things found while surveying that shape the proposal:

- **Model metadata lives in five places.** `LOGO_FILES`, `SPEECH_FILES`, `MAKERS`, `SHORT`, `LABEL_BOX` and `RING`
  in `language/assets/language-page.js:23-28,108` (Python reads them back with a regex, `build_language_pages.py:772`),
  `SHORT_MODEL` in `build_language_pages.py:811` (a copy of `SHORT`), `SOVEREIGN_MODELS`/`SOVEREIGN_SPEECH`/
  `SPEECH_ALIASES` in `build_language_pages.py:62-66`, and `models.json`. A new model means editing four of them.
- **`picks.frag` repeats numbers that are already in the data.** Each card types out its chain's Index and response
  time (`<b>85</b>`, `<b>6.9s</b>`). All 16 cards match the data today (checked with a script against
  `chains_for`), but nothing keeps them in step when a language is re-evaluated.
- **The relative-link rewrite in `language-links.js` never runs.** See section 7: the page's own `<base>` wins, so
  `document.baseURI` is always gooey.ai and the script returns early. Only its `gtag` half does anything.
- **Master's EcoCost CSS uses the old `--gy-font-serif`/`--gy-font-sans` names** (`model-ecocost.css`, 9 places),
  which this branch renamed to `--gooey-*`; and master's `check_language_pages.py` drops this branch's
  `site_paths` handling. Both need care when master is merged (Step B, model EcoCost PR).

## 2. Content model

### One language

Fields each page kind reads, and where they come from. "Data" means `language/data/<code>/`, written by
`build_language_data.py` and the `fetch_*` scripts.

| Field | Today | Language | Agent | STT | Model | Proposal |
|---|---|---|---|---|---|---|
| `slug` | page.json, agent.json | ✓ | ✓ | ✓ | ✓ | the content file's name; drop the field |
| `lang`, `endonym`, `country`, `flag`, `code` | page.json (+ agent.json, stt.json copies) | ✓ | ✓ | ✓ | ✓ | required, once |
| `snapshot` | page.json, agent.json | ✓ | ✓ | ✓ | ✓ | required, once |
| `updated` ("Aug 30, 2026") | page.json | ✓ | ✓ | ✓ | ✓ | **derived** from `snapshot` |
| `questions` (24) | page.json | ✓ | | ✓ | ✓ | **derived** from the evaluation CSV's row count |
| `layout` (`standard`/`wide`) | page.json | ✓ | | | | optional, default `standard` |
| `hero.bulk_url` | page.json | ✓ | | ✓ | ✓ | required; schema rule (section 3) |
| `hero.map` {file, alt, pin} | page.json | ✓ | | | | required (a new country needs its map SVG, see section 9) |
| `hero.voice.question` | page.json | ✓ | | ✓ | ✓ | optional (default: row 1, else first sample) |
| `hero.voice.time/text/sub` | page.json | | | | ✓ | **derived**: the model page reads these today, the language page already derives them (`hero_voice`) |
| `board.hint`, `board.note` | page.json | ✓ | | | | editorial, required |
| `board.speech_key` | page.json | ✓ | | | | **derived** from the chains' speech engines and the speech registry |
| `scatter.*`, `geometry.*` | page.json | ✓ | | | | optional with computed defaults; existing values kept so nothing moves |
| `sovereign_models`, `sovereign_speech` | page.json (optional) | ✓ | ✓ | ✓ | ✓ | optional per-language override, as today |
| `samples_intro`, `labSpeech`, `labSpeechShort` | page.json | ✓ | | | | editorial |
| `archive[]` | page.json | ✓ | | | ✓ | optional, as today |
| `agent.models`, `agent.knowledge` | agent.json | | ✓ | | | `agent:` block |
| `faq.*` (4 strings) | faq.json | ✓ | | ✓ | | `faq:` block; questions and answers stay generated by `language_faq.py` rules |
| `stt.*` | stt.json | | | ✓ | | optional `stt:` block; its presence makes the route |
| picks | **picks.frag** | ✓ | | | | structured `picks:` (below) |
| labs | **featured.frag** | ✓ | | | | structured `labs:` (below) |

**What becomes of each `.frag`.**

- `picks.frag` repeats one shape in all four languages: two or three columns, each with an icon, a title, a small
  subtitle and two chain cards (a "Voice calls" row and a "WhatsApp" row). Only the column wording and the chain
  names are editorial; the Index, the time, the link (`{{run}}`) and the `data-cta` are derived today or should be.
  It becomes:

  ```yaml
  picks:
    - { icon: cloud,    title: Private API,          sub: 7 chains,  voice: GPT-5.6 Sol + Omnilingual, whatsapp: Gemini 3.1 Pro }
    - { icon: landmark, title: Sovereign-deployable, sub: 4 chains,  voice: DeepSeek V4 + Omnilingual, whatsapp: DeepSeek V4 + Omnilingual }
  ```

  The schema checks that each chain is one evaluated chain (today's `pick_runs` rule, `build_language_pages.py:248`).
  `sub` stays text: kikuyu's columns say "Under 10 seconds" and "Score 86", not a count. Kikuyu also marks one column
  `recommended`; that's an optional flag.
- `featured.frag` is the same Intron card in every language, with the language name and the "5 of 11 chains" count
  typed in. It becomes a shared lab record plus a per-language reference:

  ```yaml
  labs: [intron]          # language/_src/labs.json holds Intron's logo, map, site, blurb and points
  ```

  The points ("Proven in Rwanda: Irembo piloted it…") are about the lab, not the language, except where they name the
  language. I'd keep `points` per language as an optional override, since "Kinyarwanda, English and French in one
  model" is language-specific. The count and the ranked list are derived from the chains whose speech step is the
  lab's.
- `voice-note.frag` is markup shared by every page, with `{{…}}` slots: it becomes `VoiceNote.astro`. Its waveform bar
  heights are a constant in the component.

**Where the four JSON files go.** The target is one content file per language, `language/_src/<slug>.json` (or YAML,
section 11), holding the shared fields once, plus `agent:`, `faq:`, `stt:`, `picks:` and `labs:` blocks. But the
key constraint is that Astro reads the files the Python builders read while `master` keeps adding languages. So:

1. Step B reads the existing files where they are (`page.json`, `agent.json`, `faq.json`, `stt.json`), through a
   collection loader that merges them per folder. Only the `.frag` files become fields, and Step B ships a one-off
   `scripts/frag_to_json.py` (it reuses `pick_runs`' parsing) to convert a language that arrives from `master` with
   `.frag` files.
2. Step C, with contributors told, merges each folder into one file and removes the duplicated fields (`slug`, `lang`,
   `country`, `code`, `snapshot` appear up to three times today). The converter learns the old layout, so a language
   added on `master` after that is converted in one command at the next merge.

### One model

`language/_src/models.json` becomes the only model registry: it absorbs `LOGO_FILES`, `MAKERS`, `SHORT`, `LABEL_BOX`
and `RING` from `language-page.js` and `SOVEREIGN_MODELS` (as `open`, which it already has). Speech engines get the
same treatment in a small `language/_src/speech.json` (logo, alias such as `Omni` → `Omnilingual`, self-hostable).
The page JS receives the entries it needs in its config object, so it keeps no registry of its own.

| Field | Read by | Required |
|---|---|---|
| `slug`, `maker`, `kind`, `open` | all model kinds, language page | yes |
| `logo`, `short`, `ring`, `label_box` | language page charts, agent, model | yes (moved from JS) |
| `hosted_in`, `zdr_in`, `in_region_note`, `replaces[]` | model page | no |
| `ecocost`, `runs_in[]`, `made_in`, `aa` (master) | model EcoCost | `ecocost` gates the page |

`models-ecocost.json` stays as `fetch_model_ecocost.py` writes it (it's data, from the `ecocost` package), read as a
data collection.

### One paper

`scripts/papers_content.py` already holds structured papers with Markdown-like inline text (`**strong**`, `*em*`,
`[label](url)`) and typed blocks (`p`, `h3`, `ul`, `fig`, `q`). Two options:

- **(a) JSON export.** `papers_content.py` stays the source; a tiny step dumps `PAPERS` to JSON for Astro. Least
  change, but the content stays Python.
- **(b) Markdown per paper** (`src/content/papers/<slug>.md`): frontmatter for title, description, status, authors,
  abstract, meta, PDF; the body for sections. Headings, lists and inline marks are plain Markdown. Figures, the
  numbered references and quote attributions need either `@astrojs/mdx` (the plan says ask first) or a small remark
  step, and section numbers come from frontmatter or the heading text.

I'd do (b) without MDX, in the paper PR, because the papers are prose and Markdown is the Phase 7 direction. If that
PR turns out to need MDX, it stops and asks. The paper PR is last, so this can be decided then.

## 3. Schemas (`src/content.config.ts`)

Collections, all with Zod schemas, so a missing or misspelled field fails `astro build` with the file and the field:

| Collection | Loader | Entries |
|---|---|---|
| `languages` | custom: merges `language/_src/<slug>/{page,agent,faq,stt}.json` (later one file) | 4 |
| `models` | `file('language/_src/models.json')` | 6 |
| `speech` | `file('language/_src/speech.json')` | ~8 |
| `labs` | `file('language/_src/labs.json')` | 1 |
| `modelEcocost` | `file('language/_src/models-ecocost.json')` | 6 |
| `papers` | `glob` over `src/content/papers/` (or the JSON export) | 4 |
| `prepared` | the data-preparation output (section 5) | one per page |

Use `.strict()` objects, so a misspelled optional field (`sovereign_model`) fails instead of being ignored.

**Which of `check_language_pages.py`'s invariants move where.**

| Invariant today | Where it's enforced | Becomes |
|---|---|---|
| `hero.bulk_url` is the language's own run, not `gooey.ai/bulk/` (`BULK_RE`, `build_language_pages.py:152`) | builder `SystemExit` | schema: `z.string().regex(…)` with the same message |
| every chain's model and speech engine has a logo, maker, short name, label box, ring (`check_language_pages.py` §3) | check on the page | schema: `reference('models')`/`reference('speech')` on each chain, checked in the loader |
| a pick card names exactly one evaluated chain; each column has a voice and a WhatsApp card | builder | schema (`superRefine` against the language's chains) |
| `stt.json`: each recognizer is used by some chain, its `chain` is evaluated, the top chain's speech step is listed, one has `api` | builder | schema refinements |
| `hero.voice.question` is a row of the evaluation | builder | schema refinement |
| title ≤ 60, description 120–155 characters | `seo.fit`/`seo.head` | stays in the data preparation (section 6), which fails the build the same way |
| `workflows-<snapshot>.json`, `transcripts-<snapshot>.json` exist and cover every chain | builder | data preparation, with the same "run `fetch_…`" message |
| no unfilled `{{slot}}` | builder | gone: Astro props are typed |
| page equals the generator's output; no page-level CSS; exact `<script>` list | `check_language_pages.py` | gone: nothing to drift from. The script list becomes part of the template |
| every page is linked from another; the required cross-links (language → agent, STT, each model; model → language, agent, EcoCost; STT → language, agent; EcoCost → its model's pages) | `check_language_pages.py` `check_links` | **stays a check on `dist/`**, rewritten to read the built pages and the collections for what should exist |
| images referenced by a page exist | check | stays on `dist/`: `check_links.py` checks only `<a href>` today, so it's extended to `src` |
| a generated-looking page with no source | check | gone: a page exists only because a collection entry does |

The rule: anything about one entry's own fields is a schema rule; anything about the built site as a whole (links,
orphans, files that must exist after the build) is a check on `dist/`.

## 4. Routes

One `getStaticPaths` per page kind, each from the collections:

| File | Paths |
|---|---|
| `src/pages/language/[slug]/index.astro` | every `languages` entry |
| `src/pages/language/[slug]/ai-agent/index.astro` | every entry with an `agent` block |
| `src/pages/language/[slug]/speech-to-text/index.astro` | every entry with an `stt` block (and transcripts data) |
| `src/pages/models/[model]/[language]/index.astro` | each (model, language) where the model has a chain in the language's summary CSV |
| `src/pages/models/[model]/ecocost/index.astro` | each model with `ecocost` and an entry in `models-ecocost.json` |
| `src/pages/research/papers/[slug]/index.astro` | every paper with a PDF in `public/research/pdf/` |

Derived from the same collections, so there's no list to keep by hand:

- **The footer's language list.** Today `languages.json` lists ten names, six of which have no page (shown as muted
  pills), plus flags and "All 37 languages". Languages with a page come from the collection; the planned-but-unbuilt
  names and the "All 37" text stay in `languages.json` as plain editorial content. A new language with a page needs
  no entry there (its flag comes from its own `flag` field).
- **The sitemap.** `build_sitemap.py` already walks `dist/`, so it follows automatically.
- **The header check.** `PAGES` in `site_header.py` loses each kind as it ports; Astro pages are already found in
  `dist/` by `check_site_header.py`.

## 5. Data preparation

The work: join the summary CSV, pricing and EcoCost JSON into chains; rank them; derive the hero sentence, the
recommended card, the four bar charts' geometry (`metric_charts`, about 120 lines that mirror JavaScript rounding),
agent picks, STT recognizer cards and word-level transcript comparison, model page comparisons and the EcoCost maths;
FAQ answers (`language_faq.py`); SEO strings. About 2,000 lines of Python, all of it with numbers checked against the
live pages.

| | **A. Python writes JSON (default)** | **B. Port to TypeScript** |
|---|---|---|
| Numbers | unchanged by construction | must be re-proved; JS rounding (`js_fixed`, `js_round`) is easier in TS, but every sentence needs a parity test |
| Keeping up with `master` | Python changes on master merge as Python | each Python change on master must be ported by hand until cutover |
| Work in Step B | split each `render_*` into "compute" (kept) and "markup" (moved to `.astro`) | rewrite ~2,000 lines plus tests |
| Build toolchain | Node and Python 3 (stdlib only) | Node only |
| A new language | covered by whichever way the JSON is produced (below) | nothing to run |

I'd take **A**: it keeps the numbers that are already right, and it's the only option where `master`'s Python
changes keep merging cleanly before cutover. A TypeScript port can follow after cutover, one function at a time, if
the team wants a Node-only build.

That leaves *when* the Python runs. Two options were weighed:

- **A1. At build time.** An Astro integration runs `python3 scripts/prepare_pages.py` in `astro:config:setup`, writing
  `src/data/prepared/*.json` (gitignored), which the `prepared` collection reads. Nothing to run by hand and nothing
  to go stale. Needs Python 3 on the Cloudflare Pages build image; I believe its image ships one, but I haven't
  verified it, and the review project (Phase 0) is the place to prove it before Step B merges.
- **A2. Committed JSON.** Contributors run `prepare_pages.py` and commit its output; CI fails if it's stale (as
  `build_language_pages.py --check` does today). No Python in the Cloudflare build, but one more command and one more
  stale-file failure mode.

**Decided 2026-12-17: A2.** A page is published only after someone has run the scripts locally, checked the page and
opened a PR, so the prepared JSON is reviewed in that PR like any other change, and the Cloudflare build stays
Node-only. `prepare_pages.py` writes `src/data/prepared/` (committed); `prepare_pages.py --check` runs in CI and fails
when the JSON doesn't match its inputs, as `build_language_pages.py --check` does today. This keeps one command that
the Phase 4 goal ("no builder to re-run") hoped to drop; the goal in `docs/astro-migration.md` is updated to match.
Either way, the expensive and
networked steps (`build_language_data.py`, `fetch_language_workflows.py`, `fetch_language_transcripts.py`,
`fetch_model_ecocost.py`) stay manual, as today: they fetch run pages and the `ecocost` package.

## 6. SEO and share images

- **Rules stay in `seo.py`** (A above): `fit`, `head`, `webpage`, `breadcrumbs`, `language`, the Dataset and
  ScholarlyArticle JSON-LD. `prepare_pages.py` writes each page's computed tag block and share-card description, and a
  `Seo.astro` variant renders it, the same mechanism the hand-written pages use with `src/data/seo.json` since Phase 2.
  `seo.faq(path, body)` currently scrapes the FAQ out of the rendered HTML; it takes the FAQ items directly instead,
  since they're data now.
- **Share images stay in Python** (`build_og_images.py`): they need Pillow and a Chromium browser, which the
  Cloudflare build doesn't have. Each card's hash is computed during preparation, so the page knows its
  `og-<hash>.jpg` name at build time, and `check_og_images.py` (CI) fails until the image is rendered and committed.
  The images stay where they are (`language/<slug>/og-*.jpg`, `models/…`, `public/research/papers/…`); the copy step
  in `astro.config.mjs` keeps copying them after it stops copying the pages. Their URLs don't change, so shared posts
  keep working.

So a new language needs `build_og_images.py` once, after its content is written. That's the one extra command, and
CI says so if it's skipped.

## 7. `<base>` and links

Proved through `scripts/proxy_preview.py`, on this branch's build, with a scratch copy of `dist/` holding two probe
pages (not committed):

| Probe, through the proxy (`:8797`, gooey.ai's stand-in; CDN `:8798`, pages.dev's) | Result |
|---|---|
| `language/kinyarwanda` today: `document.baseURI` | `http://127.0.0.1:8797/language/`: its own `<base href="/language/">` comes first and wins; the injected CDN base is ignored |
| its links `kinyarwanda/ai-agent/`, `../models/deepseek-v4/kinyarwanda/`, `swahili/` | all resolve on the proxy (gooey.ai) |
| `language-links.js` rewrite | never runs: `base.host === location.host`. `gtag` is defined and received calls |
| its CSS `assets/language-page.css` | requested on the proxy, which 308s it to the CDN (one redirect per asset) |
| probe without its own `<base>`: `document.baseURI` | the CDN folder, `http://127.0.0.1:8798/language/zz-probe/ai-agent/` |
| its links before `language-links.js` | all on the CDN (they would leave gooey.ai); after it, all on the proxy; a click sent `cta_click` with the proxy URL |
| its root-absolute assets (`/language/assets/…`) | loaded straight from the CDN, no redirect |
| `digital-public-good`'s built HTML with `<base href="/language/">` added (the MegaMenu and Footer under a generated page's base) | MegaMenu icons (`/mega-menu/*.svg`) load via the proxy's 308; the footer logo resolves to `/language/assets/gooey-logo-horizontal.png`, which exists |

**Proposal: keep the page's own `<base>` (`/language/`, `/models/`, `/research/`) before the placeholder, write every
link between generated pages root-absolute (`/language/kinyarwanda/ai-agent/`), and delete the rewrite half of
`language-links.js`, keeping its `gtag` listener.**

- Links stay on gooey.ai without JavaScript, so crawlers that read `<base>` see gooey.ai URLs. Dropping the base would
  make them see pages.dev URLs until the script runs.
- Root-absolute links don't depend on page depth (the ai-agent probe's `../kinyarwanda/…` resolved one folder too
  deep, the kind of mistake relative links invite) and `check_links.py` already resolves them against `dist/`.
- `BaseLayout` gets an optional `base` prop that writes `<base href>` before `<!-- GOOEY-BASE-HREF -->`. The footer's
  page-relative logo already works under it.
- Cost: assets go through gooey.ai's 308, as they do today. Not verified on the real gooey.ai: that `/mega-menu/…`
  and `/_astro/…` paths reach the static-page proxy rather than a Gooey route. They have file extensions, so rule 2 of
  section 3 should apply, but the first Step B PR checks it on the review deploy.

## 8. Chrome, CSS and JS

### Chrome (decided 2026-12-16)

MegaMenu, shared `Footer`, `tokens.css` on the language, agent, STT, model and EcoCost pages. The "Other languages"
list goes in the footer's default slot; each kind's note goes in `footer-note` ("Gooey Language Index v1.0 · Source
chart, Aug 30, 2026"). The greys adopt the shared values (Phase 2 decision 3).

**Paper pages.** Today they have no header, footer or Login, only a sticky top bar (back to Research, status, PDF).
I'd give them the MegaMenu and the Footer ("Gooey.AI Research" note, as on the research index), and keep the top bar
below the header as the paper's own toolbar. Reasons: every other Astro page has them; the research index links into
them, so the reader leaves the site's navigation behind today; and `check_site_header.py`'s exemption list goes away.
**Decided 2026-12-17: they get the chrome.** The paper PR puts them on `BaseLayout` with `<base href="/research/">`,
so the MegaMenu's Login becomes their first `>Login<` and the exemption for them in `check_site_header.py` (and in
section 3, rule 3 of the plan) goes. The toolbar's `position: sticky` top and the sections' `scroll-margin-top`
(`var(--site-header-h, 60px)` today, a variable nothing defines) move below the MegaMenu's height.

### `--gooey-blue` (maintainer decision before Step B)

`tokens.css` defines `--gooey-blue` as sovereignty's light blue `rgb(120, 158, 214)`. The language CSS uses the same
name for Figma's brand indigo (`#3430b8`, `#3531bc`, and `--brand-blue` `#2f2db5`, which it aliases to `--gooey-blue`).
Once these pages load `tokens.css`, the indigo becomes the light blue. Screenshots, rendered through the proxy
imitation at 1280px, today against `--gooey-blue`/`--brand-blue` set to the `tokens.css` value:

| | Today (indigo) | With `tokens.css`'s `--gooey-blue` |
|---|---|---|
| Language hero ("Most accurate · Sovereign") | ![](phase-4-proposal/blue-language-today.png) | ![](phase-4-proposal/blue-language-tokens.png) |
| Speech-to-text player (selected clip, run link) | ![](phase-4-proposal/blue-stt-today.png) | ![](phase-4-proposal/blue-stt-tokens.png) |

The light blue on white is about 2.7:1, below the 4.5:1 WCAG needs for text; `docs/design-tokens.md` already notes the
MegaMenu's CTA links fail for the same reason (they use `--gooey-blue` where Figma says `#2f2db5`). Options:

1. **`--gooey-blue` becomes the brand indigo `#2f2db5`** (Figma's `brand/blue`). Cheap: outside the language CSS,
   the light value is used only by the MegaMenu's CTA links (sovereignty defines it but never uses it), and those
   links get Figma's colour and pass contrast. **Decided 2026-12-16.**
2. A new token for the indigo, keeping `--gooey-blue` light. Two "blue" tokens, and the MegaMenu keeps failing
   contrast unless it switches.
3. Accept the light blue on these pages. Fails contrast on text.

`--gooey-blue-soft` looks like the same clash but isn't one. `language-page.css` defines it as a pale lilac
(`#eeefff` at line 24, `#f0efff` at line 207), but no rule reads it: there is no `var(--gooey-blue-soft)` in
`language/assets/` on this branch or on `master`, and neither hex value appears anywhere else (checked 2026-12-17).
The same is true of `--gooey-lilac`. So the port deletes those definitions, the language pages need no new token,
and `tokens.css`'s `rgb(184, 212, 238)` (used on ecocost, lokalibrary and sovereignty) is left alone. If a later design
brings the lilac back, it gets a token of its own then.

### CSS: about 7,000 lines

| File | Lines | Raw hex | `px` values | Notes |
|---|---|---|---|---|
| `language-page.css` | 3,690 | 72 | 1,233 | the base for every kind: crumbs, buttons, voice note, FAQ, footer, plus the language page |
| `language-model.css` | 1,226 | 21 | 401 | `.md-*`; overrides crumbs, samples, FAQ, CTA |
| `model-ecocost.css` (master) | 1,220 | 13 | ~314 | `.mo-*`; its own buttons, badge, FAQ, CTA, tooltip |
| `language-agent.css` | 622 | 10 | 186 | |
| `language-stt.css` | 630 | 8 | 168 | |
| paper inline `STYLE` | ~370 | 8 (all in `:root`) | | |

Plan, per kind's PR:

- **Shared parts become components with scoped CSS**, written once on tokens: `VoiceNote`, `Crumbs`, `Button` (the
  `hero-btn` primary/secondary pair; EcoCost's `.mo-btn` folds into it), `Faq` (four kinds each style their own
  today), `CtaBand`, `LanguageList` (footer pills), `ChainName` (model logo + speech logo + name, drawn in at least six
  places), `MoreCards`. About a third of `language-page.css` is these.
- **Page-specific parts stay one stylesheet per kind**, imported by its route (inlined, Phase 2 decision 6), with
  every colour, font size, weight, line height, radius and spacing on a `--gooey-*` token (Phase 3 decisions 1 and 2:
  round to the nearest token, the larger on a tie; no `clamp()`/`vw`). The page `:root` overrides
  (`language-page.css:15-28,200-210,285-296`) are deleted rather than ported.
- **Chart geometry stays exact.** The bar charts and scatter place elements by computed pixels (`--k`, `--b`,
  `left:…px`, the 212px plot, `LABEL_BOX`); like language-evaluation's timeline, they go in `check_tokens.py`'s
  `EXCEPTIONS` with their reason, as layout rather than spacing.
- `check_tokens.py` covers each kind's files from its PR on.

Expect visible changes from the rounding (as in Phase 3); each PR lists them with before/after screenshots.

### JS: about 900 lines

`language-page.js` (476), `language-samples.js` (218), `language-agent.js` (80), `language-model.js` (46),
`language-stt.js` (33), `language-links.js` (22), `model-ecocost.js` (137, master). They stay vanilla scripts
(`is:inline` or plain `<script src>` from `public/`), reading the same `window.*_PAGE` config, so behaviour is
unchanged. Changes: the registries move out (section 2) and arrive in the config; each script's `#siteHeader`
`.scrolled` listener goes (the MegaMenu has its own); `language-links.js` keeps only the `gtag` listener.

## 9. Adding a language (as `AGENTS.md` section 5 would say it)

1. Ask the team for the language's bulk evaluation run URL.
2. `python3 scripts/build_language_data.py --csv … --code xxx --lang Name --country CC --date YYYY-MM-DD --samples …`
   writes `language/data/xxx/`. Then `python3 scripts/fetch_language_workflows.py <slug>` (and
   `fetch_language_transcripts.py <slug>` if it will have a speech-to-text page).
3. Write `language/_src/<slug>.json`: names, `code`, `snapshot`, `hero.bulk_url`, `hero.map`, the board wording,
   `picks`, `labs`, and optionally `agent`, `faq`, `stt`. Copy an existing one; the schema names any missing field.
4. `python3 scripts/prepare_pages.py` writes the language's prepared JSON (numbers, FAQ, SEO tags); commit it.
5. `npm run build`. Every page for the language, its model pages, the footer lists and the sitemap follow.
6. `python3 scripts/build_og_images.py` to render its share cards; commit them.
7. The usual checks, including `prepare_pages.py --check`.

No HTML, no `site_header.py`, no `languages.json`; one preparation command, checked in CI. What it may still need, said plainly:

- **A new country's map SVG** (`hero.map.file`, the dotted LED map, made in Figma). Four exist (Rwanda, Kenya, Nigeria
  ×2). A language from a country that has one needs nothing.
- **A new model or speech engine**: one entry in `models.json` or `speech.json` (logo, maker, short name, ring colour,
  label box), plus its logo SVG.
- **A new flag** in `language/assets/flags/` if the country has none (six exist).

## 10. Step B: PR sequence

**Numbers can't move.** The content files hold only wording and settings; every number, unit and chart position
comes from `language/data/` through the same Python functions as today (section 5). So each PR's DOM compare treats
any difference in a number, unit, rank, bar height or chart position as a failure, not as a listed difference. Only
the chrome, token rounding and markup structure may differ.

Each PR merges `master` first (rule 3), compares its kind against the Python output of the same commit
(`compare_pages.mjs` plus a DOM compare of `<main>`), lists every difference (the chrome and token rounding are
intended), removes that kind's Python rendering, templates and `PAGES` entries, stops `astro.config.mjs` copying its
HTML, and proves through the proxy imitation that `cta_click` still reaches `gtag`.

1. **Language** (`language/[slug]/`). Also lays the ground the rest need: `content.config.ts` with `languages`,
   `models`, `speech`, `labs`; `prepare_pages.py` with its `--check` in CI; the registries out of `language-page.js`;
   `frag_to_json.py` and the converted `picks`/`labs`; `BaseLayout`'s `base` prop; the shared components; the
   rewritten link check. The biggest PR; it ships the priority.
2. **AI agent.**
3. **Speech to text.**
4. **Model** (`models/[model]/[language]/`).
5. **Model EcoCost.** Merges master's #78–#81, remaps `--gy-font-*`, reconciles master's `check_language_pages.py`
   with this branch's `site_paths` handling, adds `modelEcocost`.
6. **Paper.** Content to Markdown (or the JSON export); MegaMenu and Footer, with the paper's toolbar below.

Then Step C: add a language from the documented steps, list what it took, merge the per-language folders into one
file, and rewrite `AGENTS.md` section 5.

## 11. Decisions for the maintainer

1. **`--gooey-blue`**: decided 2026-12-16, the brand indigo `#2f2db5`. The language pages' `--gooey-blue-soft`
   lilac turned out to be defined but never used, so it is deleted and needs no token (section 8).
2. **When the Python data preparation runs**: decided 2026-12-17, run locally and committed, with a staleness check
   in CI (A2, section 5).
3. **Paper pages**: decided 2026-12-17, MegaMenu and Footer, with the paper's toolbar below the header (section 8).
4. **One content file per language**: decided 2026-12-17, one JSON file per language at Step C (section 2). JSON, so
   `prepare_pages.py` reads it with the standard library. The language, ai-agent, speech-to-text and model pages all
   read their blocks from that one entry. The fields duplicated across today's files (`slug`, `lang`, `country`,
   `code`, `snapshot`) agree in all four languages (checked 2026-12-17), so the merge loses nothing.

Proposed without needing a decision unless the maintainer objects: keep the own `<base>` with root-absolute links
(section 7, proved); Python stays the source of the numbers and the SEO rules (section 5); share images stay a
committed, checked Python step (section 6).

## Not verified

- That `/mega-menu/…` and `/_astro/…` reach the static-page proxy on the real gooey.ai (section 7). Only the imitation
  was tested.
- Master's model EcoCost pages were surveyed from `origin/master`'s source, not built or loaded.
- The screenshots override two custom properties on today's pages; they show the colour change, not a ported page.
