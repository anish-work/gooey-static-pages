#!/usr/bin/env python3
"""Convert a language from the old layout to its one content file.

    python3 scripts/convert_language.py <slug>

The old layout is a folder, language/_src/<slug>/, with page.json, agent.json, faq.json, stt.json and the HTML
fragments picks.frag and featured.frag. The new one is language/_src/languages/<slug>.json: page.json's fields, the
fragments as "picks" and "labs", and agent.json, faq.json and stt.json as "agent", "faq" and "stt" blocks. Until
cutover, languages added on master still arrive in the old layout: run this on each after merging master. A lab it
doesn't know yet must be added to language/_src/labs.json by hand first.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

SRC = pathlib.Path(__file__).resolve().parent.parent / "language" / "_src"


def picks(frag: str) -> list[dict]:
    """One entry per matrix column: its icon, title, small text, extra class, and the chains of its Voice calls and
    WhatsApp cards ("<model> + <speech>", or "<model>" for direct audio)."""
    out = []
    for col in re.split(r'(?=<div class="matrix-col)', frag)[1:]:
        cls = re.match(r'<div class="matrix-col ?([^"]*)"', col).group(1)
        icon, title, sub = re.search(
            r'class="col-title"><img src="assets/kinyarwanda/([\w-]+)\.svg"[^>]*/><strong>([^<]+)</strong><small>([^<]*)</small>', col).groups()
        chains = []
        for chain in re.findall(r'<div class="chain">(.*?)</div>', col, re.S):
            names = re.findall(r"<span>([^<]+)</span>", chain)
            chains.append(names[0] if 'class="dir"' in chain else f"{names[0]} + {names[1]}")
        if len(chains) != 2:
            raise SystemExit(f"a pick column has {len(chains)} cards; expected a Voice calls and a WhatsApp card")
        entry = {"icon": icon, "title": title, "sub": sub, "voice": chains[0], "whatsapp": chains[1]}
        if cls:
            entry["class"] = cls
        out.append(entry)
    return out


def labs(frag: str) -> list[str]:
    known = json.loads((SRC / "labs.json").read_text(encoding="utf-8"))["labs"]
    names = re.findall(r'<div class="lab-id">\s*<h3>([^<]+)</h3>', frag)
    ids = [next((k for k, v in known.items() if v["name"] == n), None) for n in names]
    if None in ids:
        raise SystemExit(f"labs {[n for n, i in zip(names, ids) if i is None]} are not in language/_src/labs.json")
    return ids


# Fields the old agent.json and stt.json repeated from page.json; the content file has them once.
SHARED = ("slug", "lang", "country", "code", "snapshot")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        raise SystemExit(__doc__)
    slug = argv[0]
    folder, out = SRC / slug, SRC / "languages" / f"{slug}.json"
    if out.exists():
        raise SystemExit(f"{out.relative_to(SRC.parent.parent)} already exists")
    content = json.loads((folder / "page.json").read_text(encoding="utf-8"))
    if (folder / "picks.frag").exists():
        content["picks"] = picks((folder / "picks.frag").read_text(encoding="utf-8"))
        content["labs"] = labs((folder / "featured.frag").read_text(encoding="utf-8"))
    for block in ("agent", "faq", "stt"):
        f = folder / f"{block}.json"
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        for key in SHARED:
            if key in data and data.pop(key) != content.get(key):
                raise SystemExit(f"{f.name} and page.json disagree on {key!r}; fix one before converting")
        data.pop("_note", None)
        content[block] = data
    content.pop("slug", None)  # the file's name
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in folder.iterdir():
        f.unlink()
    folder.rmdir()
    print(f"wrote {out.relative_to(SRC.parent.parent)} and removed language/_src/{slug}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
