# Design token decisions for gooey-static-pages

For the designer, and the Claude helping them. Every place where this repo's design tokens disagree with
gooey-server or with Figma, with the options and an empty **Decision** line for each. Fill the decisions in (or
have Claude do it as you decide), then have Claude apply them using the last section, **Applying the decisions**.

Nothing here has been decided yet unless it says so. Every value below still renders as it does today.

## The sources, and how they disagree

| Source | Where | State |
|---|---|---|
| **gooey-server `master`** (the live app) | `gooey-gui/app/styles/app.css` in the gooey-server repo | The design system this repo follows |
| **gooey-server's Figma sync** | commit `df90cf77`, "style: sync gooey design tokens to Figma values" (2026-12-14), on branch `feat/ask-gooey-model-picker` | **Not merged** to gooey-server `master` |
| **Figma, MegaMenu file** | figma.com/design/748S0rwiJoJBnEDeZWtWq4/MegaMenu, page "Mega menu" (GAIDS variables) | The new header's design |
| **This repo** | `src/styles/tokens.css`; open items in `docs/design-tokens.md` | Matches gooey-server `master`, except where listed |

"Used" counts are `var(--gooey-…)` references in each page's source, on the commit this branch starts from. Page
names: the Astro pages are `digital-public-good`, `lokalibrary`, `language-evaluation`, `ecocost`, `research`;
"MegaMenu" is the new header (`src/components/Header.astro`, `MegaLink.astro`); `sovereignty` and `rural-journalism`
are still hand-written HTML; "language CSS" is the generated language and model pages; "papers" are the four
generated research paper pages.

---

## 1. Start here: follow gooey-server's Figma sync?

One decision settles most of the conflicts below. gooey-server's unmerged commit `df90cf77` moves its tokens to the
Figma values:

| Token | gooey-server `master` = this repo | Figma sync (`df90cf77`) | Used here |
|---|---|---|---|
| `--gooey-ink-muted` (text/secondary) | `#4b587a` | `#565a66` | 81: sovereignty 18, language-evaluation 17, ecocost 16, lokalibrary 9, research 7, digital-public-good 4, language CSS 4, MegaMenu 4, papers 2 |
| `--gooey-line-soft` | `#e6e6e6` | `#e0e1e5` | 78: sovereignty 22, ecocost 13, papers 8, language-evaluation 7, lokalibrary 7, MegaMenu 7, research 6, … |
| `--gooey-line-default` | `#d9d9d9` | `#d1d3d9` | 19: ecocost 6, sovereignty 3, research 3, … |
| `--gooey-radius-sm` | 10px | 12px ("cards, menus") | 3: ecocost, language-evaluation, research |
| `--gooey-radius-md` | 12px | 16px | 10: language-evaluation 5, MegaMenu 3, ecocost 2 |
| `--gooey-ok-wash` | `#eaf6ee` | `#e6f2f0` | 0 |
| `--gooey-status-running-ink` | `#0a6d63` | `#00665c` | 0 |
| `--gooey-text-tertiary` (new) | — | `#717580` | would replace roundings: MegaMenu eyebrows (now `--gooey-ink-soft`), the language-evaluation timeline (now `--gooey-ink-meta`) |
| `--gooey-shadow-overlay` (new) | — | `0 1px 5px #0000001a` (Figma Elevation/3) | would replace the MegaMenu panels' `--gooey-shadow-sm` |

What changes on the pages if this repo follows it: secondary text becomes slightly greyer and lighter, hairlines a
little darker and cooler. The radius change needs care: `--gooey-radius-md` grows from 12 to 16px, so the MegaMenu's
cards (Figma: 12px) must move to `--gooey-radius-sm` to stay 12, and the other `radius-md` uses (language-evaluation
5, ecocost 2) either grow to 16px or move to `radius-sm`.

Options: (a) follow it here once it merges on gooey-server `master`; (b) follow it here now; (c) don't follow it, and
say which values should differ.

**Decision:** _(open)_

---

## 2. Same name, different value (against gooey-server `master`)

### 2.1 `--gooey-surface-200`

| This repo | gooey-server | Used here |
|---|---|---|
| `#f1eeea`, warm, continuing surface-50 and -100 | `#f1f2f4`, a cool grey ("the tab group's track") | 6: MegaMenu hover tint 4 (Figma's bg/hover is `#f0eeeb`, warm; rounded to this), ecocost 1, language CSS 1 |

Switching to the server's value turns the MegaMenu's hover tint cool grey, away from Figma's warm `#f0eeeb`. Options:
take the server's value; keep the warm one under another name (Figma's hover has no variable either: a new
`--gooey-bg-hover` `#f0eeeb`?); or ask gooey-server to take the warm one.

