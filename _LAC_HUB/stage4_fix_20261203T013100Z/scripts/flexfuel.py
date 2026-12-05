"""Step 1.5: years and scenarios in which TRAUTFlex_Fuel and TRMOTFlex_Fuel are above 0 in the GUA_ENERGY FINAL files
(ResidualCapacity, TotalAnnualMaxCapacity, TotalTechnologyAnnualActivityLowerLimit and UpperLimit, and
TotalAnnualMinCapacity). Writes flexfuel_years.csv. Usage: python -I flexfuel.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

from keydiff import read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import stage4_apply as S4  # noqa: E402

TECHS = ("TRAUTFlex_Fuel", "TRMOTFlex_Fuel")
PARAMS = ("ResidualCapacity", "TotalAnnualMinCapacity", "TotalAnnualMaxCapacity",
          "TotalTechnologyAnnualActivityLowerLimit", "TotalTechnologyAnnualActivityUpperLimit")


def years_span(ys):
    if not ys:
        return "none"
    ys = sorted(int(y) for y in ys)
    out, a, b = [], ys[0], ys[0]
    for y in ys[1:]:
        if y == b + 1:
            b = y
        else:
            out.append(f"{a}-{b}" if a != b else str(a))
            a = b = y
    out.append(f"{a}-{b}" if a != b else str(a))
    return ", ".join(out)


m = next(x for x in S4.models(ROOT) if x["model"] == "GUA_ENERGY")
rows = []
for sc in ("BAU", "NDC", "LTS"):
    d = read(S4.data_path(ROOT, m, sc), m["path"])
    r0 = d.sets["REGION"][0]
    for t in TECHS:
        for p in PARAMS:
            par = d.params.get(p)
            if par is None:
                continue
            ys = [y for y in d.sets["YEAR"] if (par.values.get((r0, t, y), par.default) or 0) > 0
                  and par.values.get((r0, t, y), par.default) < 1e9]
            rows.append(dict(scenario=sc, technology=t, parameter=p, years_above_0=years_span(ys)))
with open(JOB / "flexfuel_years.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)
