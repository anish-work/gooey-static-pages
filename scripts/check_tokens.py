#!/usr/bin/env python3
"""Fail when CSS in src/ uses a raw value where a --gooey-* design token belongs.

    python3 scripts/check_tokens.py

The tokens are gooey-server's design system, in src/styles/tokens.css (AGENTS.md section 7). In every <style> block
and style="" attribute under src/, these must be built from var(--gooey-*) tokens, never written as literals:

  * colours, in any property: no #hex, rgb(), rgba(), hsl(), hsla() or colour name;
  * font-family, font-size, font-weight, line-height, letter-spacing, border-radius and the font shorthand;
  * spacing: margin, padding, gap, inset, top/right/bottom/left and scroll-margin/scroll-padding.
    0, auto and percentages are allowed; any other length must come from a var().

A page's own custom properties may only alias tokens (--text-primary: var(--gooey-ink)), except the layout values in
LAYOUT, which the server has no tokens for. Widths, heights, border widths and breakpoints aren't checked. Every
var(--gooey-*) must name a token tokens.css defines.

Not checked: src/styles/tokens.css (it defines the values). A raw value with no token yet goes in EXCEPTIONS with its
reason; an exception that no longer occurs fails too, so the list stays true.
"""

from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_paths  # noqa: E402

TOKENS = site_paths.SRC / "styles" / "tokens.css"
SKIP = {TOKENS}

# Page layout values: column widths and fluid section spacing. The server's set has nothing for them.
LAYOUT = {"--maxw", "--pad-x", "--pad-y", "--site-header-h", "--section-space", "--column-gap"}

# Decided 2026-12-16: every Phase 3 page's hero starts 80px from the top of the page, under the fixed MegaMenu.
HERO_TOP = "hero top, 80px from the page top on every Phase 3 page (decided 2026-12-16); past the 24px top of the scale"
# Kept exact (decided 2026-12-16): the theory timeline's icons sit on its line, in the list's indent.
TIMELINE = "theory timeline geometry: icon, line and indent line up (kept exact, decided 2026-12-16)"

# (file relative to src/, declaration as written, why it isn't a token yet). Each waits on a decision listed in
# docs/design-tokens.md; when one is decided, change the CSS and delete its line here.
EXCEPTIONS: list[tuple[str, str, str]] = [
    ("components/Footer.astro", "padding: 54px var(--pad-x) 64px", "sovereignty's footer spacing, past the 24px top of the scale"),
    ("components/Footer.astro", "margin-top: 32px", "sovereignty's footer spacing, past the 24px top of the scale"),
    ("components/Footer.astro", "padding-top: 22px", "sovereignty's footer spacing, off the 4px step"),
    ("pages/digital-public-good/index.astro", "--control-height: 36px", "the server's control height is 40px"),
    ("pages/digital-public-good/index.astro", "font-size: 2.5rem", "the h1, past the server's largest step (2rem)"),
    ("pages/digital-public-good/index.astro", "background: rgb(0 0 0 / 75%)", "image viewer backdrop; the scrim is 30%"),
    ("pages/digital-public-good/index.astro", "gap: 32px", "stacked columns on tablets, past the 24px top of the scale"),
    ("pages/ecocost/index.astro", "padding: 80px var(--pad-x) var(--gooey-space-6)", HERO_TOP),
    ("pages/lokalibrary/index.astro", "padding: 80px var(--pad-x) var(--gooey-space-6)", HERO_TOP),
    ("pages/research/index.astro", "padding: 80px var(--pad-x) var(--gooey-space-6)", HERO_TOP),
    ("pages/language-evaluation/index.astro", "padding: 80px 0 var(--gooey-space-6)", HERO_TOP),
    ("pages/language-evaluation/index.astro", "padding-left: 64px", TIMELINE),
    ("pages/language-evaluation/index.astro", "left: 19px", TIMELINE),
    ("pages/language-evaluation/index.astro", "left: -64px", TIMELINE),
    ("pages/language-evaluation/index.astro", "padding-left: 48px", TIMELINE),
    ("pages/language-evaluation/index.astro", "left: 15px", TIMELINE),
    ("pages/language-evaluation/index.astro", "left: -48px", TIMELINE),
    ("pages/language-evaluation/index.astro", "top: -18px", "the lightbox close button straddles the image's corner (kept exact, decided 2026-12-16)"),
    ("pages/language-evaluation/index.astro", "right: -18px", "the lightbox close button straddles the image's corner (kept exact, decided 2026-12-16)"),
    ("pages/language-evaluation/index.astro", "top: -14px", "the lightbox close button straddles the image's corner (kept exact, decided 2026-12-16)"),
]