**Decision:** _(open)_

### 2.2 Font fallbacks: `--gooey-font-ui`, `--gooey-font-heading`

Both start with Inter / Domine. After that, this repo falls back to system fonts; gooey-server falls back to
`basiercircle`, the app's old face, which these pages never load. Only visible if Inter or Domine fail to load.

**Decision:** _(open)_

---

## 3. Same job, different value

### 3.1 Brand teal

| Here | gooey-server |
|---|---|
| `--gooey-teal-700` `#00998a` (44: sovereignty 13, ecocost 11, lokalibrary 9, research 5, language-evaluation 3, papers 3); `--gooey-teal-800` `#00766b` (research 1); the language CSS's own `--gooey-teal` `#007f73` (2) | `--gooey-brand` `#027d70` ("the Ask Gooey mark's green"), not used here |

Options: one brand teal everywhere (which?), or keep two (an accent and a darker brand mark).

**Decision:** _(open)_

### 3.2 Brand blue, and the MegaMenu's link colour

| Where | Value today |
|---|---|
| Figma `brand/blue` (MegaMenu "See pricing", "Open Agent Builder" … links, and their arrows) | `#2f2db5` |
| MegaMenu links in code | `--gooey-blue`, `#789ed6` (sovereignty's light blue): **2.7:1 on white, fails WCAG AA**. The arrows are Figma's exported icons and are `#2f2db5`, so text and arrow don't match today |
| Language pages' own `--gooey-blue` | `#3430b8` / `#3531bc` |
| language-evaluation tabs and timeline headings (5) | were `rgb(42, 40, 186)`, an indigo; rounded to `--gooey-ink-muted` (grey-blue) in Phase 3 |
| gooey-server | no blue token |

`--gooey-blue` in `tokens.css` is used only by the MegaMenu links (the language CSS defines its own), so setting it
to `#2f2db5` changes nothing else. Options: set `--gooey-blue` to `#2f2db5`; add `--gooey-brand-blue` `#2f2db5` (to
gooey-server too); and say whether language-evaluation's tabs go back to indigo.

**Decision:** _(open)_

### 3.3 Dimmed backdrops

| Where | Value |
|---|---|
| gooey-server `--gooey-scrim` (the app drawer) | `rgb(10 16 33 / 30%)` |
| MegaMenu, page behind an open panel | Figma: `bg/scrim` `#0a102180` at 35% opacity, about 17.5%. Code: `--gooey-scrim`, 30% (darker) |
| digital-public-good image viewer | `rgb(0 0 0 / 75%)` (an exception) |
| language-evaluation lightbox | black at 24% (close button) and 35% (image shadow), written as a mix of `--gooey-ink` |

Options: one scrim for everything; a light one (menus) and a heavy one (image viewers).

**Decision:** _(open)_

### 3.4 Control height

Buttons here are 36px (digital-public-good's `--control-height`, an exception; the MegaMenu's buttons, as Figma's v2
topbar). gooey-server's `--gooey-control-height` is 40px ("text inputs and selects"). Options: a 36px token
(`--gooey-control-height-sm`?), or 40px buttons.

**Decision:** _(open)_

### 3.5 Shadows

`--gooey-shadow-sm` and `--gooey-shadow-md` (`0 0 16px 0` at 10% and 12% black) exist only here: MegaMenu panels
(sm, 1), sovereignty and ecocost (md, 1 each). gooey-server has no shadow on `master`; its Figma sync adds
`--gooey-shadow-overlay` `0 1px 5px #0000001a` (Figma's Elevation/3, which the MegaMenu panels are drawn with).

**Decision:** _(open)_

### 3.6 Error colours (ecocost's playground)

ecocost's error box had `#8a2d1c` text, `#f0c2b8` border and `#fdf4f2` background; Phase 3 rounded them to
`--gooey-danger`, `--gooey-line-default` and `--gooey-surface-100`. gooey-server `master` already has a set for this:
`--gooey-status-error` `#b42318`, `--gooey-status-error-line` `#f5b8b0`, `--gooey-status-error-bg` `#fff4f2` (plus
`status-warn`, `status-running`, `status-ink`/`-muted`/`-line`), which this repo hasn't copied. Options: copy the
server's `status-*` tokens and use the error trio; keep the rounding.

**Decision:** _(open)_

---

## 4. Tokens only this repo has

For each: add it to gooey-server, replace it with one of the server's, or delete it.

| Token | Value | Used | Closest on the server |
|---|---|---|---|
| `--gooey-ink-soft` | `rgb(90, 98, 117)` | 18: sovereignty 13, research 2, ecocost, MegaMenu eyebrows, footer | `--gooey-text-tertiary` `#717580` (Figma sync only) |
| `--gooey-ink-meta` | `rgb(99, 99, 99)` | 21: papers 8, sovereignty 7, language-evaluation 2, research 2, ecocost, lokalibrary | `--gooey-text-tertiary` |
| `--gooey-white` | `#fff` | 51: ecocost 17, language-evaluation 13, research 6, lokalibrary 5, … | `--gooey-bg-page` `#fffefd` |
| `--gooey-surface-150` | `rgb(244, 241, 238)` | 0 | delete? |
| `--gooey-surface-300` | `rgb(235, 231, 226)` | research 1 | `--gooey-row-selected` `#eae7e3` |
| `--gooey-teal-700`, `-800` | see 3.1 | | `--gooey-brand` |
| `--gooey-blue` | see 3.2 | | none |
| `--gooey-blue-soft`, `--gooey-blue-tint` | `rgb(184, 212, 238)`, `rgb(235, 242, 251)` | 4 (ecocost 2, sovereignty, lokalibrary) and 2 (sovereignty, ecocost) | none |
| `--gooey-green` | `rgb(34, 167, 93)` | 0 | delete? |
| `--gooey-shadow-sm`, `-md` | see 3.5 | | `--gooey-shadow-overlay` (Figma sync only) |
| Language CSS only: `--gooey-teal`, `--gooey-mint`, `--gooey-yellow`, `--gooey-lilac` | `#007f73`, `#d8f7ee`, `#ffcf26`, `#e1dcff` | 2, 1, 2, 0 | decided for Phase 7 of the migration; revisit with 3.1 |

**Decisions:** _(open, one per row)_

---

## 5. Values with no token (exceptions in `scripts/check_tokens.py`, and roundings)

The space scale stops at 24px (`--gooey-space-6`) and the type scale at 2rem (`--gooey-text-2xl`). Extending them on
gooey-server's own 4px rule would remove most of these: for example `--gooey-space-8` 32px, `-14` 56px, `-16`
64px, `-20` 80px, and a `--gooey-text-3xl`.

| Where | Design value | In code today |
|---|---|---|
| MegaMenu, gap after the logo; panel padding top and bottom | 32px | rounded to 24px (panels are 16px shorter than in Figma) |
| digital-public-good, columns stacked on tablets | 32px | exception |
| Footer (every Astro page) | 54px top, 64px bottom, 32px and 22px inside | exceptions |
| Hero top on lokalibrary, language-evaluation, ecocost, research | 80px from the page top | exceptions (decided 2026-12-16) |
| digital-public-good h1 | 2.5rem (40px) | exception |
| Hero titles on the Phase 3 pages | were larger than 32px | rounded to `--gooey-text-2xl` (32px): **research's logo lockup is now half its old size** on desktop |
| MegaMenu phone group labels (Figma Heading/H3) | 18px | rounded to `--gooey-text-lg` (20px) |
| MegaMenu, gaps between links and between title and description | 2px | rounded to `--gooey-space-1` (4px) |
| MegaMenu eyebrow letter-spacing | 0.72px (0.06em) | rounded to `--gooey-tracking-caps` (0.04em) |
| language-evaluation theory timeline: indent 64/48px, line at 19/15px, icons at -64/-48px | exact | exceptions: they must line up (decided 2026-12-16) |
| language-evaluation lightbox close button at -18/-14px | exact | exceptions (decided 2026-12-16) |

Options: extend the scales (server change), or keep these as exceptions or roundings. Say which per row.

**Decision:** _(open)_

---

## 6. Roundings already applied: approve or reverse

These were rounded to the nearest token so the pages could ship; the original value of each is kept, so any can be
reversed. Full per-declaration list for the Phase 3 pages: `phase-3-raw-values.md` (next to this file).

**MegaMenu (Figma → code):** bg/hover `#f0eeeb` → `--gooey-surface-200` `#f1eeea`; text/tertiary `#717580` →
`--gooey-ink-soft`; scrim 17.5% → 30%; Elevation/3 → `--gooey-shadow-sm`; plus the spacing and type in section 5.
Figma's text/secondary, line/soft and line/default map to tokens of the same job with today's server values
(section 1).

**Phase 3 pages (colours):** `#7fe7db` → `--gooey-blue-soft`; `#8a2d1c` → `--gooey-danger`; `#f0c2b8` →
`--gooey-line-default`; `#fdf4f2` → `--gooey-surface-100`; `#e6edf3` → `--gooey-blue-tint`; `rgb(113, 117, 128)` →
`--gooey-ink-meta`; `rgb(35, 40, 55)` → `--gooey-ink`; `rgb(42, 40, 186)` (indigo) → `--gooey-ink-muted`;
translucent colours → mixes of `--gooey-ink`, `--gooey-white` or teal; `0 0 16px` at 12% → `--gooey-shadow-md`.

**Worth a look first:** research's cards went from 24px corners to `--gooey-radius-pill` (32px); the error box
(section 3.6); the indigo tabs (section 3.2); the hero titles (section 5).

**Decision:** _(open: list any to reverse)_

---

## 7. Other design calls (not tokens)

1. **Phone menu:** the Figma file's "Mobile options" page has two alternatives (drill-in, in place) to the accordion
   that's built. Keep the accordion? **Decision:** _(open)_
2. **Phone layout from 1080px down**, not Figma's 992: the desktop header needs about 1052px. OK? **Decision:**
   _(open)_
3. **Signed in**, the header's button reads "Hi, <name>" (gooey.ai swaps the exact text "Login", so the button says
   "Login", not "Log in"), and Book a demo stays visible. Figma's account menu and phone account sheet were left
   out. OK? **Decision:** _(open)_
4. **ecocost's "Get involved" cards** stop 36px short of the right edge (the section's own 1260px cap). Let them fill
   the column? **Decision:** _(open)_

