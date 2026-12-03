"""Step 0: tracked files the compile changed, compared with the head by key (row order ignored, values to 1e-9).
Writes compile_diff.csv (file, kind, rows differing or 'binary') in the job folder.
Usage: python -I compile_diff.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import subprocess
import tempfile
from pathlib import Path

from keyed_compare import compare_files

ROOT, JOB = M.ROOT, M.JOB
st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True,
                    text=True).stdout.splitlines()
paths = [ln[3:] for ln in st if ln[:2].strip() == "M"]
model_dirs = ("CostaRica/", "DominicanRepublic/", "Ecuador/", "Guatemala/", "Honduras/", "Jamaica/")
rows = []
with tempfile.TemporaryDirectory(dir=M.GATES_TMP) as tmp:
    for p in paths:
        if not p.startswith(model_dirs):
            continue
        if not p.endswith(".csv"):
            rows.append(dict(file=p, kind="binary or text", result="changed bytes (not compared)"))
            continue
        head = Path(tmp) / "head.csv"
        head.write_bytes(subprocess.run(["git", "show", f"HEAD:{p}"], cwd=ROOT, capture_output=True).stdout)
        diffs, _ = compare_files(head, ROOT / p)
        kinds = {}
        for d in diffs:
            kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
        rows.append(dict(file=p, kind="csv", result="equal by key" if not diffs else
                         "; ".join(f"{k} {v}" for k, v in sorted(kinds.items()))))
with open(JOB / "compile_diff.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["file", "kind", "result"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows), "files;", sum(r["result"] == "equal by key" for r in rows), "equal by key")
for r in rows:
    if r["result"] != "equal by key":
        print(r)
