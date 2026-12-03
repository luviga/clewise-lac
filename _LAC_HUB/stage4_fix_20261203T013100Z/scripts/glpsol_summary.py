"""glpsol --check results of every energy-chain file of this job in one table, machine paths removed.
Inputs: compile_final.csv (18 base FINAL files), glpsol_check_stage4_*.csv (Stage 4 files), the Jamaica OPT and LTSOPT
lines given as a JSON-lines file. Writes glpsol_check_all.csv and prints a table per model for the REPORT.
Usage: python -I glpsol_summary.py <jamaica json lines>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import re
import sys
from collections import defaultdict

JOB = M.JOB
root_pat = re.compile(re.escape(str(M.ROOT)) + r"[\\/]?", re.I)


def clean(s):
    return root_pat.sub("", str(s or "")).replace("\\", "/")


rows = []
for r in csv.DictReader(open(JOB / "compile_final.csv", encoding="utf-8")):
    rows.append(dict(model=r["model"], scenario=r["scenario"], kind="base FINAL", translation=r["translation"],
                     detail=clean(r.get("output", ""))))
for f in sorted(JOB.glob("glpsol_check_stage4*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8")):
        rows.append(dict(model=r["model"], scenario=r["scenario"], kind="Stage 4", translation=r["translation"],
                         detail=clean(r.get("output", ""))))
for line in open(sys.argv[1], encoding="utf-8"):
    if line.strip().startswith("{"):
        d = json.loads(line)
        rows.append(dict(model=d["model"], scenario=d["scenario"], kind="Stage 4",
                         translation="translated" if d["rc"] == 0 and "rows=" in d["out"] else "T0",
                         detail=clean(d["out"])))
with open(JOB / "glpsol_check_all.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
# clean the per-run tables in place too
for f in [JOB / "compile_final.csv"] + sorted(JOB.glob("glpsol_check_stage4*.csv")):
    t = f.read_text(encoding="utf-8")
    f.write_text(root_pat.sub("", t).replace("\\\\", "/"), encoding="utf-8", newline="\n")
by = defaultdict(lambda: defaultdict(int))
for r in rows:
    by[r["model"]][(r["kind"], r["translation"])] += 1
print("| Model | Base FINAL translated | Stage 4 files translated | Not translated |")
print("|---|---|---|---|")
for m in sorted(by):
    c = by[m]
    print(f"| {m} | {c[('base FINAL', 'translated')]} | {c[('Stage 4', 'translated')]} | "
          f"{sum(v for k, v in c.items() if k[1] != 'translated')} |")
print(len(rows), "files,", sum(r["translation"] == "translated" for r in rows), "translated")
