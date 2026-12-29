#!/usr/bin/env python3
"""Keep every /language/<name> page identical in layout.

    python3 scripts/check_language_pages.py

The language, ai-agent, speech-to-text, model and model EcoCost pages are Astro pages built from prepared data
(scripts/prepare_pages.py). This fails when:

  * a chain uses a model or speech engine language/_src/registry.json has no logo / name for;
  * a built page (dist/) or the shared script points at an image or data file that doesn't exist;
  * an old Python-built copy of one of these pages is still in the repo;
  * a raw evaluation CSV is under language/, which is served: they are private (scripts/import_evaluation.py).

All of them are covered: /language/<name>, /language/<name>/ai-agent, /language/<name>/speech-to-text,
/models/<model>/<language> and /models/<model>/ecocost, and the links between them (every internal link resolves, no
page is an orphan, and each page links to the ones it should).
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as build  # noqa: E402
import build_model_ecocost  # noqa: E402
import build_model_pages  # noqa: E402
import site_paths  # noqa: E402

LANG = build.LANG
DIST = site_paths.built()
JS = (LANG / "assets" / "language-page.js").read_text(encoding="utf-8")
REGISTRY = "language/_src/registry.json"


def check_hub(slug: str) -> list[str]:
    """/language/<slug>/ is built by Astro from prepared data (scripts/prepare_pages.py); check the built page in dist/."""
    problems, rel = [], f"language/{slug}/index.html"
    page = build.content(slug)
    rows = build.chains_for(page)[0]
    models = {r[0].replace("GPT 5.6 Sol", "GPT-5.6 Sol") for r in rows}
    speech = {r[1] for r in rows}
    for missing in sorted(models - set(build.REGISTRY["models"])):
        problems.append(f"{rel}: model {missing!r} is missing from {REGISTRY}")
    for missing in sorted(models - set(build.LABEL_BOX)):
        problems.append(f"{rel}: model {missing!r} has no label_box in {REGISTRY}")
    for missing in sorted(speech - set(build.REGISTRY["speech"])):
        problems.append(f"{rel}: speech engine {missing!r} is missing from {REGISTRY}")
    return problems + built_assets(rel)


def built_assets(rel: str) -> list[str]:
    """An Astro-built language or model page in dist/: it exists, and the assets and data it references exist (its
    <base href="/language/"> or "/models/" makes their paths relative to that folder)."""
    built = DIST / rel
    if not built.exists():
        return [f"dist/{rel} is missing: run `python3 scripts/prepare_pages.py` and `npm run build`"]
    text = built.read_text(encoding="utf-8")
    base = build.ROOT / re.search(r'<base href="/([^"]*)"', text).group(1)
    return [f"{rel}: {ref} does not exist"
            for ref in sorted(set(re.findall(r'(?:src|href)="((?:assets/|data/|\.\./language/)[^"?#]+)"', text)))
            if not (base / ref).resolve().exists()]


def check_agent(slug: str) -> list[str]:
    rel = f"language/{slug}/ai-agent/index.html"
    problems = [f"{rel}: model {m!r} is missing from {REGISTRY}"
                for m in build.agent_content(slug)["models"] if m not in build.LOGO_FILES]
    return problems + built_assets(rel)


def check_stt(slug: str) -> list[str]:
    return built_assets(f"language/{slug}/speech-to-text/index.html")


def resolve(page: pathlib.Path, text: str, href: str) -> pathlib.Path:
    """Where an internal href goes, honouring the page's own <base href> (as the proxy and check_links.py do)."""
    m = re.search(r'<base href="([^"]*)"', text)
    if m and m.group(1).startswith("/"):
        base = (build.ROOT / m.group(1).lstrip("/")).resolve()  # root-absolute: the repo root is the site root
    else:
        base = (page.parent / m.group(1)).resolve() if m else page.parent
    target = (base / href.split("#", 1)[0].split("?", 1)[0]).resolve()
    if build.ROOT in target.parents:  # a page's repo file may be in public/ or src/pages/ (see site_paths.source)
        rel = target.relative_to(build.ROOT).as_posix()
        target = site_paths.source(rel)
        if target.is_dir():
            return site_paths.source(f"{rel}/index.html")
    return target / "index.html" if target.is_dir() else target


