"""Gates of the proof run (step 7), read from the proof clone after `py -I run.py --reference-results <ref>`.

    python -I proof_checks.py <proof clone> <reference results folder> [<run name, default run>]

Writes in the job folder: check_counts.csv (count of every check, class and model at each point beside the
reference), reproduction_status.csv (the reproduction table of the run with the differing rows of each table) and
proof_solves.csv (solves by source and status); prints the counts the REPORT quotes and the seconds of each step.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
POINTS = ["b1", "final", "final_stage4", "results"]


def rd(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def summary(p):
    d = defaultdict(int)
    for r in rd(p):
        d[(r["check"], r["class"], r["model"])] += int(float(r["count"]))
    return d


def write(name, rows):
    with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    clone, ref = Path(sys.argv[1]), Path(sys.argv[2])
    run = sys.argv[3] if len(sys.argv) > 3 else "run"
    res = clone / "results"
    # check counts
    rows = []
    for pt in POINTS:
        a, b = summary(res / "checks" / pt / "gate_summary.csv"), summary(ref / "checks" / pt / "gate_summary.csv")
        for k in sorted(set(a) | set(b)):
            rows.append(dict(point=pt, check=k[0], cls=k[1], model=k[2], reference=b.get(k, 0), now=a.get(k, 0),
                             change=a.get(k, 0) - b.get(k, 0)))
    write("check_counts.csv", rows)
    print("== check counts (FAIL and WARN totals by check)")
    for pt in POINTS:
        tot = Counter()
        totr = Counter()
        for r in rows:
            if r["point"] == pt and r["cls"] in ("FAIL", "WARN"):
                tot[(r["check"], r["cls"])] += r["now"]
                totr[(r["check"], r["cls"])] += r["reference"]
        print(pt, {f"{c} {k}": f"{tot[(c, k)]} (ref {totr[(c, k)]})" for c, k in sorted(set(tot) | set(totr))})
    ch = [r for r in rows if r["change"]]
    print("rows with a changed count:", len(ch))
    for r in ch:
        print("  ", r)
    # solves
    models = {m["model"]: m for m in rd(clone / "config" / "gates" / "models.csv")}
    rr = rd(res / "results_runs.csv")
    chain = [r for r in rr if models.get(r["model"], {}).get("kind") in ("energy", "transport")]
    other = [r for r in rr if r not in chain]
    sol = []
    sol += [dict(source="results_runs energy and transport", status=s, count=n)
            for s, n in Counter(r["status"] for r in chain).items()]
    sol += [dict(source="results_runs sector and scripts", status=s, count=n)
            for s, n in Counter(r["status"] for r in other).items()]
    ws = clone / "workspace" / run
    sl = rd(ws / "solve_log_raw.csv") if (ws / "solve_log_raw.csv").exists() else []
    sol += [dict(source="solve.py log", status=s, count=n) for s, n in Counter(r["status"] for r in sl).items()]
    b1 = [json.loads(x) for x in (ws / "b1_solves.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    sol += [dict(source="glpsol wrapper log (B1 runners and model scripts)", status=s, count=n)
            for s, n in Counter((r.get("status") or "no output") for r in b1 if r.get("output")).items()]
    write("proof_solves.csv", sol)
    print("== solves", sol)
    print("solve.py log by stage tag:", Counter(("S0" if "_S0_" in r["data"] else "FINAL" if "_FINAL_" in r["data"]
                                                 else "Stage 4 or base") for r in sl))
    gua = [r for r in other if r["model"] == "GUA_AFOLU"]
    print("GUA_AFOLU runs:", [(r["scenario"], r["status"], r["objective"]) for r in gua])
    se = rd(res / "sector_emissions.csv")
    print("sector_emissions rows:", len(se), "GUA_AFOLU:", sum(1 for r in se if r["model"] == "GUA_AFOLU"))
    # reproduction
    rep = rd(res / "checks" / "reproduction.csv")
    out = []
    for r in rep:
        out.append(r)
        if r["rows_missing"] not in ("0", "") or r["rows_added"] not in ("0", "") or \
                r["rows_equal"] != r["rows_compared"]:
            print("  reproduction", {k: r[k] for k in ("table", "rows_compared", "rows_equal", "rows_missing",
                                                         "rows_added", "largest_difference")})
    write("reproduction_status.csv", out)
    print("tables compared:", len(rep))
    # timings
    print("== seconds per step")
    for ln in (ws / "steps.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(ln)
        if "step" in d and ("done" in d or "stopped" in d):
            print(d["step"], d.get("seconds"), "stopped" if "stopped" in d else "")


if __name__ == "__main__":
    main()
