"""Step A1 screening: first 300 records of each saved search, title first, then abstract.

Rule (written before reading the results):
  title test     the title names the topic of the search's channel (TOPIC terms below)
  abstract test  the abstract prints a number with a unit or a percentage, or the
                 record is a review (review, meta-analysis, survey of studies)
  kept           both tests pass and the abstract concerns energy, electricity, fuel,
                 travel demand or cost; otherwise dropped with the first failing test.
A manual pass then overrides rows listed in screening_overrides.csv
(search_id, openalex_id, decision, channel, reason).

Writes screening.csv (no abstracts). Reads downloads/openalex/S*.csv.
"""
import csv
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
SRC = JOB / "downloads" / "openalex"

TOPIC = {
    "D1": r"robot|automat|industry 4|digitali|smart manufactur|warehouse|logistic",
    "D2": r"humanoid|service robot|robot",
    "D3": r"data cent|datacent|artificial intelligence|\bai\b|computing|cloud|digital",
    "T1": r"autonomous|automated|self-driving|driverless|robotaxi|shared autonomous|automated taxi",
    "T2": r"truck|platoon|freight|autonomous|automated",
    "C1": r"solar|photovoltaic|\bpv\b|wind|battery|batteries|robot|automat|manufactur",
    "C2": r"autonomous|automated|robotaxi|electric vehicle|battery|cost",
    "P1": r"model|scenario|outlook",
}
SEARCH_CH = {"S01": "D1", "S02": "D1", "S03": "D1", "S04": "D1", "S05": "D2", "S06": "D3",
             "S07": "D3", "S08": "T1", "S09": "T1", "S10": "T2", "S11": "C1", "S12": "C1",
             "S13": "P1", "S13b": "P1", "S14": "D1"}
NUM = re.compile(r"\d+(?:[.,]\d+)?\s?(?:%|percent|per cent|kwh|mwh|gwh|twh|pj|ej|kw\b|mw\b|gw\b|"
                 r"usd|\$|us\$|km|mtoe|mt\b|tonnes|times)", re.I)
REVIEW = re.compile(r"\breview\b|meta-analys|systematic|literature|state of the art", re.I)
ENERGY = re.compile(r"energy|electric|fuel|power|travel|vmt|vkt|cost|emission|carbon", re.I)


def main():
    over = {}
    ov = JOB / "screening_overrides.csv"
    if ov.exists():
        with open(ov, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                over[(r["search_id"], r["openalex_id"])] = r
    out = []
    for p in sorted(SRC.glob("S[0-9]*.csv")):
        sid = p.stem
        ch = SEARCH_CH[sid]
        with open(p, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))[:300]
        for r in rows:
            t, a = r["title"], r["abstract"]
            if not re.search(TOPIC[ch], t, re.I):
                dec, why = "dropped", "title off the channel topic"
            elif not a:
                dec, why = "dropped", "no abstract in OpenAlex and title gives no number"
            elif not ENERGY.search(a):
                dec, why = "dropped", "abstract not about energy, travel or cost"
            elif NUM.search(a):
                dec, why = "kept", "abstract prints a quantity"
            elif REVIEW.search(t + " " + a):
                dec, why = "kept", "review of studies"
            else:
                dec, why = "dropped", "abstract prints no quantity"
            o = over.get((sid, r["openalex_id"]))
            chan = ch
            if o:
                dec, why, chan = o["decision"], o["reason"], o["channel"] or ch
            out.append({"search_id": sid, "rank": r["rank"], "openalex_id": r["openalex_id"],
                        "doi": r["doi"], "title": t.replace(chr(0x2014), " - "), "year": r["year"], "decision": dec,
                        "channel": chan, "reason": why})
    with open(JOB / "screening.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    c = Counter((r["search_id"], r["decision"]) for r in out)
    for sid in sorted({r["search_id"] for r in out}):
        print(sid, c[(sid, "kept")], "kept of", c[(sid, "kept")] + c[(sid, "dropped")])


if __name__ == "__main__":
    main()