COLOUR_LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(")
COLOUR_NAMES = re.compile(
    r"\b(?:white|black|red|green|blue|gray|grey|silver|orange|yellow|purple|pink|brown|navy|teal|maroon|olive|"
    r"aqua|cyan|magenta|lime|fuchsia|gold|indigo|violet|beige|ivory|tan|khaki|coral|salmon|crimson)\b"
)
LENGTH = re.compile(r"(?<![\w-])-?\d*\.?\d+(?:px|rem|em|vw|vh|vmin|vmax|ch|ex|pt|cm|mm|in|svh|dvh|lvh)\b")
NUMBER = re.compile(r"(?<![\w-])-?\d*\.?\d+(?![\w%])")
KEYWORDS = {"inherit", "initial", "unset", "revert"}

SPACING = re.compile(r"(?:margin|padding|scroll-margin|scroll-padding|inset)(?:-[a-z-]+)?|(?:row-|column-)?gap|top|right|bottom|left")
TOKEN_ONLY = {  # property -> token family its value must come from
    "font-family": "--gooey-font-",
    "font-size": "--gooey-text-",
    "font-weight": "--gooey-weight-",
    "line-height": "--gooey-leading-",
    "letter-spacing": "--gooey-tracking-",
}
COLOURED = re.compile(r"color|background|border|outline|fill|stroke|shadow|text-decoration|column-rule|caret|accent")


def without_vars(value: str) -> str:
    """The value with every var(...) (fallbacks and nesting included) removed."""
    out, depth, i = [], 0, 0
    while i < len(value):
        if depth == 0 and value.startswith("var(", i):
            depth, i = 1, i + 4
            continue
        if depth:
            depth += {"(": 1, ")": -1}.get(value[i], 0)
        else:
            out.append(value[i])
        i += 1
    return "".join(out)


def problems(prop: str, value: str) -> list[str]:
    prop, value = prop.strip().lower(), " ".join(value.split())
    bare = without_vars(value)
    found = []
    # A file name or string can hold "white" or "#a": only the rest of the value can be a colour.
    paint = re.sub(r"url\([^)]*\)|\"[^\"]*\"|'[^']*'", "", bare)
    if COLOUR_LITERAL.search(paint) or (COLOURED.search(prop) and COLOUR_NAMES.search(paint.lower())):
        found.append("raw colour")
    if prop.startswith("--"):
        if prop not in LAYOUT and (LENGTH.search(bare) or NUMBER.search(bare)):
            found.append("raw value in a custom property (alias a token, or add it to LAYOUT if it is page layout)")
        return found
    if value.lower() in KEYWORDS or (prop == "letter-spacing" and value in {"0", "normal"}):
        return found
    family = TOKEN_ONLY.get(prop)
    if family:
        if bare.strip() or f"var({family}" not in value:
            found.append(f"not a {family}* token")
    elif prop == "font":
        if LENGTH.search(bare) or NUMBER.search(bare) or re.search(r"[\"']|\bserif\b|\bsans-serif\b", bare):
            found.append("raw size, weight, line height or family in the font shorthand")
    elif prop.startswith("border") and "radius" in prop:
        if LENGTH.search(bare) or re.search(r"\d+%", bare):
            found.append("not a --gooey-radius-* token")
    elif SPACING.fullmatch(prop):
        if LENGTH.search(bare):
            found.append("raw length (use --gooey-space-*, or a LAYOUT value)")
    return found


def blank_comments(css: str) -> str:
    """Comments replaced by spaces, keeping every offset (and so every line number)."""
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()), css, flags=re.S)


def css_regions(path: pathlib.Path, text: str):
    """(offset, css) for each piece of CSS in the file: the whole of a .css file, or each <style> and style=""."""
    if path.suffix == ".css":
        yield 0, text
        return
    for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, flags=re.S):
        yield m.start(1), m.group(1)
    for m in re.finditer(r"\sstyle=\"([^\"]*)\"", text):
        yield m.start(1), "{" + m.group(1) + "}"


def declarations(css: str):
    """(offset, property, value) for each declaration in each innermost {...} block, @font-face left out."""
    css = blank_comments(css)
    css = re.sub(r"@font-face\s*\{[^{}]*\}", lambda m: " " * len(m.group()), css)
    for block in re.finditer(r"\{([^{}]*)\}", css):
        start = block.start(1)
        for decl in re.finditer(r"\s*([^;:\s][^;:]*):([^;]+)", block.group(1)):
            yield start + decl.start(1), decl.group(1).strip(), decl.group(2).strip()


def defined_tokens() -> set[str]:
    return set(re.findall(r"(--gooey-[\w-]+)\s*:", blank_comments(TOKENS.read_text(encoding="utf-8"))))


def main() -> int:
    tokens = defined_tokens()
    errors, matched = [], set()
    files = sorted(p for p in site_paths.SRC.rglob("*") if p.suffix in {".astro", ".css"})
    for path in files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(site_paths.SRC).as_posix()
        for unknown in sorted(set(re.findall(r"var\((--gooey-[\w-]+)", text)) - tokens):
            errors.append(f"src/{rel}: var({unknown}) is not defined in src/styles/tokens.css")
        if path in SKIP:
            continue
        for offset, css in css_regions(path, text):
            for at, prop, value in declarations(css):
                line = text.count("\n", 0, offset + at) + 1
                written = f"{prop}: {' '.join(value.split())}"
                for problem in problems(prop, value):
                    key = next((e for e in EXCEPTIONS if e[0] == rel and e[1] == written), None)
                    if key:
                        matched.add(key)
                    else:
                        errors.append(f"src/{rel}:{line}: `{written}`: {problem}")
    for exc in EXCEPTIONS:
        if exc not in matched:
            errors.append(f"EXCEPTIONS lists `{exc[1]}` in src/{exc[0]}, which no longer occurs; remove it")
    if errors:
        print("\n".join(errors))
        print(
            f"\n{len(errors)} problem(s). Use a --gooey-* token from src/styles/tokens.css (AGENTS.md section 7). "
            "If none fits, ask before adding one; don't write the raw value."
        )
        return 1
    print(f"ok: CSS in {len(files) - len(SKIP)} file(s) under src/ uses --gooey-* tokens ({len(EXCEPTIONS)} listed exception(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