def check_links(pages: dict[pathlib.Path, str]) -> list[str]:
    """Links between the generated pages: they resolve, nothing is an orphan, and the pages that should link do."""
    problems, inbound, out = [], {p: set() for p in pages}, {}
    for page, text in pages.items():
        out[page] = set()
        for href in re.findall(r'<a [^>]*href="([^"]+)"', text):
            if re.match(r"([a-z][a-z0-9+.-]*:|//|#)", href, re.I):
                continue
            target = resolve(page, text, href)
            if target not in pages and not target.exists():
                problems.append(f"{page.relative_to(build.ROOT)}: link {href!r} does not resolve ({target.relative_to(build.ROOT) if build.ROOT in target.parents else target})")
            elif target in pages:
                out[page].add(target)
                inbound[target].add(page)
    for page in pages:
        if page not in out[page] and not (inbound[page] - {page}):
            problems.append(f"{page.relative_to(build.ROOT)}: no other generated page links to it")
    for page in pages:
        parts = page.relative_to(build.ROOT).parts
        want = []
        if parts[0] == "models" and parts[2] == "ecocost":   # a model's EcoCost page: every page of that model
            want = [q for q in pages if q.relative_to(build.ROOT).parts[:2] == parts[:2] and q != page]
        elif parts[0] == "models":
            lslug = parts[2]
            want = [build.LANG / lslug / "index.html", build.LANG / lslug / "ai-agent" / "index.html"]
            eco = build.ROOT / "models" / parts[1] / "ecocost" / "index.html"
            if eco in pages:
                want.append(eco)
        elif len(parts) == 4 and parts[1] != "assets" and parts[3] == "index.html" and parts[2] == "ai-agent":
            want = [build.LANG / parts[1] / "index.html"]
        elif len(parts) == 4 and parts[3] == "index.html" and parts[2] == "speech-to-text":
            want = [build.LANG / parts[1] / "index.html", build.LANG / parts[1] / "ai-agent" / "index.html"]
        elif len(parts) == 3:  # language hub
            stt = build.LANG / parts[1] / "speech-to-text" / "index.html"
            want = [build.LANG / parts[1] / "ai-agent" / "index.html"] + ([stt] if stt in pages else []) + [
                q for q in pages if q.relative_to(build.ROOT).parts[0] == "models" and q.relative_to(build.ROOT).parts[2] == parts[1]]
        for w in want:
            if w not in out[page]:
                problems.append(f"{page.relative_to(build.ROOT)}: should link to {w.relative_to(build.ROOT)}")
    return problems


def main() -> int:
    problems = []
    slugs = build.slugs()
    for slug in slugs:
        problems.extend(check_hub(slug))
    for slug in build.agent_slugs():
        problems.extend(check_agent(slug))
    for slug in build.stt_slugs():
        problems.extend(check_stt(slug))
    slug_of = {m: meta["slug"] for m, meta in build_model_pages.MODELS.items()}
    models = [f"models/{slug_of[m]}/{slug}/index.html" for m, slug in build_model_pages.model_slugs()]
    ecocost = [f"models/{slug_of[m]}/ecocost/index.html" for m in build_model_ecocost.models()]
    for rel in models + ecocost:
        problems.extend(built_assets(rel))
    # the link graph, from the built pages in dist/ under their served path
    built = [f"language/{slug}/index.html" for slug in slugs] + [f"language/{slug}/ai-agent/index.html" for slug in build.agent_slugs()] + [
        f"language/{slug}/speech-to-text/index.html" for slug in build.stt_slugs()] + models + ecocost
    pages = {build.ROOT / rel: (DIST / rel).read_text(encoding="utf-8") for rel in built if (DIST / rel).exists()}
    problems.extend(check_links(pages))

    # images the shared script builds at run time
    for name in sorted(set(re.findall(r'"((?:logo|icon|map)-[\w-]+)"', JS)) | set(build.LOGO_FILES.values())
                       | set(build.SPEECH_FILES.values())):
        if not (LANG / "assets" / "kinyarwanda" / f"{name}.svg").exists():
            problems.append(f"language/assets/language-page.js: language/assets/kinyarwanda/{name}.svg does not exist")

    # an old Python-built copy of an Astro page (merged in from master, say) is stale and isn't served
    old = [*LANG.glob("*/index.html"), *LANG.glob("*/ai-agent/index.html"), *LANG.glob("*/speech-to-text/index.html"),
           *(build.ROOT / "models").glob("*/*/index.html")]
    for page in sorted(old):
        problems.append(f"{page.relative_to(build.ROOT)}: this page is built by Astro now; delete this file")

    for path in sorted(LANG.rglob("*.csv")):
        problems.append(f"{path.relative_to(build.ROOT)}: evaluation CSVs are private; move it to the language-eval repo and "
                        "run scripts/import_evaluation.py")

    if problems:
        print("\n".join(problems))
        return 1
    print(f"ok: {len(slugs)} language, {len(build.agent_slugs())} ai-agent, {len(build.stt_slugs())} speech-to-text, "
          f"{len(models)} model and {len(ecocost)} model EcoCost page(s) are built, "
          f"and their links resolve ({', '.join(slugs)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
