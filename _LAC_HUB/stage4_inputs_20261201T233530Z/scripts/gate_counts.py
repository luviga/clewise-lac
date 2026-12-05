"""gate_counts.csv: per point, check, class and model the count at the head (step 0, head code on this job's
compiled files), after Part A (step 6) and now (step 11, base scenarios), plus the count on the Stage 4 files of
the final point (--stage4). Counts come from gate_results.csv of each run (findings only).
Usage: python -I gate_counts.py <head_b1> <head_final> <a_b1> <a_final> <now_b1> <now_final_stage4>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter
from pathlib import Path

BASE = {"BAU", "NDC", "LTS", ""}


def counts(folder, point, base_only=None):
    c = Counter()
    for r in csv.DictReader(open(Path(folder) / "gate_results.csv", encoding="utf-8")):
        if base_only is True and r["scenario"] not in BASE:
            continue
        if base_only is False and r["scenario"] in BASE:
            continue
        c[(point, r["check"], r["class"], r["model"])] += 1
    return c


hb, hf, ab, af, nb, nf = sys.argv[1:7]
head = counts(hb, "b1") + counts(hf, "final")
parta = counts(ab, "b1") + counts(af, "final")
now = counts(nb, "b1") + counts(nf, "final", True)
s4 = counts(nf, "final", False)
keys = sorted(set(head) | set(parta) | set(now) | set(s4))
rows = [dict(point=k[0], check=k[1], **{"class": k[2]}, model=k[3], count_head=head.get(k, 0),
             count_after_part_a=parta.get(k, 0), count_now=now.get(k, 0), count_stage4_files=s4.get(k, 0),
             equal_head_now="yes" if head.get(k, 0) == now.get(k, 0) else "no") for k in keys]
with open(M.JOB / "gate_counts.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for p in ("b1", "final"):
    for cls in ("FAIL", "WARN"):
        print(p, cls, "head", sum(r["count_head"] for r in rows if r["point"] == p and r["class"] == cls),
              "after A", sum(r["count_after_part_a"] for r in rows if r["point"] == p and r["class"] == cls),
              "now", sum(r["count_now"] for r in rows if r["point"] == p and r["class"] == cls),
              "stage4 files", sum(r["count_stage4_files"] for r in rows if r["point"] == p and r["class"] == cls))
print("rows", len(rows), "moved head to now:", sum(r["equal_head_now"] == "no" for r in rows))
