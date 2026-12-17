#!/usr/bin/env python3
"""Write what the Astro language pages render: src/data/prepared/language/<slug>.json.

    python3 scripts/prepare_pages.py            # rewrite every file
    python3 scripts/prepare_pages.py --check    # fail if a file doesn't match its inputs (CI)

Every number, unit, chart position, FAQ answer and SEO tag comes from the same Python as the generated pages
(scripts/build_language_pages.py hub_parts), so the Astro page can't disagree with them. Run it after the data in
language/data/<code>/ or a language's language/_src/<slug>/ files change, and commit the result.
"""

from __future__ import annotations

import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as build  # noqa: E402

OUT = build.ROOT / "src" / "data" / "prepared" / "language"
# Slots the Python template puts in attributes already escaped; the Astro page escapes attributes itself.
ATTRIBUTES = ("partner_url", "new_language_url")


def prepared(slug: str) -> dict:
    p = build.hub_parts(slug)
    slots = {k: v for k, v in p["slots"].items() if k != "header"}
    for key in ATTRIBUTES:
        slots[key] = html.unescape(slots[key])
    return {"slug": slug, "layout": p["layout"], "seo": p["seo"], "config": p["config"], "slots": slots}


def files() -> dict[pathlib.Path, str]:
    return {OUT / f"{slug}.json": json.dumps(prepared(slug), ensure_ascii=False, indent=2) + "\n"
            for slug in build.slugs()}


def main(argv: list[str]) -> int:
    want = files()
    if "--check" in argv:
        stale = [p for p, text in want.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        stale += [p for p in OUT.glob("*.json") if p not in want]
        if stale:
            print("stale (run: python3 scripts/prepare_pages.py):")
            for p in stale:
                print("  " + str(p.relative_to(build.ROOT)))
            return 1
        print(f"ok: {len(want)} prepared language file(s) match their inputs")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*.json"):
        if p not in want:
            p.unlink()
    for p, text in want.items():
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p.relative_to(build.ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
