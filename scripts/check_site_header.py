#!/usr/bin/env python3
"""Verify every page still carries the canonical header from site_header.py.

    npm run build
    python3 scripts/check_site_header.py

Run this before opening a PR that touches a page's header, or that adds a new page. It reads every page in dist/:

  * each page in PAGES must contain HEADER_HTML with its title, compared with whitespace and the `<img />` / `<img>`
    spelling normalised (Astro writes void tags without the slash);
  * a page copied from site_header.py (the generated pages) must also contain HEADER_CSS verbatim;
  * a page built with Astro gets its header from src/components/Header.astro, whose markup and CSS must match
    HEADER_HTML and HEADER_CSS (checked on the source: the build minifies the CSS);
  * a page that is neither in PAGES nor in NO_HEADER fails, so a page that loses its header by accident is caught.

If you're intentionally changing the header design: edit site_header.py and src/components/Header.astro, copy the
new HEADER_CSS/HEADER_HTML into the generated pages' template, then re-run this script.
"""

from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_paths  # noqa: E402
from site_header import HEADER_CSS, HEADER_HTML, PAGES  # noqa: E402

ROOT = site_paths.built()
HEADER_ASTRO = site_paths.SRC / "components" / "Header.astro"
# The research paper pages have no header (or Login link) until Phase 7 of docs/astro-migration.md decides otherwise.
NO_HEADER = ("research/papers/",)


def normalise(html: str) -> str:
    html = re.sub(r"\s*/>", ">", html)
    html = re.sub(r">\s+<", "><", html)
    return " ".join(html.split())


def check_astro_header() -> list[str]:
    source = HEADER_ASTRO.read_text(encoding="utf-8")
    rel = HEADER_ASTRO.relative_to(site_paths.REPO)
    css = re.search(r"<style is:global>\n(.*?)\n</style>", source, re.S)
    markup = re.search(r"<header .*?</header>", source, re.S)
    problems = []
    if not css or css.group(1) != HEADER_CSS:
        problems.append(f"{rel}: its <style is:global> doesn't match scripts/site_header.py's HEADER_CSS")
    if not markup or normalise(markup.group(0)) != normalise(HEADER_HTML.format(title="{title}")):
        problems.append(f"{rel}: its <header> markup doesn't match scripts/site_header.py's HEADER_HTML")
    return problems


def check_page(rel: str, text: str) -> list[str]:
    if rel.startswith(NO_HEADER):
        return [f"{rel}: has a #siteHeader, but NO_HEADER says it has none"] if 'id="siteHeader"' in text else []
    if rel not in PAGES:
        return [f"{rel}: isn't in PAGES in scripts/site_header.py; add it with its title so this check covers it"]
    problems = []
    if normalise(HEADER_HTML.format(title=PAGES[rel])) not in normalise(text):
        problems.append(f"{rel}: header markup doesn't match scripts/site_header.py's HEADER_HTML for title "
                        f"{PAGES[rel]!r} (check the <header id=\"siteHeader\"> block)")
    built_with_astro = site_paths.source(rel).suffix == ".astro"
    if not built_with_astro and HEADER_CSS not in text:
        problems.append(f"{rel}: .site-header CSS doesn't match scripts/site_header.py's HEADER_CSS "
                        "(a rule was added, removed, or edited)")
    return problems


def main() -> int:
    problems = check_astro_header()
    pages = sorted(ROOT.rglob("index.html"))
    seen = set()
    for page in pages:
        rel = page.relative_to(ROOT).as_posix()
        seen.add(rel)
        problems.extend(check_page(rel, page.read_text(encoding="utf-8")))
    problems.extend(f"{rel}: listed in PAGES but missing from dist/ (remove it from PAGES?)"
                    for rel in PAGES if rel not in seen)

    if problems:
        for p in problems:
            print(p)
        return 1
    exempt = sum(1 for rel in seen if rel.startswith(NO_HEADER))
    print(f"ok: {len(seen) - exempt} page header(s) match scripts/site_header.py; {exempt} page(s) have none by design")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
