# Appendix: raw CSS values on the four Phase 3 pages, before rounding

> A copy of the Phase 3 review notes (`review/phase-3-token-inventory.md`, not in git), kept here so the original
> value of every rounded declaration is on hand when a rounding is reversed. "Nearest token" columns show what the
> port did; `docs/design-tokens.md` section G and `scripts/check_tokens.py` `EXCEPTIONS` show the result in code.


What `scripts/check_tokens.py` would flag once each page is `src/pages/<route>/index.astro`, after removing what
the shared files provide (old header CSS, Domine `@font-face`, the `:root` token copies, which all equal `tokens.css`,
and the old footer rules). Counted as distinct declarations per page, the way `EXCEPTIONS` would list them.

Occurrences (each selector's declaration counted):

| Page | Flagged | Exact token | Exact by expression | No token |
|---|---|---|---|---|
| lokalibrary | 98 | 54 | 1 | 43 |
| language-evaluation | 162 | 77 | 6 | 79 |
| ecocost | 193 | 99 | 12 | 82 |
| research | 127 | 75 | 2 | 50 |
| **all** | 580 | 305 | 21 | 254 |

As `EXCEPTIONS` entries (one per distinct declaration per file, which is how `check_tokens.py` keys them): 363 distinct
flagged declarations; **203 would need an entry** if only exact matches (sections 1 and 2) are converted
(lokalibrary 36, language-evaluation 67, ecocost 62, research 38).

## 1. Exact matches I would convert (no visible change)

- colour `#fff` → `--gooey-white`; `rgb(0, 153, 138)` → `--gooey-teal-700`
- font-size 12/13/14/16/20/24/32px → `--gooey-text-xs/sm/md/base/lg/xl/2xl`
- font-weight 400/500/600/700 → `--gooey-weight-*`
- line-height 1, 1.2, 1.5 and 100%, 120%, 150% → `--gooey-leading-none/tight/normal`. **Caveat:** a percentage
  line height is inherited as a length, a unitless one as a factor, so a child with another font size can change.
  I'd compare computed styles of every element before/after (as Phase 2 did) and keep the % ones that change as exceptions.
- letter-spacing 0.04em → `--gooey-tracking-caps`
- radius 8/10/12/16/32/99px → `--gooey-radius-xs/sm/md/lg/pill/full`
- spacing 4/8/12/16/20/24px (and -4px) → `--gooey-space-1..6`

## 2. Exact by expression (no visible change, but a pattern you should approve)

- `rgba(255, 255, 255, 0.35)` → exact as color-mix(in srgb, var(--gooey-white) 35%, transparent) — ecocost `.badge-soon`
- `rgba(255, 255, 255, 0.7)` → exact as color-mix(in srgb, var(--gooey-white) 70%, transparent) — ecocost `.badge-soon`; ecocost `.cta-card.primary p`; lokalibrary `.cta-card.primary p`
- `rgba(255, 255, 255, 0.1)` → exact as color-mix(in srgb, var(--gooey-white) 10%, transparent) — ecocost `.pg-code-head`
- `rgba(255, 255, 255, 0.6)` → exact as color-mix(in srgb, var(--gooey-white) 60%, transparent) — ecocost `.pg-code-head`
- `50%` → same as --gooey-radius-full (99px) if the element is at most 198px; check computed style — ecocost `.pg-legend i`; language-evaluation `.hero .byline .dot`; language-evaluation `.image-lightbox-close`; research `.paper-orgs img`
- `rgba(10, 16, 33, 0.82)` → exact as color-mix(in srgb, var(--gooey-ink) 82%, transparent) — ecocost `.spotlight`
- `rgba(0, 0, 0, 0.12)` → exact: var(--gooey-shadow-md) — ecocost `.spotlight img`
- `rgba(255, 255, 255, 0.14)` → exact as color-mix(in srgb, var(--gooey-white) 14%, transparent) — ecocost `.spotlight-close`
- `rgba(255, 255, 255, 0.24)` → exact as color-mix(in srgb, var(--gooey-white) 24%, transparent) — ecocost `.spotlight-close:hover`
- `rgba(10, 16, 33, 0.05)` → exact as color-mix(in srgb, var(--gooey-ink) 5%, transparent) — ecocost `.tbl-wrap`
- `rgba(10, 16, 33, 0.06)` → exact as color-mix(in srgb, var(--gooey-ink) 6%, transparent) — ecocost `figure.figure img`
- `rgba(0, 153, 138, 0.2)` → exact as color-mix(in srgb, var(--gooey-teal-700) 20%, transparent) — language-evaluation `.hero-workflow img`
- `rgba(10, 16, 33, 0.1)` → exact as color-mix(in srgb, var(--gooey-ink) 10%, transparent) — language-evaluation `.hero-workflow img`
- `rgba(255, 255, 255, 0.55)` → exact as color-mix(in srgb, var(--gooey-white) 55%, transparent) — language-evaluation `.image-lightbox-close`
- `rgba(10, 16, 33, 0.68)` → exact as color-mix(in srgb, var(--gooey-ink) 68%, transparent) — language-evaluation `.image-lightbox::backdrop`

`color-mix(in srgb, var(--gooey-ink), var(--gooey-white) 20%)` is already used in `Header.astro`.

## 3. No token: each needs your call (nearest token, or an `EXCEPTIONS` entry)

### Colours

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `#7fe7db` | 127, 231, 219, 1 | 3 | ecocost `.cta-card.primary .ic`; ecocost `.pg-code-head button`; lokalibrary `.cta-card.primary .ic` |
| `#8a2d1c` | 138, 45, 28, 1 | 1 | ecocost `.pg-status.error` |
| `#e6edf3` | 230, 237, 243, 1 | 1 | ecocost `.pg-code pre` |
| `#f0c2b8` | 240, 194, 184, 1 | 1 | ecocost `.pg-status.error` |
| `#fdf4f2` | 253, 244, 242, 1 | 1 | ecocost `.pg-status.error` |
| `rgb(113, 117, 128)` | 113, 117, 128, 1 | 1 | language-evaluation `.theory-timeline` |
| `rgb(35, 40, 55)` | 35, 40, 55, 1 | 1 | language-evaluation `.tab-button` |
| `rgb(42, 40, 186)` | 42, 40, 186, 1 | 5 | language-evaluation `.tab-button:focus-visible`; language-evaluation `.tab-button:hover`; language-evaluation `.tab-button[aria-selected="true"]`; language-evaluation `.theory-phase-heading` |
| `rgba(0, 0, 0, 0.24)` | 0, 0, 0, 0.24 | 1 | language-evaluation `.image-lightbox-close` |
| `rgba(0, 0, 0, 0.35)` | 0, 0, 0, 0.35 | 1 | language-evaluation `.image-lightbox img` |

### Font sizes

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `12.5px` | nearest --gooey-text-xs = 12 | 1 | language-evaluation `.ref-list` |
| `14.5px` | nearest --gooey-text-md = 14 | 2 | language-evaluation `.hero .byline`; language-evaluation `.steps li p` |
| `15px` | nearest --gooey-text-md = 14 | 6 | ecocost `.pg-form select, .pg-form input`; ecocost `.pg-status`; ecocost `.steps p`; language-evaluation `.cols3 p` |
| `16.5px` | nearest --gooey-text-base = 16 | 1 | language-evaluation `.sec-sub` |
| `17px` | nearest --gooey-text-base = 16 | 3 | ecocost `.hero-lede`; lokalibrary `.hero-lede`; research `.hero-lede` |
| `18px` | nearest --gooey-text-base = 16 | 7 | ecocost `.coalition h3`; ecocost `.spotlight-close`; language-evaluation `.refs h3`; lokalibrary `.cards h3` |
| `19px` | nearest --gooey-text-lg = 20 | 7 | ecocost `.cta-card h3`; ecocost `.hero-dek`; ecocost `.steps h3`; ecocost `.tbl-head` |
| `22px` | nearest --gooey-text-lg = 20 | 9 | ecocost `.cta-card .ic`; ecocost `.hero-dek`; ecocost `.step-n`; language-evaluation `.ack h3` |
| `26px` | nearest --gooey-text-xl = 24 | 5 | ecocost `h2.sec-title`; language-evaluation `h2.sec-title`; lokalibrary `h2.sec-title`; research `.profile .avatar-fallback` |
| `28px` | nearest --gooey-text-xl = 24 | 2 | language-evaluation `.hero .dek`; lokalibrary `.cards .bignum` |
| `30px` | nearest --gooey-text-2xl = 32 | 2 | ecocost `.pg-stats b`; lokalibrary `.stats b` |
| `34px` | nearest --gooey-text-2xl = 32 | 3 | language-evaluation `.theory-links h3`; language-evaluation `h2.sec-title`; lokalibrary `.cards .bignum` |
| `38px` | nearest --gooey-text-2xl = 32 | 1 | ecocost `.hero h1` |
| `42px` | nearest --gooey-text-2xl = 32 | 1 | language-evaluation `.hero h1` |
| `44px` | nearest --gooey-text-2xl = 32 | 1 | research `.hero h1` |
| `58px` | nearest --gooey-text-2xl = 32 | 1 | ecocost `.hero h1` |
| `64px` | nearest --gooey-text-2xl = 32 | 1 | research `.hero h1` |
| `84px` | nearest --gooey-text-2xl = 32 | 1 | language-evaluation `.hero h1` |
| `0.92em` | relative unit | 1 | ecocost `code` |
| `1.4vw` | relative unit | 2 | ecocost `.hero-lede`; lokalibrary `.hero-lede` |
| `1.6vw` | relative unit | 1 | research `.hero-lede` |
| `2.2vw` | relative unit | 1 | ecocost `.two-col h3` |
| `2.5vw` | relative unit | 1 | language-evaluation `.hero .dek` |
| `2.6vw` | relative unit | 2 | ecocost `.pg-stats b`; lokalibrary `.stats b` |
| `2vw` | relative unit | 2 | ecocost `.hero-dek`; lokalibrary `.hero-dek` |
| `3.4vw` | relative unit | 4 | ecocost `h2.sec-title`; language-evaluation `h2.sec-title`; lokalibrary `h2.sec-title`; research `h2.sec-title` |
| `3vw` | relative unit | 2 | language-evaluation `.theory-links h3`; lokalibrary `.cards .bignum` |
| `5.6vw` | relative unit | 1 | ecocost `.hero h1` |
| `7vw` | relative unit | 2 | language-evaluation `.hero h1`; research `.hero h1` |

### Line heights

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `1.02` | nearest --gooey-leading-= 1 | 1 | language-evaluation `.hero h1` |
| `1.12` | nearest --gooey-leading-tight = 1.2 | 1 | language-evaluation `h2.sec-title` |
| `1.25` | nearest --gooey-leading-tight = 1.2 | 1 | language-evaluation `.theory-card h4` |
| `1.3` | nearest --gooey-leading-tight = 1.2 | 1 | language-evaluation `.theory-phase-heading` |
| `1.34` | nearest --gooey-leading-tight = 1.2 | 1 | language-evaluation `.hero .dek` |
| `1.4` | nearest --gooey-leading-normal = 1.5 | 1 | language-evaluation `.image-lightbox-caption` |
| `1.55` | nearest --gooey-leading-normal = 1.5 | 2 | language-evaluation `.theory-card p`; research `.citation-panel p` |
| `1.6` | nearest --gooey-leading-normal = 1.5 | 3 | language-evaluation `.cols3 p`; language-evaluation `.sec-sub`; language-evaluation `.steps li p` |
| `1.65` | nearest --gooey-leading-normal = 1.5 | 2 | language-evaluation `.ref-list`; language-evaluation `.tab-panel p` |
| `1.9` | nearest --gooey-leading-normal = 1.5 | 1 | language-evaluation `.ack ul` |
| `106%` | nearest --gooey-leading-= 1 | 1 | ecocost `.hero h1` |
| `110%` | nearest --gooey-leading-tight = 1.2 | 4 | ecocost `h2.sec-title`; lokalibrary `.cards .bignum`; lokalibrary `h2.sec-title`; research `h2.sec-title` |
| `130%` | nearest --gooey-leading-tight = 1.2 | 4 | ecocost `.coalition h3`; lokalibrary `.cards h3`; research `.focus h3`; research `.paper-title` |
| `140%` | nearest --gooey-leading-normal = 1.5 | 6 | ecocost `.hero-dek`; lokalibrary `.hero-dek`; research `.card li .title`; research `.paper-authornames` |
| `145%` | nearest --gooey-leading-normal = 1.5 | 1 | ecocost `.steps ul` |
| `155%` | nearest --gooey-leading-normal = 1.5 | 4 | ecocost `.cta-card p`; ecocost `.steps p`; lokalibrary `.cta-card p`; lokalibrary `.steps p` |
| `160%` | nearest --gooey-leading-normal = 1.5 | 2 | ecocost `.hero-lede`; lokalibrary `.hero-lede` |

### Letter spacing

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `-0.018em` | none | 1 | language-evaluation `.hero h1` |
| `-0.01em` | none | 2 | ecocost `.hero h1`; research `.hero h1` |
| `0.05em` | none | 1 | ecocost `.badge-soon` |
| `0.06em` | none | 1 | research `.paper-type` |
| `0.07em` | none | 1 | ecocost `table.tbl th` |
| `0.14em` | none | 1 | language-evaluation `.hero .tag` |

### Radii

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `6px` | nearest --gooey-radius-xs = 8 | 1 | ecocost `.pg-mix` |
| `14px` | nearest --gooey-radius-md = 12 | 1 | language-evaluation `.steps li` |
| `20px` | nearest --gooey-radius-lg = 16 | 2 | ecocost `.cta-card`; lokalibrary `.cta-card` |
| `24px` | nearest --gooey-radius-lg = 16 | 1 | research `.card` |

### Spacing (margin, padding, gap, inset, offsets)

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `2px` | nearest --gooey-space-1 = 4 | 1 | research `.paper-logo` |
| `3px` | nearest --gooey-space-1 = 4 | 1 | research `.paper-orgs img[alt="Gooey.AI"]` |
| `6px` | nearest --gooey-space-1 = 4 | 13 | ecocost `.badge-soon`; ecocost `.cta-btn`; ecocost `.pg-form label`; ecocost `.pg-legend i` |
| `7px` | nearest --gooey-space-2 = 8 | 2 | research `.copy-citation`; research `.pdf-btn, .cite-btn` |
| `10px` | nearest --gooey-space-2 = 8 | 16 | ecocost `.cta-btn`; ecocost `.cta-card`; ecocost `.pg-form select, .pg-form input`; ecocost `.pg-status` |
| `11px` | nearest --gooey-space-3 = 12 | 2 | research `.chip`; research `.copy-citation` |
| `-14px` | nearest --gooey-space-3 = 12 | 1 | language-evaluation `.image-lightbox-close` |
| `14px` | nearest --gooey-space-3 = 12 | 13 | ecocost `.badge-soon`; ecocost `.pg-code pre, .pg-json pre`; ecocost `.pg-code-head`; ecocost `.pg-form` |
| `15px` | nearest --gooey-space-4 = 16 | 1 | language-evaluation `.theory-timeline` |
| `-18px` | nearest --gooey-space-4 = 16 | 2 | language-evaluation `.image-lightbox-close` |
| `18px` | nearest --gooey-space-4 = 16 | 15 | ecocost `.hero .tag`; ecocost `.hero-dek`; ecocost `.pg-block`; ecocost `.pg-stats > div` |
| `19px` | nearest --gooey-space-5 = 20 | 1 | language-evaluation `.theory-timeline` |
| `22px` | nearest --gooey-space-5 = 20 | 6 | ecocost `.coalition > div`; ecocost `.pills`; language-evaluation `.hero h1`; lokalibrary `.aims` |
| `28px` | nearest --gooey-space-6 = 24 | 16 | ecocost `.cta-card`; ecocost `.cta-grid`; ecocost `.pg`; ecocost `h2.sec-title` |
| `30px` | nearest --gooey-space-6 = 24 | 1 | language-evaluation `.hero .dek` |
| `32px` | nearest --gooey-space-6 = 24 | 11 | ecocost `.figure-grid`; ecocost `.pg`; ecocost `.tbl-head`; language-evaluation `.hero-inner` |
| `36px` | nearest --gooey-space-6 = 24 | 3 | language-evaluation `.partner-logos`; research `.empty`; research `.paper` |
| `40px` | nearest --gooey-space-6 = 24 | 7 | ecocost `.hero`; language-evaluation `.hero`; language-evaluation `.wrap`; lokalibrary `.hero` |
| `44px` | nearest --gooey-space-6 = 24 | 1 | language-evaluation `.hero-workflow` |
| `-48px` | nearest --gooey-space-6 = 24 | 5 | ecocost `.skip-link`; language-evaluation `.skip-link`; language-evaluation `.theory-phase-heading img`; lokalibrary `.skip-link` |
| `48px` | nearest --gooey-space-6 = 24 | 5 | ecocost `.hero`; ecocost `.spotlight`; language-evaluation `.theory-phases`; lokalibrary `.hero` |
| `56px` | nearest --gooey-space-6 = 24 | 3 | language-evaluation `.wrap`; language-evaluation `style=""` |
| `60px` | nearest --gooey-space-6 = 24 | 5 | ecocost `.hero`; ecocost `.two-col`; lokalibrary `.hero`; research `.hero` |
| `-64px` | nearest --gooey-space-6 = 24 | 1 | language-evaluation `.theory-phase-heading img` |
| `64px` | nearest --gooey-space-6 = 24 | 1 | language-evaluation `.theory-phases` |
| `80px` | nearest --gooey-space-6 = 24 | 4 | ecocost `.hero`; language-evaluation `.hero`; lokalibrary `.hero`; research `.hero` |
| `0.12em` | relative unit | 1 | research `.hero h1 .rule` |
| `0.1em` | relative unit | 1 | research `.hero h1 .wordmark` |
| `0.26em` | relative unit | 1 | research `.hero h1.lockup` |
| `1.2em` | relative unit | 1 | language-evaluation `.ref-list` |
| `2.4vw` | relative unit | 1 | research `.hero` |
| `2.5vw` | relative unit | 1 | research `.focus` |
| `2.6vw` | relative unit | 2 | ecocost `h2.sec-title`; lokalibrary `h2.sec-title` |
| `2vw` | relative unit | 4 | ecocost `.coalition`; lokalibrary `.cards`; lokalibrary `.stats`; research `.cards` |
| `3vw` | relative unit | 8 | ecocost `.figure-grid`; ecocost `.pg`; ecocost `ol.steps > li`; lokalibrary `.overview-grid` |
| `4vw` | relative unit | 3 | ecocost `.spotlight`; ecocost `.two-col`; research `.two-col` |
| `5vw` | relative unit | 3 | ecocost `.hero`; lokalibrary `.hero`; research `.hero` |
| `7vw` | relative unit | 2 | ecocost `.hero`; lokalibrary `.hero` |

### `font` shorthand

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `400 30px/1` | shorthand: split | 1 | language-evaluation `.image-lightbox-close` |
| `500 13px` | shorthand: split | 1 | research `.copy-citation` |
| `600 16px/1.15` | shorthand: split | 1 | language-evaluation `.tab-button` |

### Font family

| Raw | Nearest token | Uses | Where (first few) |
|---|---|---|---|
| `ui-monospace, SFMono-Regular, Menlo, monospace` | ? | 1 | ecocost `code` |

## Appendix: every declaration with no exact token, by page

### lokalibrary

- `.aims` { `gap: 10px` }
- `.aims` { `padding-left: 22px` }
- `.cards` { `gap: clamp(16px, 2vw, 20px)` }
- `.cards .bignum` { `font-size: clamp(28px, 3vw, 34px)` }
- `.cards .bignum` { `line-height: 110%` }
- `.cards > div` { `padding: 22px` }
- `.cards h3` { `font-size: 18px` }
- `.cards h3` { `line-height: 130%` }
- `.cta-btn` { `margin-top: 6px` }
- `.cta-btn` { `padding: 10px 20px` }
- `.cta-card` { `border-radius: 20px` }
- `.cta-card` { `gap: 10px` }
- `.cta-card` { `padding: 28px` }
- `.cta-card .ic` { `font-size: 22px` }
- `.cta-card h3` { `font-size: 19px` }
- `.cta-card p` { `line-height: 155%` }
- `.cta-card.primary .ic` { `color: #7fe7db` }
- `.cta-grid` { `margin-top: 28px` }
- `.hero` { `padding: calc(var(--site-header-h) + clamp(48px, 7vw, 80px)) var(--pad-x) clamp(40px, 5vw, 60px)` }
- `.hero .tag` { `margin-bottom: 18px` }
- `.hero-dek` { `font-size: clamp(19px, 2vw, 22px)` }
- `.hero-dek` { `line-height: 140%` }
- `.hero-dek` { `margin: 0 0 18px` }
- `.hero-lede` { `font-size: clamp(16px, 1.4vw, 17px)` }
- `.hero-lede` { `line-height: 160%` }
- `.overview-grid` { `gap: clamp(24px, 3vw, 40px)` }
- `.pill` { `padding: 8px 14px` }
- `.pills` { `margin: 22px 0 0` }
- `.skip-link` { `top: -48px` }
- `.stats` { `gap: clamp(16px, 2vw, 20px)` }
- `.stats` { `margin-top: 28px` }
- `.stats > div` { `padding: 18px 20px` }
- `.stats b` { `font-size: clamp(24px, 2.6vw, 30px)` }
- `.step-n` { `font-size: 22px` }
- `.steps h3` { `font-size: 19px` }
- `.steps p` { `font-size: 15px` }
- `.steps p` { `line-height: 155%` }
- `h2.sec-title` { `font-size: clamp(26px, 3.4vw, 32px)` }
- `h2.sec-title` { `line-height: 110%` }
- `h2.sec-title` { `margin: 0 0 clamp(20px, 2.6vw, 28px)` }
- `ol.steps` { `margin: 28px 0 0` }
- `ol.steps > li` { `gap: clamp(12px, 3vw, 24px)` }
- `ol.steps > li` { `padding: 28px 0` }

### language-evaluation

- `.ack h3` { `font-size: 22px` }
- `.ack h3, .refs h3` { `margin: 0 0 14px` }
- `.ack ul` { `line-height: 1.9` }
- `.chart-tools` { `gap: 8px 18px` }
- `.cols3 p` { `font-size: 15px` }
- `.cols3 p` { `line-height: 1.6` }
- `.eval-tabs` { `margin-top: 28px` }
- `.hero` { `padding: 80px 0 40px` }
- `.hero .byline` { `font-size: 14.5px` }
- `.hero .dek` { `font-size: clamp(20px, 2.5vw, 28px)` }
- `.hero .dek` { `line-height: 1.34` }
- `.hero .dek` { `margin: 0 0 30px` }
- `.hero .tag` { `letter-spacing: 0.14em` }
- `.hero h1` { `font-size: clamp(42px, 7vw, 84px)` }
- `.hero h1` { `letter-spacing: -0.018em` }
- `.hero h1` { `line-height: 1.02` }
- `.hero h1` { `margin: 0 0 22px` }
- `.hero-inner` { `padding: 0 32px` }
- `.hero-workflow` { `margin-top: 32px` }
- `.hero-workflow` { `margin: 44px 0 0` }
- `.image-lightbox img` { `box-shadow: 0 24px 70px rgba(0, 0, 0, 0.35)` }
- `.image-lightbox-caption` { `line-height: 1.4` }
- `.image-lightbox-close` { `box-shadow: 0 8px 24px rgba(0, 0, 0, 0.24)` }
- `.image-lightbox-close` { `font: 400 30px/1 var(--gooey-font-ui)` }
- `.image-lightbox-close` { `right: -18px` }
- `.image-lightbox-close` { `top: -14px` }
- `.image-lightbox-close` { `top: -18px` }
- `.partner-logos` { `gap: 24px 36px` }
- `.ref-list` { `font-size: 12.5px` }
- `.ref-list` { `line-height: 1.65` }
- `.ref-list` { `padding: 0 0 0 1.2em` }
- `.ref-list li` { `margin: 0 0 10px` }
- `.refs` { `margin-top: 28px` }
- `.refs h3` { `font-size: 18px` }
- `.sec-sub` { `font-size: 16.5px` }
- `.sec-sub` { `line-height: 1.6` }
- `.skip-link` { `top: -48px` }
- `.steps li` { `border-radius: 14px` }
- `.steps li` { `padding: 18px 20px` }
- `.steps li p` { `font-size: 14.5px` }
- `.steps li p` { `line-height: 1.6` }
- `.tab-button` { `color: rgb(35, 40, 55)` }
- `.tab-button` { `font: 600 16px/1.15 var(--gooey-font-ui)` }
- `.tab-button` { `padding-left: 18px` }
- `.tab-button` { `padding-right: 18px` }
- `.tab-button` { `padding: 16px 24px 14px` }
- `.tab-button:focus-visible` { `outline: 2px solid rgb(42, 40, 186)` }
- `.tab-button:hover` { `color: rgb(42, 40, 186)` }
- `.tab-button[aria-selected="true"]` { `border-bottom-color: rgb(42, 40, 186)` }
- `.tab-button[aria-selected="true"]` { `color: rgb(42, 40, 186)` }
- `.tab-panel` { `padding-top: 32px` }
- `.tab-panel .eval-link` { `margin-top: 18px` }
- `.tab-panel p` { `font-size: 15px` }
- `.tab-panel p` { `line-height: 1.65` }
- `.theory-card figcaption` { `gap: 10px` }
- `.theory-card h4` { `line-height: 1.25` }
- `.theory-card p` { `line-height: 1.55` }
- `.theory-links` { `margin-top: 28px` }
- `.theory-links h3` { `font-size: clamp(24px, 3vw, 34px)` }
- `.theory-links p` { `margin: 0 0 18px` }
- `.theory-phase-heading` { `color: rgb(42, 40, 186)` }
- `.theory-phase-heading` { `font-size: 22px` }
- `.theory-phase-heading` { `line-height: 1.3` }
- `.theory-phase-heading img` { `left: -48px` }
- `.theory-phase-heading img` { `left: -64px` }
- `.theory-phases` { `gap: 48px` }
- `.theory-phases` { `margin-top: 32px` }
- `.theory-phases` { `padding-left: 48px` }
- `.theory-phases` { `padding-left: 64px` }
- `.theory-timeline` { `background: rgb(113, 117, 128)` }
- `.theory-timeline` { `left: 15px` }
- `.theory-timeline` { `left: 19px` }
- `.wrap` { `padding-bottom: 40px` }
- `.wrap` { `padding-top: 40px` }
- `.wrap` { `padding: 56px var(--pad-x)` }
- `h2.sec-title` { `font-size: clamp(26px, 3.4vw, 34px)` }
- `h2.sec-title` { `line-height: 1.12` }
- `h2.sec-title` { `margin: 0 0 10px` }
- `style=""` { `margin-top: 56px` }

### ecocost

- `.badge-soon` { `gap: 6px` }
- `.badge-soon` { `letter-spacing: 0.05em` }
- `.badge-soon` { `margin-top: 6px` }
- `.badge-soon` { `padding: 8px 14px` }
- `.coalition` { `gap: clamp(16px, 2vw, 20px)` }
- `.coalition > div` { `padding: 22px` }
- `.coalition h3` { `font-size: 18px` }
- `.coalition h3` { `line-height: 130%` }
- `.cta-btn` { `margin-top: 6px` }
- `.cta-btn` { `padding: 10px 20px` }
- `.cta-card` { `border-radius: 20px` }
- `.cta-card` { `gap: 10px` }
- `.cta-card` { `padding: 28px` }
- `.cta-card .ic` { `font-size: 22px` }
- `.cta-card h3` { `font-size: 19px` }
- `.cta-card p` { `line-height: 155%` }
- `.cta-card.primary .ic` { `color: #7fe7db` }
- `.cta-grid` { `margin-top: 28px` }
- `.figure-grid` { `gap: clamp(24px, 3vw, 32px)` }
- `.hero` { `padding: calc(var(--site-header-h) + clamp(48px, 7vw, 80px)) var(--pad-x) clamp(40px, 5vw, 60px)` }
- `.hero .tag` { `margin-bottom: 18px` }
- `.hero h1` { `font-size: clamp(38px, 5.6vw, 58px)` }
- `.hero h1` { `letter-spacing: -0.01em` }
- `.hero h1` { `line-height: 106%` }
- `.hero-dek` { `font-size: clamp(19px, 2vw, 22px)` }
- `.hero-dek` { `line-height: 140%` }
- `.hero-dek` { `margin: 0 0 18px` }
- `.hero-lede` { `font-size: clamp(16px, 1.4vw, 17px)` }
- `.hero-lede` { `line-height: 160%` }
- `.pg` { `gap: clamp(20px, 3vw, 32px)` }
- `.pg` { `margin-top: 28px` }
- `.pg-block` { `padding: 18px 20px` }
- `.pg-code pre` { `color: #e6edf3` }
- `.pg-code pre, .pg-json pre` { `padding: 14px` }
- `.pg-code-head` { `padding: 8px 14px` }
- `.pg-code-head button` { `color: #7fe7db` }
- `.pg-form` { `gap: 14px` }
- `.pg-form label` { `gap: 6px` }
- `.pg-form select, .pg-form input` { `font-size: 15px` }
- `.pg-form select, .pg-form input` { `padding: 10px 12px` }
- `.pg-json summary` { `padding: 14px 20px` }
- `.pg-legend` { `gap: 6px 16px` }
- `.pg-legend i` { `margin-right: 6px` }
- `.pg-mix` { `border-radius: 6px` }
- `.pg-mix` { `margin-top: 14px` }
- `.pg-row` { `gap: 6px 12px` }
- `.pg-stats > div` { `padding: 18px 20px` }
- `.pg-stats b` { `font-size: clamp(24px, 2.6vw, 30px)` }
- `.pg-status` { `font-size: 15px` }
- `.pg-status` { `gap: 10px` }
- `.pg-status.error` { `background: #fdf4f2` }
- `.pg-status.error` { `border-color: #f0c2b8` }
- `.pg-status.error` { `color: #8a2d1c` }
- `.pg-tokens` { `gap: 10px` }
- `.pill` { `padding: 8px 14px` }
- `.pills` { `margin: 22px 0 0` }
- `.skip-link` { `top: -48px` }
- `.spotlight` { `padding: clamp(16px, 4vw, 48px)` }
- `.spotlight-close` { `font-size: 18px` }
- `.step-n` { `font-size: 22px` }
- `.steps h3` { `font-size: 19px` }
- `.steps p` { `font-size: 15px` }
- `.steps p` { `line-height: 155%` }
- `.steps ul` { `gap: 6px` }
- `.steps ul` { `line-height: 145%` }
- `.steps ul` { `padding-left: 18px` }
- `.tbl-head` { `font-size: 19px` }
- `.tbl-head` { `margin: 32px 0 4px` }
- `.tbl-wrap` { `margin-top: 14px` }
- `.two-col` { `gap: clamp(24px, 4vw, 60px)` }
- `.two-col h3` { `font-size: clamp(20px, 2.2vw, 24px)` }
- `code` { `font-family: ui-monospace, SFMono-Regular, Menlo, monospace` }
- `code` { `font-size: 0.92em` }
- `figure.figure` { `gap: 10px` }
- `h2.sec-title` { `font-size: clamp(26px, 3.4vw, 32px)` }
- `h2.sec-title` { `line-height: 110%` }
- `h2.sec-title` { `margin: 0 0 clamp(20px, 2.6vw, 28px)` }
- `ol.steps` { `margin: 28px 0 0` }
- `ol.steps > li` { `gap: clamp(12px, 3vw, 24px)` }
- `ol.steps > li` { `padding: 28px 0` }
- `table.tbl th` { `letter-spacing: 0.07em` }
- `table.tbl th` { `padding: 14px 20px` }

### research

- `.card` { `border-radius: 24px` }
- `.card li .title` { `line-height: 140%` }
- `.card li a, .card li > span` { `gap: 6px` }
- `.card-head .label` { `gap: 10px` }
- `.card-head h3` { `font-size: 18px` }
- `.cards` { `gap: clamp(16px, 2vw, 24px)` }
- `.chip` { `padding: 11px 16px` }
- `.chips` { `margin: 0 0 32px` }
- `.citation-panel` { `padding: 16px 18px` }
- `.citation-panel p` { `line-height: 1.55` }
- `.copy-citation` { `font: 500 13px var(--gooey-font-ui)` }
- `.copy-citation` { `padding: 7px 11px` }
- `.empty` { `padding: 36px 0` }
- `.focus` { `gap: clamp(20px, 2.5vw, 24px)` }
- `.focus > div` { `gap: 14px` }
- `.focus h3` { `font-size: 18px` }
- `.focus h3` { `line-height: 130%` }
- `.hero` { `gap: clamp(20px, 2.4vw, 28px)` }
- `.hero` { `padding: 80px var(--pad-x) clamp(40px, 5vw, 60px)` }
- `.hero h1` { `font-size: clamp(44px, 7vw, 64px)` }
- `.hero h1` { `letter-spacing: -0.01em` }
- `.hero h1 .rule` { `margin: 0 0.12em` }
- `.hero h1 .wordmark` { `margin-right: 0.1em` }
- `.hero h1.lockup` { `gap: 0.26em` }
- `.hero-lede` { `font-size: clamp(17px, 1.6vw, 20px)` }
- `.hero-side` { `padding-top: 6px` }
- `.paper` { `gap: clamp(16px, 3vw, 32px)` }
- `.paper` { `padding: 36px 0` }
- `.paper-authornames` { `line-height: 140%` }
- `.paper-authors` { `gap: 10px` }
- `.paper-body` { `gap: 10px` }
- `.paper-logo` { `margin: 2px 0` }
- `.paper-note` { `line-height: 140%` }
- `.paper-orgs` { `gap: 6px` }
- `.paper-orgs img[alt="Gooey.AI"]` { `padding: 3px` }
- `.paper-title` { `font-size: 22px` }
- `.paper-title` { `line-height: 130%` }
- `.paper-type` { `letter-spacing: 0.06em` }
- `.pdf-btn, .cite-btn` { `padding: 7px 12px` }
- `.profile .avatar-fallback` { `font-size: 26px` }
- `.profile .plink` { `gap: 6px` }
- `.profile .role` { `line-height: 140%` }
- `.profile h3` { `font-size: 18px` }
- `.profiles` { `gap: clamp(24px, 3vw, 32px)` }
- `.skip-link` { `top: -48px` }
- `.two-col` { `gap: clamp(24px, 4vw, 60px)` }
- `.two-col ul` { `gap: 10px` }
- `h2.sec-title` { `font-size: clamp(26px, 3.4vw, 32px)` }
- `h2.sec-title` { `line-height: 110%` }
- `h2.sec-title` { `margin: 0 0 clamp(24px, 3vw, 32px)` }

