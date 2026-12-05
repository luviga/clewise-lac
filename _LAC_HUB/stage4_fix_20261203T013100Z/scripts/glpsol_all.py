"""glpsol_check_all.csv: glpsol --check (translation, no solve) of the 18 base FINAL files (from the Stage 3 rebuild
log of step 1, work/stage3_build_step1.log) and of the 77 Stage 4 files (glpsol_check_stage4_*.csv of
check_stage4_files.py), machine paths removed. Prints the count per kind and result.
Usage: python -I glpsol_all.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import ast
import csv
import re
from collections import Counter

JOB = M.JOB
rows = []
for line in open(JOB / "work" / "stage3_build_step1.log", encoding="utf-8", errors="replace"):
    if line.startswith("{'model'") and "'translation'" in line:
        d = ast.literal_eval(line.strip())
        m = re.search(r"rows=(\d+) columns=(\d+)", d["output"])
        rows.append(dict(kind="final", model=d["model"], scenario=d["scenario"], translation=d["translation"],
                         rows=m.group(1) if m else "", columns=m.group(2) if m else ""))
for f in sorted(JOB.glob("glpsol_check_stage4_*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8")):
        m = re.search(r"rows=(\d+) columns=(\d+)", r["output"])
        rows.append(dict(kind="stage4", model=r["model"], scenario=r["scenario"], translation=r["translation"],
                         rows=m.group(1) if m else "", columns=m.group(2) if m else ""))
with open(JOB / "glpsol_check_all.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(Counter((r["kind"], r["translation"]) for r in rows))
