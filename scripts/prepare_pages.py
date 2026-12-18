#!/usr/bin/env python3
"""Write what the Astro language pages render: src/data/prepared/<kind>/<slug>.json, for the language page
(language/), its ai-agent page (ai-agent/) and its speech-to-text page (speech-to-text/).

    python3 scripts/prepare_pages.py            # rewrite every file
    python3 scripts/prepare_pages.py --check    # fail if a file doesn't match its inputs (CI)

Every number, unit, chart position, FAQ answer and SEO tag comes from the same Python as the generated pages
(scripts/build_language_pages.py: hub_parts, agent_parts, stt_parts), so the Astro page can't disagree with them. Run it after the data in
language/data/<code>/ or a language's content file (language/_src/languages/<slug>.json) changes, and commit the result.
"""

from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as build  # noqa: E402

OUT = build.ROOT / "src" / "data" / "prepared"


def hub(slug: str) -> dict:
    p = build.hub_parts(slug)
    slots = dict(p["slots"])
    picks, labs = slots.pop("picks"), slots.pop("labs")  # structured; every other slot is a string
    return {"slug": slug, "layout": p["layout"], "seo": p["seo"], "config": p["config"], "picks": picks, "labs": labs,
            "slots": slots, **{k: p[k] for k in ("hero", "charts", "speechKey", "models", "more", "faq", "footer")}}


def sub(parts):
    return lambda slug: {"slug": slug, **parts(slug)}


# folder under OUT -> (the slugs that have this page, what it renders)
KINDS = {"language": (build.slugs, hub), "ai-agent": (build.agent_slugs, sub(build.agent_parts)),
         "speech-to-text": (build.stt_slugs, sub(build.stt_parts))}


def files() -> dict[pathlib.Path, str]:
    return {OUT / kind / f"{slug}.json": json.dumps(make(slug), ensure_ascii=False, indent=2) + "\n"
            for kind, (slugs, make) in KINDS.items() for slug in slugs()}


def main(argv: list[str]) -> int:
    want = files()
    if "--check" in argv:
        stale = [p for p, text in want.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        stale += [p for p in OUT.glob("*/*.json") if p not in want]
        if stale:
            print("stale (run: python3 scripts/prepare_pages.py):")
            for p in stale:
                print("  " + str(p.relative_to(build.ROOT)))
            return 1
        print(f"ok: {len(want)} prepared page file(s) match their inputs")
        return 0
    for p in OUT.glob("*/*.json"):
        if p not in want:
            p.unlink()
    for p, text in want.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p.relative_to(build.ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
