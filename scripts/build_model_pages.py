#!/usr/bin/env python3
"""Compute the /models/<model>/<language> pages ("GPT-5.6 Sol in Kinyarwanda: Accuracy, Speed & Cost").

model_parts() gives what each page shows; scripts/prepare_pages.py writes it to
src/data/prepared/model/<model>/<language>.json, and src/pages/models/[model]/[language]/index.astro renders it, one
component per section (src/components/language/model/). One page exists for every model that has results in a language.

Inputs, all shared with the language and ai-agent pages:

    language/data/<code>/               evaluation, pricing and EcoCost JSON, samples.json
    language/_src/languages/<slug>.json language name, country, data folder, hero voice note, run URL, updated date
    language/_src/models.json           per-model facts: maker, open weights, hosting regions, previous version

Everything on a page is computed from the data: ranks among the models, the comparison table, the three sample
answers (this model's best chain, from the evaluation JSON), cost and CO2e, the FAQ. A section needs data we do not
have yet is simply left out (the Figma frame's translation / transcription scores, for one).

"What changed since <previous model>" (src/components/language/model/Changed.astro) is shown only when both are true:

  1. models.json says which model this one replaced, newest first (older entries add bars to the chart):

        "replaces": [{"name": "GPT-5.1", "on": "Feb 12, 2026",
                      "notes": {"kinyarwanda": [["good", "Stays in Kinyarwanda more often."]]}}]

     "on" (optional) is when it was replaced; "notes" (optional) are the "In the answers" lines, per language,
     each ["good" | "info", text].
  2. An archived snapshot of the language (its content file's "archive", data/<code>/evaluation-<date>.json) has a chain of the
     replaced model, and asked the same questions as the current run. The chain with the
     same speech recognition as this model's best chain is used (like for like), else that model's best chain.

Otherwise the section, its sentence in the comparison paragraph and its FAQ answer are left out.
"""

from __future__ import annotations

import html
import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as b  # noqa: E402
import seo  # noqa: E402

ROOT, LANG, SRC = b.ROOT, b.LANG, b.SRC
MODELS = json.loads((SRC / "models.json").read_text(encoding="utf-8"))
DOCS_EVAL = "https://docs.gooey.ai/speech-and-language/how-to-use-asr/how-to-create-language-evaluation-for-asr"
CONTACT = "https://gooey.ai/contact/"
API = "https://gooey.ai/api/"
esc = html.escape

ASSET = "../language/assets/"  # <base href="/models/"> makes paths relative to models/

# Monetary pricing is not published yet for most languages: cost slots show "Coming soon" (greyed out; the components
# write it) instead of a figure, as on the language pages, unless the language's content file sets "show_pricing"
# (b.pricing_pending). EcoCost figures stay live.


# ---------------------------------------------------------------------------------------------------------
# data

def languages() -> dict[str, dict]:
    """Language slug -> everything the model pages need about it (name, data folder, hero voice, run URL)."""
    out = {}
    for slug in b.agent_slugs():
        a = b.agent_content(slug)
        page = b.content(slug)
        facts = b.agent_facts(a)
        best = {}
        for c in facts["chains"]:
            if c["model"] not in best or (c["acc"], -c["time"]) > (best[c["model"]]["acc"], -best[c["model"]]["time"]):
                best[c["model"]] = c
        ranked = sorted(best.values(), key=lambda c: (-c["acc"], c["time"]))
        out[slug] = {"archive": archived_runs(a["code"], page), "slug": slug, "lang": a["lang"], "country": a["country"], "code": a["code"], "snapshot": a["snapshot"],
                     "updated": page["updated"], "questions": page["questions"], "bulk_url": page["hero"]["bulk_url"],
                     "voice": page["hero"]["voice"], "flag": page["flag"], "facts": facts, "best": best, "ranked": ranked,
                     "pricing_pending": b.pricing_pending(page)}
    return out


