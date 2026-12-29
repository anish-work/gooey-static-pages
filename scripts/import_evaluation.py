#!/usr/bin/env python3
"""Turn a raw evaluation CSV into the JSON the language and model pages are built from.

    python3 scripts/import_evaluation.py ../language-eval/swahili/2026-12-21.csv

Run this locally. The CSVs are private and live in their own repo, one <language>/<YYYY-MM-DD>.csv per evaluation; never
commit one here, where language/ is served. Reads the language's content file (language/_src/languages/<language>.json)
and samples.json, and writes language/data/<code>/evaluation-<date>.json:

    source             the CSV's name and SHA-256, so a number can be traced to the file it came from
    questions          how many were asked; questions_sha256 tells whether two evaluations asked the same ones
    chains             per chain, in run order: accuracy (mean score), latency (median seconds), title and first run
    rows               only the questions the pages show (the sample cards and the hero voice note), with each chain's
                       answer, score, seconds and run, in the order of `chains`

Run it again after changing the sample questions or hero.voice.question. Scores already published for that date are kept
(some were rounded by hand before this script existed); --rescore recomputes them from the CSV.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib
import re
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "language" / "data"
csv.field_size_limit(10**8)
# A recording the hero voice note can play. Other links (Google Drive) are left out of the JSON.
AUDIO_RE = re.compile(r"\.(wav|mp3|m4a|opus|ogg)(\?|$)", re.I)


def read_csv(path: pathlib.Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def pretty(name: str) -> str:
    """CSV workflow name -> the name the pages and the JSON files use."""
    name = re.sub(r"\s+", " ", name).replace("GPT 5.6 Sol", "GPT-5.6 Sol")
    return re.sub(r"\+ Omni$", "+ Omnilingual", name)


def workflows(rows: list[dict], lang: str) -> dict[int, str]:
    """Chain number -> its name, from the "(N name - Language) Run URL" columns."""
    found = {}
    for col in rows[0]:
        m = re.fullmatch(r"\((\d+) (.+?) - %s\) Run URL" % re.escape(lang), col)
        if m:
            found[int(m.group(1))] = m.group(2)
    if not found:
        raise SystemExit(f"no '(N chain - {lang}) Run URL' columns found; is the language right?")
    return found


def column(idx: int, name: str, suffix: str, lang: str) -> str:
    return f"({idx} {name} - {lang}) {suffix}"


def score_column(rows: list[dict], idx: int) -> str:
    """The column a chain is ranked by: its overall score when the evaluation has one, else semantic similarity."""
    for kind in ("Overall Score", "Compare Semantics Similarity"):
        for col in rows[0]:
            if col.startswith(f"{kind} - Output Text - {idx} "):
                return col
    raise SystemExit(f"chain {idx} has no score column")


def first_filled(row: dict, *cols: str) -> str:
    return next((row[c].strip() for c in cols if row.get(c)), "")


def clean_answer(text: str) -> str:
    text = text.strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip() or text   # some models return their reasoning
    return re.sub(r'^🎧:\s*"[^"]*"\s*', "", text).strip() or text  # drop the transcript line some chains prepend


def questions_sha256(rows: list[dict]) -> str:
    col = next((c for c in ("Prompt_Target", "Question_Target", "Prompt_Source", "Prompt") if c in rows[0]), None)
    if not col:
        raise SystemExit("the CSV has no question column")
    return hashlib.sha256("\n".join(sorted({r[col].strip() for r in rows})).encode()).hexdigest()


def import_csv(path: pathlib.Path, code: str, lang: str, date: str, shown: set[int], rescore: bool = False) -> pathlib.Path:
    rows = read_csv(path)
    wf = workflows(rows, lang)
    out = DATA / code / f"evaluation-{date}.json"
    if bad := [q for q in shown if not 1 <= q <= len(rows)]:
        raise SystemExit(f"questions {bad} are not in {path.name} (1-{len(rows)})")

    chains = [{
        "name": pretty(name), "title": f"{i} {name} - {lang}", "first_run": rows[0][column(i, name, "Run URL", lang)].strip(),
        "accuracy": round(statistics.mean(float(r[score_column(rows, i)]) for r in rows if r[score_column(rows, i)].strip()), 8),
        "latency": round(statistics.median(float(r[column(i, name, "Run Time", lang)]) for r in rows), 3),
    } for i, name in wf.items()]
    if out.exists() and not rescore:
        published = json.loads(out.read_text(encoding="utf-8"))["chains"]
        if [c["title"] for c in published] != [c["title"] for c in chains]:
            raise SystemExit(f"{out.name} was made from other chains than {path.name}; pass --rescore to replace its scores")
        chains = published

    doc = {
        "language": lang, "date": date,
        "source": {"file": f"{path.resolve().parent.name}/{path.name}", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()},
        "questions": len(rows), "questions_sha256": questions_sha256(rows), "chains": chains,
        "rows": [{
            "question": q, "audio": url if AUDIO_RE.search(url := rows[q - 1].get("input_audio", "")) else "",
            "target": first_filled(rows[q - 1], "Prompt_Target", "Question_Target"),
            "source": first_filled(rows[q - 1], "question", "Prompt_Source", "Question_Source"),
            "answers": [{
                "text": clean_answer(rows[q - 1][column(i, name, "Output Text", lang)]),
                "score": float(rows[q - 1][score_column(rows, i)]),
                "seconds": float(rows[q - 1][column(i, name, "Run Time", lang)]),
                "run": rows[q - 1][column(i, name, "Run URL", lang)].strip(),
            } for i, name in wf.items()],
        } for q in sorted(shown)],
    }
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=pathlib.Path, help="<language>/<YYYY-MM-DD>.csv in the language-eval repo")
    ap.add_argument("--rescore", action="store_true", help="recompute scores already published for this date")
    args = ap.parse_args()
    slug, date = args.csv.resolve().parent.name, args.csv.stem
    content = ROOT / "language" / "_src" / "languages" / f"{slug}.json"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date) or not content.exists():
        raise SystemExit("expected <language>/<YYYY-MM-DD>.csv, with <language> a file in language/_src/languages/")
    page = json.loads(content.read_text(encoding="utf-8"))
    shown = set()   # an archived evaluation shows no questions
    if date == page["snapshot"]:
        samples = json.loads((DATA / page["code"] / "samples.json").read_text(encoding="utf-8"))["samples"]
        shown = {page["hero"].get("voice", {}).get("question", 1), *(s["questionNumber"] for s in samples)}
    out = import_csv(args.csv, page["code"], page["lang"], date, shown, args.rescore)
    print(f"wrote {out.relative_to(ROOT)}; now run python3 scripts/prepare_pages.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
