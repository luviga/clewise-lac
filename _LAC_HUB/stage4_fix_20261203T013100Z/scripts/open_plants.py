"""Step 3.3: every power plant (group power_plant_prefix) open in the OPT file (TotalAnnualMaxCapacity and the activity
upper limit not 0 in every year after history_end_year, and an OutputActivityRatio above 0), with the build rate
groups of its country that hold it. Writes open_plants_groups.csv (country, model, technology, groups, count, note).
Usage: python -I open_plants.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

from keydiff import read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

LAST = int(LT.controller("history_end_year"))
PRE = tuple(LT.techs("power_plant_prefix"))
groups = defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(open(ROOT / "config" / "scenarios" / "rules" / "build_rate_limits.csv", encoding="utf-8")):
    for t in r["technologies"].split("|"):
        groups[r["country"]][t].append(r["technology_group"])
rows = []
for m in S4.models(ROOT):
    if m["kind"] != "energy":
        continue
    d = read(S4.out_path(ROOT, m, "OPT"), m["path"])
    r0, years = d.sets["REGION"][0], [y for y in d.sets["YEAR"] if int(y) > LAST]
    oar = d.params["OutputActivityRatio"]
    outs = {k[1] for k, v in oar.values.items() if v > 0}
    for t in d.sets["TECHNOLOGY"]:
        if not t.upper().startswith(PRE):
            continue

        def all0(p):
            par = d.params.get(p)
            return par is not None and all(par.values.get((r0, t, y), par.default) == 0 for y in years)
        closed = all0("TotalAnnualMaxCapacity") or all0("TotalTechnologyAnnualActivityUpperLimit") or t not in outs
        if closed:
            continue
        g = groups[m["country"]].get(t, [])
        rows.append(dict(country=m["country"], model=m["model"], technology=t, groups="|".join(g), count=len(g),
                         note="" if len(g) == 1 else ("in no group" if not g else "in more than one group")))
with open(JOB / "open_plants_groups.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r["country"], r["technology"], r["groups"] or "-", r["note"])
