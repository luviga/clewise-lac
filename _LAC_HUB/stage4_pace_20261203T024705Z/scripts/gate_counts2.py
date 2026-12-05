"""gate_counts.csv: per point, check, class and kind of file (base scenarios or Stage 4 files) the count of findings at
the head of #30 (step 0) and now (step 6), with the difference, from gate_results.csv of each run.
Usage: python -I gate_counts2.py <head_b1> <head_final> <now_b1> <now_final>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter
from pathlib import Path

BASE = {"BAU", "NDC", "LTS", ""}


def counts(folder):
    c = Counter()
    for r in csv.DictReader(open(Path(folder) / "gate_results.csv", encoding="utf-8")):
        kind = "base" if r["scenario"] in BASE else "stage4"
        c[(r["point"], r["check"], r["class"], kind, r["model"])] += 1
    return c


def main():
    hb, hf, nb, nf = sys.argv[1:5]
    head, now = counts(hb) + counts(hf), counts(nb) + counts(nf)
    rows = []
    for k in sorted(set(head) | set(now)):
        rows.append(dict(point=k[0], check=k[1], cls=k[2], files=k[3], model=k[4], head=head[k], now=now[k],
                         change=now[k] - head[k]))
    with open(M.JOB / "gate_counts.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tot = Counter()
    for r in rows:
        tot[(r["point"], r["cls"], r["files"], "head")] += r["head"]
        tot[(r["point"], r["cls"], r["files"], "now")] += r["now"]
    for k in sorted(tot):
        print(k, tot[k])
    moved = Counter()
    for r in rows:
        if r["change"]:
            moved[(r["point"], r["check"], r["cls"], r["files"])] += r["change"]
    print("moved:")
    for k, v in sorted(moved.items()):
        print(" ", k, v)


if __name__ == "__main__":
    main()
