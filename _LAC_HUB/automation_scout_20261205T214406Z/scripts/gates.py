"""Step F: gates 2, 3, 4 and 6 (gates 1 and 5 run with git and check_sizing.py).

Gate 2  every source id of evidence.csv, sizing.csv and proposed_stress_case.csv is in sources.csv;
        every evidence row has a locator.
Gate 3  every source file exists and its SHA-256 matches sources.csv.
Gate 4  the last spot check round has 15 rows, all confirmed.
Gate 6  no tracked job file holds an abstract column, the search script or the API key (the key is
        read from the environment and compared, never printed); no file written by the job holds an
        em dash.
"""
import csv
import hashlib
import os
import subprocess
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
REPO = JOB.parent.parent


def rd(name):
    return list(csv.DictReader(open(JOB / name, encoding="utf-8")))


def main():
    res = {}
    src = {r["id"]: r for r in rd("sources.csv")}
    ev = rd("evidence.csv")
    bad = [r["evidence_id"] for r in ev if r["source_id"] not in src or not r["locator"].strip()]
    for r in rd("sizing.csv"):
        bad += [f"sizing:{s}" for s in r["source_ids"].split(";") if s not in src]
    for r in rd("proposed_stress_case.csv"):
        bad += [f"proposal:{s}" for s in r["source_ids"].split(";") if s and s not in src]
    res["gate 2 source ids and locators"] = ("PASS", len(ev)) if not bad else ("FAIL", bad[:10])
    bad = []
    for sid, r in src.items():
        p = JOB / r["file"]
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
            bad.append(sid)
    res["gate 3 source files and SHA-256"] = ("PASS", len(src)) if not bad else ("FAIL", bad)
    sc = rd("spot_checks.csv")
    last = max(int(r["round"]) for r in sc)
    lr = [r for r in sc if int(r["round"]) == last]
    ok = len(lr) == 15 and all(r["result"] == "confirmed" for r in lr)
    res["gate 4 spot check"] = ("PASS" if ok else "FAIL", f"round {last}: {sum(r['result'] == 'confirmed' for r in lr)} of {len(lr)}")
    tracked = subprocess.run(["git", "ls-files", "--", str(JOB.relative_to(REPO)).replace("\\", "/")],
                             cwd=REPO, capture_output=True, text=True).stdout.split()
    tracked = [REPO / t for t in tracked]
    for p in JOB.rglob("*"):
        if p.is_file() and "downloads" not in p.parts and p not in tracked:
            tracked.append(p)
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    issues = []
    for p in tracked:
        b = p.read_bytes()
        t = b.decode("utf-8", "replace")
        if key and key in t:
            issues.append(f"key in {p.name}")
        if p.name == "openalex_search.py":
            issues.append("search script tracked")
        if p.suffix == ".csv" and "abstract" in [c.strip().lower() for c in t.split("\n", 1)[0].split(",")]:
            issues.append(f"abstract column in {p.name}")
        if chr(0x2014) in t and not p.name.startswith("BRIEF_"):
            issues.append(f"em dash in {p.name}")
    res["gate 6 tracked content"] = ("PASS", f"{len(tracked)} files") if not issues else ("FAIL", issues)
    for k, v in res.items():
        print(f"{k}: {v[0]} ({v[1]})")


if __name__ == "__main__":
    main()
