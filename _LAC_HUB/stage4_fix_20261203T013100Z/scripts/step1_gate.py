"""Step 1.4 gate: the compiled (_0) and FINAL files of every model against the baseline (the #30 head files kept in
the temporary folder `head`), key by key. Allowed: in GUA_ENERGY only EmissionActivityRatio of DIST_FOI, DIST_GSL
and DIST_LPG on CO2e_sources. Also: BAU values equal the workbook cells in every year; in NDC and LTS the DIST_GSL
ratio new over old equals the cell ratio in every year; history through history_end_year identical in BAU, NDC and
LTS for these keys. Writes step1_gate.csv (file, result, detail) and step1_gate_cells.csv in the job folder.
Usage: python -I step1_gate.py <baseline folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

from keydiff import diff, read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402

TECHS = {"DIST_FOI", "DIST_GSL", "DIST_LPG"}
LABEL = "CO2e_sources"
FILE_DIGITS = 4  # decimals of the NDC and LTS EmissionActivityRatio values in the compiled files (B1 output)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    base = Path(sys.argv[1])
    paths = {r["model"]: r["path"] for r in csv.DictReader(open(ROOT / "config" / "gates" / "models.csv"))}
    cells = {r["technology"]: (float(r["before"]), float(r["after"]))
             for r in csv.DictReader(open(JOB / "gua_emission_cells.csv", encoding="utf-8"))}
    last = int(LT.controller("history_end_year"))
    out, cell_rows = [], []
    values = {}
    for r in csv.DictReader(open(JOB / "baseline_files.csv", encoding="utf-8")):
        if r["kind"] not in ("compiled", "final"):
            continue
        now = ROOT / r["file"]
        if not now.exists():
            out.append(dict(file=r["file"], result="FAIL", detail="file missing now"))
            continue
        if sha(now) == r["sha256"]:
            out.append(dict(file=r["file"], result="identical bytes", detail=""))
            continue
        a, b = read(base / r["file"], paths[r["model"]]), read(now, paths[r["model"]])
        d = diff(a, b)
        allowed = [x for x in d if r["model"] == "GUA_ENERGY" and x[0] == "EmissionActivityRatio"
                   and x[1][1] in TECHS and x[1][2] == LABEL]
        other = [x for x in d if x not in allowed]
        out.append(dict(file=r["file"], result="FAIL" if other else ("only the Guatemala cells" if allowed else
                                                                         "equal by key (bytes differ)"),
                        detail=f"{len(allowed)} allowed keys; {len(other)} other keys"
                               + (f"; first {other[0]}" if other else "")))
        for p, k, x, y in allowed:
            cell_rows.append(dict(kind=r["kind"], scenario=r["scenario"], technology=k[1], mode=k[3], year=k[4],
                                  before=x, after=y))
            values[(r["kind"], r["scenario"], k[1], k[3], k[4])] = (x, y)
    # BAU equals the workbook cells; NDC and LTS ratio of DIST_GSL; history identical across scenarios
    checks = Counter()
    for (kind, sc, t, mode, y), (x, v) in values.items():
        if sc == "BAU":
            ok = abs(v - cells[t][1]) <= 1e-9 and abs(x - cells[t][0]) <= 1e-9
            checks[(kind, "BAU equals the workbook cell", "pass" if ok else "fail")] += 1
        elif t == "DIST_GSL":
            exact = abs(v / x - cells[t][1] / cells[t][0]) <= 1e-6
            # the compile writes the scenario values with FILE_DIGITS decimals: pass when one unrounded scenario
            # factor f gives both the old value (old cell x f) and the new value (new cell x f) after that rounding
            h = 0.5 * 10 ** -FILE_DIGITS
            lo = max((x - h) / cells[t][0], (v - h) / cells[t][1])
            hi = min((x + h) / cells[t][0], (v + h) / cells[t][1])
            ok = exact or lo <= hi
            what = "ratio new/old equals cell ratio" if exact else \
                f"ratio new/old equals cell ratio within the {FILE_DIGITS}-decimal rounding of the file"
            checks[(kind, f"{sc} DIST_GSL {what}", "pass" if ok else "fail")] += 1
        else:
            ok = abs(v - cells[t][1]) <= 1e-9
            checks[(kind, f"{sc} {t} equals the workbook cell", "pass" if ok else "fail")] += 1
        if int(y) <= last:
            bau = values.get((kind, "BAU", t, mode, y))
            ok = bau is not None and abs(bau[1] - v) <= 1e-9
            checks[(kind, "history equal to BAU", "pass" if ok else "fail")] += 1
    for (kind, what, res), n in sorted(checks.items()):
        out.append(dict(file=f"({kind} files)", result=res, detail=f"{what}: {n} cells"))
    for name, rows in (("step1_gate.csv", out), ("step1_gate_cells.csv", cell_rows)):
        with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(Counter(o["result"] for o in out))
    for o in out:
        if o["result"] not in ("identical bytes",):
            print(o)


if __name__ == "__main__":
    main()
