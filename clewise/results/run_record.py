"""results/run_record.csv: key and value rows that say how the last full run was made, with no date, time, duration,
machine path or hash: the solver and its settings (config/execution/solver.csv), the versions of Python, pandas,
openpyxl, GLPK and CPLEX, the number of solves by status, and the steps run.

    py -I run_record.py <out csv> --solves <solve.py log> --b1-solves <glpsol wrapper log>
                        --stage4-solves <stage4_run.py log> --steps <steps log of run.py>
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _csv(p):
    if not Path(p).exists():
        return []
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _version(cmd, pattern):
    exe = shutil.which(cmd[0])
    if not exe:
        return "not found"
    try:
        r = subprocess.run([exe] + cmd[1:], capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return "not found"
    m = re.search(pattern, r.stdout + r.stderr)
    return m.group(1) if m else "not found"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--solves", default="")
    ap.add_argument("--b1-solves", default="")
    ap.add_argument("--stage4-solves", default="")
    ap.add_argument("--steps", default="")
    a = ap.parse_args(argv)
    import openpyxl
    import pandas
    rows = [dict(key=f"solver_{r['key']}" if r["key"] != "solver" else "solver", value=r["value"])
            for r in _csv(ROOT / "config" / "execution" / "solver.csv")]
    rows += [dict(key="python_version", value=sys.version.split()[0]),
             dict(key="pandas_version", value=pandas.__version__),
             dict(key="openpyxl_version", value=openpyxl.__version__),
             dict(key="glpk_version", value=_version(["glpsol", "--version"], r"v(\d+\.\d+)")),
             dict(key="cplex_version", value=_version(["cplex", "-c", "quit"], r"Optimizer (\d+(?:\.\d+)+)"))]
    st = Counter()
    for r in _csv(a.solves):  # solve.py: Stage 0, Stage 3 and Stage 4 solves (and the emission cap checks)
        if r.get("status"):
            st[("solve.py", r["status"])] += 1
    if a.b1_solves and Path(a.b1_solves).exists():
        for ln in Path(a.b1_solves).read_text(encoding="utf-8").splitlines():
            if ln.strip():
                st[("B1 runners", (json.loads(ln).get("status") or "no status"))] += 1
    for (who, s), n in sorted(st.items()):
        rows.append(dict(key=f"solves {who} {s}", value=n))
    done = []
    if a.steps and Path(a.steps).exists():
        for ln in Path(a.steps).read_text(encoding="utf-8").splitlines():
            d = json.loads(ln)
            if d.get("done") and d.get("step") not in done:
                done.append(d["step"])
    rows.append(dict(key="steps_run", value="|".join(done)))
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["key", "value"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows ->", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
