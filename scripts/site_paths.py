"""Where the site's files are kept in this repo, and where the built site is.

`npm run build` (Astro, see docs/astro-migration.md) writes the site to dist/:

    public/<route>/      hand-written pages, plus research/papers/ (build_papers.py), copied as they are
    src/pages/<route>/   pages built with Astro (index.astro); their assets stay in public/<route>/
    language/, models/   generated pages (build_language_pages.py), copied by astro.config.mjs, without language/_src/

So a served path such as research/index.html is kept at public/research/index.html (or src/pages/research/index.astro
once it is built with Astro), but language/... and models/... are kept at the repo root. Builders write to
source(path). Checks of what the site serves read built(), so run `npm run build` before them.
"""

from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = REPO / "public"
SRC = REPO / "src"
ASTRO_PAGES = SRC / "pages"
DIST = REPO / "dist"
AT_REPO_ROOT = ("language", "models")  # served folders kept at the repo root, not in public/
NOT_SERVED = REPO / "language" / "_src"


def source(path: str) -> pathlib.Path:
    """The repo file behind a served path: 'research/index.html' -> public/research/index.html, or
    src/pages/research/index.astro if that page is built with Astro."""
    path = path.strip("/")
    astro = (ASTRO_PAGES / path).with_suffix(".astro")
    if path.endswith("index.html") and astro.is_file():
        return astro
    return (REPO if path.split("/", 1)[0] in AT_REPO_ROOT else PUBLIC) / path


def served(file: pathlib.Path) -> list[str]:
    """The served paths a repo file ends up in (the inverse of source()): its own for a page or asset, every Astro
    page's for a file they share (a layout, component, style or src/data/seo.json), none if the site doesn't serve it."""
    file = file.resolve()
    if PUBLIC in file.parents:
        return [file.relative_to(PUBLIC).as_posix()]
    if ASTRO_PAGES in file.parents:
        return [file.relative_to(ASTRO_PAGES).with_suffix(".html").as_posix()]
    if SRC in file.parents:
        return [p.relative_to(ASTRO_PAGES).with_suffix(".html").as_posix() for p in sorted(ASTRO_PAGES.rglob("*.astro"))]
    if REPO in file.parents and NOT_SERVED not in file.parents:
        rel = file.relative_to(REPO)
        if rel.parts[0] in AT_REPO_ROOT:
            return [rel.as_posix()]
    return []


def built() -> pathlib.Path:
    """dist/, or exit if the site hasn't been built."""
    if not DIST.is_dir():
        sys.exit("dist/ does not exist: run `npm run build` first (this check reads the built site)")
    return DIST
