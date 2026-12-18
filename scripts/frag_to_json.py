#!/usr/bin/env python3
"""Convert a language's picks.frag and featured.frag (the old HTML fragments) into page.json fields.

    python3 scripts/frag_to_json.py <slug>

Until cutover, languages added on master still arrive with .frag files; run this once on each after merging master,
then delete the .frag files. It adds "picks" and "labs" to language/_src/<slug>/page.json; a lab it doesn't know yet
must be added to language/_src/labs.json by hand.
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


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        raise SystemExit(__doc__)
    folder = SRC / argv[0]
    page_file = folder / "page.json"
    text = page_file.read_text(encoding="utf-8")
    fields = {"picks": picks((folder / "picks.frag").read_text(encoding="utf-8")),
              "labs": labs((folder / "featured.frag").read_text(encoding="utf-8"))}
    if any(f'"{k}"' in text for k in fields):
        raise SystemExit(f"{page_file} already has picks or labs")
    # Insert before the closing brace, so the rest of the file keeps its formatting.
    added = ",\n".join(f'  "{k}": ' + json.dumps(v, ensure_ascii=False, indent=2).replace("\n", "\n  ") for k, v in fields.items())
    body = text.rstrip().removesuffix("}").rstrip()
    page_file.write_text(f"{body},\n{added}\n}}\n", encoding="utf-8")
    json.loads(page_file.read_text(encoding="utf-8"))
    print(f"added picks and labs to {page_file.relative_to(SRC.parent.parent)}; delete picks.frag and featured.frag")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
