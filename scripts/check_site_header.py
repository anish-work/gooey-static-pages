#!/usr/bin/env python3
"""Verify every page carries its header: the MegaMenu on pages built with Astro, site_header.py's on the rest.

    npm run build
    python3 scripts/check_site_header.py

Run this before opening a PR that touches a page's header, or that adds a new page. It reads every page in dist/:

  * a page built with Astro (its source is src/pages/<name>/index.astro) must carry the MegaMenu from
    src/components/Header.astro and not the old header. Its Login button must hold the first ">Login<" in the page:
    the gooey.ai proxy turns the first one into "Hi, <name>". (Prettier can split that text over lines; Header.astro
    keeps the button on one line with <!-- prettier-ignore -->.)
  * every other page must be in PAGES and contain site_header.py's HEADER_HTML with its title (compared with
    whitespace normalised) and HEADER_CSS verbatim;
  * a page that is neither built with Astro nor in PAGES nor in NO_HEADER fails, so a page that loses its header by
    accident is caught.

If you're intentionally changing the old header's design: edit site_header.py, copy the new HEADER_CSS/HEADER_HTML
into the hand-written pages and the generated pages' template, then re-run this script. The MegaMenu has one copy,
Header.astro, so there is nothing to keep in step for it.
"""

from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_paths  # noqa: E402
from site_header import HEADER_CSS, HEADER_HTML, PAGES  # noqa: E402

ROOT = site_paths.built()
# The research paper pages have no header (or Login link) until Phase 4 of docs/astro-migration.md decides otherwise.
NO_HEADER = ("research/papers/",)
OLD_HEADER = 'id="siteHeader"'
MEGA_HEADER = 'id="megaHeader"'
LOGIN_BUTTON = '<span class="mega-login-text">Login</span>'


def normalise(html: str) -> str:
    html = re.sub(r"\s*/>", ">", html)
    html = re.sub(r">\s+<", "><", html)
    return " ".join(html.split())


def check_astro_page(rel: str, text: str) -> list[str]:
    problems = []
    if MEGA_HEADER not in text:
        problems.append(f"{rel}: built with Astro but has no MegaMenu ({MEGA_HEADER} from src/components/Header.astro)")
    if OLD_HEADER in text:
        problems.append(f"{rel}: built with Astro but still carries scripts/site_header.py's header")
    if rel in PAGES:
        problems.append(f"{rel}: built with Astro, so it carries the MegaMenu; remove it from PAGES in site_header.py")
    button_at = text.find(LOGIN_BUTTON)
    if button_at == -1 or text.find(">Login<") != button_at + LOGIN_BUTTON.index(">Login<"):
        problems.append(f"{rel}: the first \">Login<\" must be the MegaMenu's Login button ({LOGIN_BUTTON}): the "
                        "gooey.ai proxy swaps the first one for the user's name")
    return problems


# Astro routes with a [param] folder (src/pages/language/[slug]/index.astro) as patterns over served paths.
DYNAMIC = [re.compile(re.sub(r"\\\[[^/]+?\\\]", "[^/]+", re.escape(p.relative_to(site_paths.ASTRO_PAGES).with_suffix(".html").as_posix())) + "$")
           for p in site_paths.ASTRO_PAGES.rglob("*.astro") if "[" in p.as_posix()]


def built_with_astro(rel: str) -> bool:
    if rel.startswith(NO_HEADER):
        return False
    return site_paths.source(rel).suffix == ".astro" or any(d.match(rel) for d in DYNAMIC)


def check_page(rel: str, text: str) -> list[str]:
    if rel.startswith(NO_HEADER):
        has_one = OLD_HEADER in text or MEGA_HEADER in text
        return [f"{rel}: has a header, but NO_HEADER says it has none"] if has_one else []
    if built_with_astro(rel):
        return check_astro_page(rel, text)
    if rel not in PAGES:
        return [f"{rel}: isn't in PAGES in scripts/site_header.py; add it with its title so this check covers it"]
    problems = []
    if normalise(HEADER_HTML.format(title=PAGES[rel])) not in normalise(text):
        problems.append(f"{rel}: header markup doesn't match scripts/site_header.py's HEADER_HTML for title "
                        f"{PAGES[rel]!r} (check the <header id=\"siteHeader\"> block)")
    if HEADER_CSS not in text:
        problems.append(f"{rel}: .site-header CSS doesn't match scripts/site_header.py's HEADER_CSS "
                        "(a rule was added, removed, or edited)")
    return problems


def main() -> int:
    problems = []
    seen = set()
    for page in sorted(ROOT.rglob("index.html")):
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
    astro = sum(1 for rel in seen if built_with_astro(rel))
    print(f"ok: {astro} Astro page(s) carry the MegaMenu, {len(seen) - exempt - astro} page header(s) match "
          f"scripts/site_header.py; {exempt} page(s) have none by design")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