def archived_runs(code: str, page: dict) -> list[dict]:
    """Older snapshots of a language ("archive" in its content file), newest first, that asked the same questions as the current
    run: each with its chains' scores and response times. A snapshot whose questions differ is
    skipped, so its numbers are never set beside today's."""
    now = b.evaluation(code, page["snapshot"])["questions_sha256"]
    out = []
    for a in sorted(page.get("archive", []), key=lambda a: a["snapshot"], reverse=True):
        snap = a["snapshot"]
        old = b.evaluation(code, snap)
        if old["questions_sha256"] != now:
            continue
        chains = []
        for c in old["chains"]:
            model, _, speech = c["name"].partition(" + ")
            speech = b.SPEECH_ALIASES.get(speech, speech) or b.DIRECT_AUDIO
            acc = c["accuracy"]
            chains.append({"model": model, "speech": speech, "acc": acc, "score": round(acc * 100 + 1e-9),
                           "time": c["latency"]})
        out.append({"snapshot": snap, "label": a["label"], "month": month_short(snap), "chains": chains})
    return out


def month_short(snapshot: str) -> str:
    y, m, _ = (int(x) for x in snapshot.split("-"))
    return f"{['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]} {y}"


def previous_runs(model: str, c: dict, L: dict) -> list[dict]:
    """The models this one replaced (models.json "replaces", newest first) that ran in an archived snapshot of the
    language, each as the chain to compare with: same speech recognition as `c` if that ran, else its best chain.
    Empty unless the direct predecessor (the first entry) has data, so "What changed since" never skips a version."""
    out = []
    for i, r in enumerate(MODELS[model].get("replaces") or []):
        for snap in L["archive"]:
            runs = [x for x in snap["chains"] if b.norm(x["model"]) == b.norm(r["name"])]
            if not runs:
                continue
            same = [x for x in runs if b.norm(x["speech"]) == b.norm(c["speech"])]
            pick = max(same or runs, key=lambda x: (x["acc"], -x["time"]))
            out.append({**pick, "name": r["name"], "on": r.get("on"), "notes": (r.get("notes") or {}).get(L["slug"], []),
                        "snapshot": snap, "like": bool(same)})
            break
        if i == 0 and not out:
            return []
    return out


def model_slugs() -> list[tuple[str, str]]:
    """(model, language slug) for every page: a model with at least one chain in that language."""
    return [(m, slug) for slug, L in languages().items() for m in sorted(L["best"], key=lambda m: L["ranked"].index(L["best"][m]))]


def rank_phrase(rank: int, values: list[float], value: float, lower_better: bool = False) -> str:
    """'#2 of 5', with ', tied' when another model has the same value."""
    tied = sum(1 for v in values if abs(v - value) < 1e-9) > 1
    return f"#{rank} of {len(values)}" + (", tied" if tied else "")


def competition_rank(values: list[float], value: float, lower_better: bool) -> int:
    return 1 + sum(1 for v in values if (v < value - 1e-9 if lower_better else v > value + 1e-9))


def and_join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def month_year(updated: str) -> str:
    months = {"Jan": "January", "Feb": "February", "Mar": "March", "Apr": "April", "May": "May", "Jun": "June", "Jul": "July",
              "Aug": "August", "Sep": "September", "Oct": "October", "Nov": "November", "Dec": "December"}
    m = re.match(r"([A-Z][a-z]{2}) \d+, (\d{4})", updated)
    return f"{months[m.group(1)]} {m.group(2)}" if m else updated


def samples_for(L: dict, chain: dict) -> dict:
    """The language's sample questions, answered by `chain`."""
    base = json.loads((b.DATA / L["code"] / "samples.json").read_text())
    ev = b.evaluation(L["code"], L["snapshot"])
    key = b.norm(chain["model"] + ("" if chain["speech"] == b.DIRECT_AUDIO else f" + {chain['speech']}"))
    i = [b.norm(b.full_name(c["name"])) for c in ev["chains"]].index(key)
    rows = {r["question"]: r for r in ev["rows"]}
    out = []
    for s in base["samples"]:
        a = rows[s["questionNumber"]]["answers"][i]
        out.append({**s, "answer": a["text"], "score": round(a["score"] * 100), "runtimeSeconds": a["seconds"], "runUrl": a["run"]})
    return {"totalQuestions": base["totalQuestions"], "samples": out}