---

## Applying the decisions (for Claude)

You're working in the gooey-static-pages repo, on branch `design/token-decisions`. It starts from the Phase 3 work
of the Astro migration (`docs/astro-migration.md`), so it has every page built with Astro, the MegaMenu, and the
shared tokens. Read `AGENTS.md` (sections 4 and 7), `docs/design-tokens.md` and `src/styles/tokens.css` first.

- **`src/styles/tokens.css` first block mirrors gooey-server.** Change a value there only together with the same
  change in gooey-server (`gooey-gui/app/styles/app.css`); write the server change as its own PR in that repo, or note
  it for the maintainer. Tokens only these pages have go in the file's second block. Never redefine a token inside a
  page.
- **Where things are:** Astro pages are `src/pages/<name>/index.astro`; the header `src/components/Header.astro` and
  `MegaLink.astro`, its content `src/data/mega-menu.ts`; the footer `src/components/Footer.astro`. `sovereignty` and
  `rural-journalism` are hand-written HTML in `public/` with their own `:root` copy of the tokens (they move to Astro
  later; change their copy only to keep a token's value the same everywhere). Language and model pages are generated:
  change `language/assets/*.css` and run `python3 scripts/build_language_pages.py`, never the HTML. The paper pages
  come from `scripts/build_papers.py`.
- **Exceptions:** a raw value is allowed only as an entry in `EXCEPTIONS` in `scripts/check_tokens.py`, with the
  reason and the date decided. Remove entries that a decision makes unnecessary (a stale entry fails the check).
- **Record each decision** on its line in this file, and update `docs/design-tokens.md` (take settled items out of
  its open lists).
- **Check before handing back:** `npm ci` once, then `npm run build`, `python3 scripts/check_tokens.py`,
  `python3 scripts/check_site_header.py`, and the other checks in AGENTS.md's "Before opening a PR" list. Compare
  screenshots against the start of this branch with `node scripts/compare_pages.mjs --phase tokens --base a88edfc`
  and look at the pages with `python3 scripts/proxy_preview.py dist` (desktop and phone).
- **Formatting:** run `npx prettier --write` on the files you change under `src/`. Keep the header's Login button on
  one line (it has `<!-- prettier-ignore -->`): gooey.ai swaps its exact text.
- Commit on this branch, one decision per commit where practical. Don't push to GooeyAI's repository; hand the branch
  back to the maintainer.
