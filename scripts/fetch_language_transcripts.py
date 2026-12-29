#!/usr/bin/env python3
"""Save what each speech recognizer heard for the questions a speech-to-text page shows.

    python3 scripts/fetch_language_transcripts.py              # every language with a speech-to-text page
    python3 scripts/fetch_language_transcripts.py kinyarwanda  # one language

For each recognizer in the "stt" block of language/_src/languages/<slug>.json (except direct audio), it opens the public Gooey.AI run of
that recognizer's chain ("chain" in that block) for the hero question and for every sample question in
language/data/<code>/samples.json, and stores the run's `raw_input_text`: the recognizer's transcript of the
question audio, before the language model sees it. Output: language/data/<code>/transcripts-<snapshot>.json.

The expert transcript is not copied here: the build reads it from evaluation-<snapshot>.json (each row's `target`).
"""
from __future__ import annotations

import datetime
import json
import sys
import urllib.request

import build_language_pages as build


def heard(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "gooey-static-pages/fetch_language_transcripts"})
    body = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    i = body.find('"raw_input_text":')
    if i < 0:
        raise SystemExit(f"{url}: no raw_input_text on the run page")
    text, _ = json.JSONDecoder().raw_decode(body[i + len('"raw_input_text":'):].lstrip())
    return text.strip()


def fetch(slug: str) -> int:
    page = build.content(slug)
    st = page["stt"]
    d = build.DATA / page["code"]
    names = [build.norm(build.full_name(c["name"])) for c in build.evaluation(page["code"], page["snapshot"])["chains"]]
    questions = [build.hero_question(page)] + [s["questionNumber"] for s in json.loads((d / "samples.json").read_text())["samples"]]
    out = []
    for r in st["recognizers"]:
        if r["speech"] == build.DIRECT_AUDIO:
            continue
        if build.norm(r["chain"]) not in names:
            print(f"{slug}: chain {r['chain']!r} is not in evaluation-{page['snapshot']}.json", file=sys.stderr)
            return 1
        for q in dict.fromkeys(questions):
            url = build.evaluation_row(page, q)["answers"][names.index(build.norm(r["chain"]))]["run"]
            out.append({"question": q, "recognizer": r["speech"], "chain": r["chain"], "run": url, "text": heard(url)})
    path = d / f"transcripts-{page['snapshot']}.json"
    path.write_text(json.dumps({
        "source": "Public Gooey.AI runs of the evaluation",
        "fetched": datetime.date.today().isoformat(),
        "note": "text is the run's raw_input_text: the speech recognizer's transcript of the question audio, "
                "before the language model. The expert transcript is `target` in the evaluation JSON.",
        "transcripts": out,
    }, indent=2, ensure_ascii=False) + "\n")
    print(f"{slug}: wrote {path.relative_to(build.ROOT)} ({len(out)} transcripts)")
    return 0


def main(argv: list[str]) -> int:
    return max(fetch(s) for s in (argv or build.stt_slugs()))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