# ---------------------------------------------------------------------------------------------------------
# page

def model_parts(model: str, lslug: str) -> dict:
    """What /models/<model>/<language>/ shows (src/pages/models/[model]/[language]/index.astro), one entry per section in
    page order; scripts/prepare_pages.py writes it to src/data/prepared/model/<model>/<language>.json. Numbers are
    formatted here, and so are the words a threshold picks ("above average", "among the fastest"), so that logic isn't
    written twice; the sentences around them are in the section components (src/components/language/model/)."""
    langs = languages()
    L = langs[lslug]
    meta = MODELS[model]
    mslug = meta["slug"]
    best, ranked, facts = L["best"], L["ranked"], L["facts"]
    c = best[model]
    pricing_pending = L["pricing_pending"]
    N = len(ranked)
    lang = L["lang"]
    scores = [x["score"] for x in ranked]
    times = [x["time"] for x in ranked]
    costs = [x["cost"] for x in ranked]
    rank = competition_rank([x["acc"] for x in ranked], c["acc"], False)
    t_rank = competition_rank([round(t, 1) for t in times], round(c["time"], 1), True)
    c_rank = competition_rank([round(x, 2) for x in costs], round(c["cost"], 2), True)
    leader = ranked[0]
    mean_score = sum(scores) / N
    same_cost = max(costs) - min(costs) < 0.005
    host = next((x for x in facts["order"] if x["sov"] and x["model"] != model), None)   # best self-hostable chain of another model
    own_sov = any(x["sov"] for x in facts["chains"] if x["model"] == model)
    label = b.chain_label(c)
    speech = "built-in audio" if c["speech"] == b.DIRECT_AUDIO else c["speech"]
    mlink = lambda name: f"{MODELS[name]['slug']}/{lslug}/"
    logo = lambda name: f"{ASSET}kinyarwanda/{b.logo24(name)}.svg"
    runs = previous_runs(model, c, L)      # the models this one replaced, in an archived snapshot; [] = no section
    prev = runs[0] if runs else None
    points = lambda d: f"{abs(d)} point{'s' * (abs(d) != 1)} {'higher' if d > 0 else 'lower'}"

    # ---- hero
    # Each point is a verb phrase ("is …" / "can …"), so any mix reads as one sentence after "It".
    good, bad = [], []
    (good if c["time"] < 10 else bad).append("is fast enough for phone calls" if c["time"] < 10 else "is too slow for live phone calls")
    if not same_cost and not pricing_pending:
        if c_rank == 1:
            good.append("is the cheapest of the " + str(N))
        elif c["cost"] >= max(costs) - 1e-9:
            bad.append("is costly")
    (good if own_sov else bad).append("can be self-hosted" if own_sov else "cannot be self-hosted")
    verdict = f"It {and_join(good)}, but {and_join(bad)}." if good and bad else f"It {and_join(good or bad)}."
    voice = {k: L["voice"][k].split("<br />") for k in ("text", "sub")}   # the content file breaks its lines with <br />
    if any(set(line) & set("<&") for lines in voice.values() for line in lines):
        raise SystemExit(f"{lslug}: hero.voice may hold only text and <br /> line breaks")
    hero = {
        "art": next((f"{ASSET}models/hero.{ext}" for ext in ("webp", "jpg", "png")
                     if (b.LANG / "assets" / "models" / f"hero.{ext}").exists()), None),
        "voice": {**voice, "time": L["voice"]["time"], "wave": b.WAVE, "played": b.WAVE_PLAYED},
        "logo": logo(model), "maker": meta["maker"], "kind": meta["kind"], "month": month_year(L["updated"]), "verdict": verdict,
        "stats": {"score": str(c["score"]), "time": f"{c['time']:.1f} s",
                  "timeRank": rank_phrase(t_rank, [round(t, 1) for t in times], round(c["time"], 1)),
                  "cost": None if pricing_pending else b.money(c["cost"]),
                  "costRank": None if pricing_pending else rank_phrase(c_rank, [round(x, 2) for x in costs], round(c["cost"], 2))},
    }

    # ---- how it compares
    if pricing_pending:
        cost = None
    else:
        word = "expensive" if c["cost"] >= max(costs) - 1e-9 else "cheap" if c_rank == 1 else "mid-priced"
        cost = {"same": same_cost, "money": b.money(c["cost"]), "word": word,
                "extreme": {"expensive": "highest", "cheap": "lowest"}.get(word)}
    chips = []
    if t_rank <= max(1, math.ceil(N / 3)):
        chips.append(f"Among the fastest, #{t_rank} of {N}")
    if c["time"] < 10:
        chips.append("Phone-ready, under 10 s")
    chips.append("The most accurate of the " + str(N) if rank == 1 else f"{leader['score'] - c['score']} points below the leader")
    if not pricing_pending and not same_cost and c["cost"] >= max(costs) - 1e-9:
        chips.append(f"Highest cost of the {N}")
    elif not pricing_pending and not same_cost and c_rank == 1:
        chips.append(f"Lowest cost of the {N}")
    if own_sov:
        chips.append("Open weights")
    level = "above average" if c["score"] > mean_score + 1 else "below average" if c["score"] < mean_score - 1 else "about average"
    compare = {
        "level": level,
        "contrast": "but" if (level == "below average") == (t_rank <= math.ceil(N / 3)) and level != "about average" else "and",
        "speedWord": ("among the fastest" if t_rank <= max(1, math.ceil(N / 3)) else
                      "among the slowest" if t_rank > N - math.ceil(N / 3) else "mid-table on speed"),
        "time": f"{c['time']:.1f}", "timeRank": t_rank,
        "phone": "well inside" if c["time"] <= 8 else "inside" if c["time"] < 10 else "over",
        "cost": cost,
        "selfHost": ({"label": b.chain_label(host), "score": host["score"],
                      "points": abs(host["score"] - c["score"]), "dir": "higher" if host["score"] > c["score"] else "lower"}
                     if host and not own_sov else None),
        "prev": ({"name": prev["name"],
                  "change": points(c["score"] - prev["score"]) if c["score"] != prev["score"] else "level",
                  "seconds": f"{abs(prev['time'] - c['time']):.1f}", "speed": "faster" if prev["time"] >= c["time"] else "slower"}
                 if prev else None),
        "chips": chips,
    }

    # ---- against the top three
    others = [x for x in ranked if x["model"] != model][:3]
    cols = [c, *others]
    differs = lambda vals: max(vals) - min(vals) > 1e-9
    best_score = max(x["acc"] for x in cols) if differs([x["acc"] for x in cols]) else None
    best_time = min(round(x["time"], 1) for x in cols) if differs([round(x["time"], 1) for x in cols]) else None
    best_cost = min(round(x["cost"], 2) for x in cols) if differs([round(x["cost"], 2) for x in cols]) else None

    def delta(value, ref, fmt, unit=""):
        if abs(value - ref) < 1e-9:
            return "same"
        return f"{'↑' if value > ref else '↓'} {fmt(abs(value - ref))}{unit}"

    table = [{
        "model": x["model"], "logo": logo(x["model"]), "href": None if i == 0 else mlink(x["model"]),
        "rank": ranked.index(x) + 1, "sov": x["sov"],
        "score": str(x["score"]), "scoreSub": f"#{rank} of {N}" if i == 0 else delta(x["score"], c["score"], str),
        "scoreBest": best_score is not None and x["acc"] >= best_score - 1e-9,
        "time": f"{x['time']:.1f} s",
        "timeSub": f"#{t_rank} of {N}" if i == 0 else delta(round(x["time"], 1), round(c["time"], 1), lambda v: f"{v:.1f}", " s"),
        "timeBest": best_time is not None and round(x["time"], 1) <= best_time,
        "cost": None if pricing_pending else b.money(x["cost"]),
        "costSub": None if pricing_pending else (
            rank_phrase(c_rank, [round(v, 2) for v in costs], round(c["cost"], 2)) if i == 0
            else delta(round(x["cost"], 2), round(c["cost"], 2), b.money)),
        "costBest": best_cost is not None and round(x["cost"], 2) <= best_cost,
    } for i, x in enumerate(cols)]

    # ---- what changed since the previous version; only when `prev` has data
    changed = None
    if prev:
        ds, dt = c["score"] - prev["score"], prev["time"] - c["time"]
        bars = [(x["name"], x["snapshot"]["month"], x["score"]) for x in reversed(runs)] + [(model, month_short(L["snapshot"]), c["score"])]
        top = max(v for _, _, v in bars)
        first = runs[-1]
        d0 = c["score"] - first["score"]
        changed = {
            "prev": prev["name"], "on": prev.get("on"), "prevRun": prev["snapshot"]["label"], "like": prev["like"],
            "speech": "built-in audio" if c["speech"] == b.DIRECT_AUDIO else f"{c['speech']} speech recognition",
            "prevChain": b.chain_label(prev), "chain": label,
            "score": {"before": str(prev["score"]), "after": str(c["score"]), "change": points(ds) if ds else "unchanged", "good": ds > 0},
            "time": {"before": f"{prev['time']:.1f}", "after": f"{c['time']:.1f} s",
                     "change": f"{abs(dt):.1f} seconds {'faster' if dt > 0 else 'slower'}" if abs(dt) >= 0.05 else "unchanged",
                     "good": dt > 0},
            "notes": [{"good": tone == "good", "text": text} for tone, text in prev["notes"]],
            "bars": [{"name": n, "month": d, "score": v, "height": f"{v / top * 194:.0f}"} for n, d, v in bars],
            "caption": (f"{points(d0)} than {first['name']} in {first['snapshot']['month']}" if d0
                        else f"Level with {first['name']} in {first['snapshot']['month']}"),
        }

    # ---- where you can run it
    run = {"country": L["country"], "maker": meta["maker"], "hostedIn": meta.get("hosted_in") or [],
           "zdrIn": meta.get("zdr_in") or [], "inRegionNote": meta.get("in_region_note"),
           "cost": None if pricing_pending else b.money(c["cost"]), "chain": label, "score": c["score"],
           "host": ({"href": mlink(host["model"]), "logo": logo(host["model"]), "label": b.chain_label(host), "score": host["score"]}
                    if host and not own_sov else None)}

    # ---- planet
    full = c["eco_full"]
    covered = full.get("coverage") == "text_model_only"
    ref = host if (host and not own_sov) else None
    ref_full = ref["eco_full"] if ref else None
    ref_cov = bool(ref_full and ref_full.get("coverage") == "text_model_only")
    volume = {"subject": {} if pricing_pending else {"cost": c["cost"]}, "ref": None, "perMonth": 50000}
    planet = {"chain": label, "ref": b.chain_label(ref) if ref else None, "covered": None,
              "reason": ("Direct-audio inference is outside the current EcoCost scope." if c["speech"] == b.DIRECT_AUDIO
                         else "The public run records for this chain contain no EcoCost result.")}
    if covered:
        v = full["co2e_g_per_1000"]
        volume["subject"].update({"co2e": v["value"], "waterL": full["water_ml_per_1000"] / 1000,
                                  "energyKwh": full["energy_wh_per_1000"] / 1000})
        lo, hi = v["min"], v["max"]
        planet["covered"] = {
            "co2e": f"{v['value']:.1f}", "low": f"{lo:.1f}", "high": f"{hi:.1f}",
            "position": f"{(0 if hi <= lo else (v['value'] - lo) / (hi - lo)) * 100:.0f}",
            "confidence": (full.get("confidence") or ["low"])[0],
            "water": f"{full['water_ml_per_1000']:.0f}", "energy": f"{full['energy_wh_per_1000']:.0f}",
            "treeMinutes": f"{v['value'] / (21000 / 525600):.0f}", "ledMinutes": f"{full['energy_wh_per_1000'] / 10 * 60:.0f}",
            "art": next((f"{ASSET}models/ecocost.{ext}" for ext in ("webp", "jpg", "png")
                         if (b.LANG / "assets" / "models" / f"ecocost.{ext}").exists()), None),
        }
    if ref:
        volume["ref"] = {"label": b.chain_label(ref), **({} if pricing_pending else {"cost": ref["cost"]})}
        if ref_cov and covered:
            volume["ref"].update({"co2e": ref_full["co2e_g_per_1000"]["value"], "waterL": ref_full["water_ml_per_1000"] / 1000,
                                  "energyKwh": ref_full["energy_wh_per_1000"] / 1000})

    # ---- FAQ (text; escaped here, as Faq.astro inserts it as HTML)
    faq = [(f"How good is {model} at {lang}?",
            f"As of {month_year(L['updated'])}, {model} with {speech} speech recognition scores {c['score']} out of 100 on the {lang} "
            f"questions, #{rank} of {N} models. It answers in {c['time']:.1f} seconds." if c["speech"] != b.DIRECT_AUDIO else
            f"As of {month_year(L['updated'])}, {model} listening to the audio directly scores {c['score']} out of 100 on the {lang} "
            f"questions, #{rank} of {N} models. It answers in {c['time']:.1f} seconds.")]
    if meta["maker"] == "OpenAI":
        faq.append((f"Does ChatGPT understand {lang}?",
                    f"ChatGPT is OpenAI’s app; we test its models directly. {model} scored {c['score']} on spoken {lang} questions, #{rank} of {N}."))
    else:
        faq.append((f"Does {model} understand {lang}?",
                    (f"{model} scored highest of the {N} models we tested: {c['score']} out of 100 on spoken {lang} questions "
                     f"with {speech}." if rank == 1 else
                     f"Partly. {model} scored {c['score']} out of 100 on spoken {lang} questions with {speech}, #{rank} of {N} models; "
                     f"{leader['model']} scored {leader['score']}.")))
    if prev:
        ds = c["score"] - prev["score"]
        faq.append((f"Is {model} better than {prev['name']} for {lang}?",
                    (f"On the same {L['questions']} questions it scores {points(ds)} " if ds else f"On the same {L['questions']} questions it scores the same ") +
                    f"({prev['score']} to {c['score']}, {prev['snapshot']['label']} to {L['updated']}) "
                    f"and answers in {c['time']:.1f} s instead of {prev['time']:.1f} s."))
    faq.append((f"Can I run {model} on my own servers?",
                (f"Yes. {model} has open weights, so you can host it yourself, together with an open speech model such as Omnilingual." if own_sov else
                 f"No. {model} is only available from {meta['maker']}’s cloud. " + (f"The best chain you can host yourself is {b.chain_label(host)} (score {host['score']})." if host else "None of the chains we tested can be self-hosted."))))
    eco_text = (f"Its estimated footprint is {full['co2e_g_per_1000']['value']:.1f} g CO₂e per 1,000 questions for the language-model step (confidence: {(full.get('confidence') or ['low'])[0]})." if covered
                else "Its carbon footprint is not covered by our EcoCost estimate yet.")
    faq.append((f"What does {model} cost, and what is its carbon footprint?",
                (f"Pricing is coming soon. {eco_text}" if pricing_pending else
                 f"On Gooey.AI the observed charge for {label} was {b.money(c['cost'])} per 1,000 questions. {eco_text}")))
    faq.append(("How often are these results updated?",
                f"The numbers on this page come from the {L['updated']} run of {L['questions']} questions. We update the page when we re-run the benchmark."))
    faq = [(esc(q), esc(a)) for q, a in faq]

    # ---- footer: the same model in other languages, and its EcoCost page (scripts/build_model_ecocost.py)
    footer = {**b.language_list(lang, lambda s: f"{mslug}/{s}/" if s in langs and model in langs[s]["best"] else None),
              "newLanguageUrl": None, "ecocost": f"{mslug}/ecocost/" if meta.get("ecocost") else None}

    # ---- search and sharing tags
    base = f"{model} in {lang}: Accuracy, Speed & Cost"
    title = seo.fit(base + seo.BRAND, base, f"{model} in {lang}{seo.BRAND}", hi=seo.TITLE_MAX, what=f"{model} in {lang} title")
    how = f"How {model} does on spoken {lang} questions: score {c['score']} out of 100 (#{rank} of {N} models), {c['time']:.1f} s response"
    # While pricing is "Coming soon" the description leaves cost out (see b.pricing_pending).
    hosting = "it can be self-hosted" if own_sov else "it cannot be self-hosted"
    description = seo.fit(*([f"{how}, and {hosting}."] if pricing_pending else [f"{how}, {b.money(c['cost'])} per 1,000 questions."]),
                          f"{how}.",
                          f"{model} on spoken {lang} questions: {c['score']}/100 (#{rank} of {N} models), {c['time']:.1f} s response.",
                          lo=seo.DESC_MIN, hi=seo.DESC_MAX, what=f"{model} in {lang} description")
    path = f"models/{mslug}/{lslug}"
    # Share card: whether the model can be self-hosted, and its Index (its best chain's) with its rank among the models.
    speech_logo = b.SPEECH_FILES[c["speech"]]
    card = {"eyebrow": f"{lang} evaluation · {meta['maker']}", "title": f"{model} in {lang}", "date": L["updated"],
            **({"badge": ["Sovereign-deployable", "landmark"]} if own_sov else {}),   # no tag for private models
            "visual": {"kind": "score", "label": f"{lang} Index", "sub": "Accuracy on spoken questions",
                       "value": c["score"], "note": f"#{rank} of {N} models", "sovereign": own_sov,
                       "chain": label, "logos": [f"language/assets/kinyarwanda/{b.logo24(model)}.svg",
                                                 f"language/assets/kinyarwanda/{'icon-mic-legend' if speech_logo == 'icon-mic' else speech_logo}.svg"]}}
    image = seo.og_image(path, card, f"{model} in {lang}: {lang} Index {c['score']} out of 100, #{rank} of {N} models, "
                                     f"with a {c['time']:.1f} s median reply.")
    graph = [seo.ORG, seo.webpage(path, title, description, image, L["snapshot"],
                                  seo.language(lang, b.content(lslug).get("endonym"))),
             seo.breadcrumbs(path, [("Home", seo.SITE), seo.EVALS, (lang, seo.url(f"language/{lslug}")), (model, None)]),
             *seo.faq_page(path, faq)]
    tags = seo.head(path=path, title=title, description=description, og_title=base, image=image, graph=graph)

    return {
        "model": model, "modelSlug": mslug, "slug": lslug, "lang": lang, "updated": L["updated"],
        "questions": L["questions"], "n": N, "rank": rank, "speech": speech, "directAudio": c["speech"] == b.DIRECT_AUDIO,
        "open": own_sov, "pricingPending": pricing_pending,
        "links": {"bulk": L["bulk_url"], "docsEval": DOCS_EVAL, "contact": CONTACT, "api": API},
        "seo": tags,
        "config": {"lang": lang, "model": model, "samples": samples_for(L, c), "who": b.answered_by(model, c["speech"]),
                   "volume": volume},
        "hero": hero, "compare": compare, "table": table, "changed": changed, "run": run, "planet": planet,
        "faq": b.faq_list(faq, open_first=1), "footer": footer,
    }
