"""Steps 3.5 and 3.6 (report only, nothing is changed).

build_rate_headroom.csv: per country and year after history_end_year, the largest electricity output the power plants
can give in the OPT file: per plant, capacity = min(TotalAnnualMaxCapacity, ResidualCapacity + the sum of the
TotalAnnualMaxCapacityInvestment of the years after history_end_year within its operational life), output = capacity x
CapacityToActivityUnit x sum over time slices of CapacityFactor x YearSplit x AvailabilityFactor, then at most the
plant's activity upper limit in the OPT file (the limits rule 5 keeps, and the released ones at the no-limit value); a
plant whose output reaches no_limit_at_or_above is unbounded; a plant with no OutputActivityRatio above 0 gives 0
(skipped); shortfall_of_bounded_plants_pj shows the lower limits above what the bounded plants alone can give. Beside it the sum of the power plant activity lower limits
of the BAU FINAL file of that year. A year where the first is below the second is a finding (gap). Also
build_rate_min_capacity.csv: every technology and year where TotalAnnualMinCapacity of the BAU FINAL file is above
residual capacity plus the cumulative build limit.

pace_against_pathways.csv: for BAU, NDC and LTS of each country, per plant group of the build rate table and year after
history_end_year: the capacity the group needs to produce the sum of its activity lower limits in the FINAL file
(lower limit / (CapacityFactor weighted by YearSplit x AvailabilityFactor x CapacityToActivityUnit), per plant), its
increase from the year before, the fall of the group's residual capacity, the build needed (increase plus fall, when
above 0) and the group's record limit; above_record = yes where the build needed is above the record.
Usage: python -I headroom_pace.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402
from gates import config as C  # noqa: E402
from gates import gmpl  # noqa: E402
from gates.view import View  # noqa: E402

LAST = int(LT.controller("history_end_year"))
THR = C.thresholds(ROOT)
NOLIM = float(THR["no_limit_at_or_above"])
PRE = tuple(LT.techs("power_plant_prefix"))


def view(m, path):
    d = gmpl.read_data(str(path), gmpl.model_dims(str(ROOT / m["path"] / "OSeMOSYS_Model.txt")))
    return View(d, d.sets["REGION"][0], THR)


def per_unit(v, t, y):
    af = v.val("AvailabilityFactor", t, y)
    af = 1.0 if af is None else af
    return (v.val("CapacityToActivityUnit", t) or 0.0) * v.cfys(t, y) * min(max(af, 0.0), 1.0)


def capacity_reach(v, t, y):
    """min(maximum capacity, residual + allowed builds after history_end_year within the operational life);
    None when unbounded."""
    res = v.val("ResidualCapacity", t, y) or 0.0
    ol = v.val("OperationalLife", t) or 0.0
    inv = 0.0
    for yy in v.years:
        if LAST < int(yy) <= int(y) and int(y) - int(yy) < ol:
            x = v.val("TotalAnnualMaxCapacityInvestment", t, yy)
            if x is None or x >= NOLIM:
                inv = None
                break
            inv += x
    mx = v.val("TotalAnnualMaxCapacity", t, y)
    reach = None if inv is None else res + inv
    if mx is not None and mx < NOLIM:
        reach = mx if reach is None else min(reach, mx)
    return reach, res, inv


def groups_of(country):
    out = {}
    for r in csv.DictReader(open(ROOT / "config" / "scenarios" / "rules" / "build_rate_limits.csv", encoding="utf-8")):
        if r["country"] != country:
            continue
        lim = float(r["largest_addition_mw"]) / float(LT.controller("capacity_mw_per_gw", "1")) \
            if str(r["largest_addition_mw"]).strip() else None
        out[r["technology_group"]] = (r["technologies"].split("|"), lim)
    return out


def main():
    head, minc, pace = [], [], []
    for m in S4.models(ROOT):
        if m["kind"] != "energy":
            continue
        c = m["country"]
        vo = view(m, S4.out_path(ROOT, m, "OPT"))
        vb = view(m, S4.data_path(ROOT, m, "BAU"))
        oar = vo.d.params.get("OutputActivityRatio")
        makes = {k[1] for k, x in (oar.values.items() if oar else []) if x > 0}
        plants = [t for t in vo.techs if t.upper().startswith(PRE) and t in makes]  # a plant with no output gives 0
        for y in [y for y in vo.years if int(y) > LAST]:
            tot, unb, lows = 0.0, [], 0.0
            for t in plants:
                reach, res, inv = capacity_reach(vo, t, y)
                up = vo.val("TotalTechnologyAnnualActivityUpperLimit", t, y)
                cap_out = None if reach is None else reach * per_unit(vo, t, y)
                out = cap_out
                if up is not None and up < NOLIM:
                    out = up if out is None else min(out, up)
                if out is None or out >= NOLIM:
                    unb.append(t)
                else:
                    tot += out
                lows += vb.val("TotalTechnologyAnnualActivityLowerLimit", t, y) or 0.0
                mn = vb.val("TotalAnnualMinCapacity", t, y) or 0.0
                if reach is not None and mn > reach + 1e-9:
                    minc.append(dict(country=c, model=m["model"], technology=t, year=y, min_capacity_bau_final=mn,
                                     residual=res, cumulative_build_limit=inv, reach=round(reach, 6)))
            gap = "" if unb or tot >= lows - 1e-9 else round(lows - tot, 4)
            head.append(dict(country=c, model=m["model"], year=y, largest_output_bounded_pj=round(tot, 4),
                             unbounded_plants="|".join(unb), sum_lower_limits_bau_final_pj=round(lows, 4),
                             gap_pj=gap, finding="yes" if gap != "" else "",
                             shortfall_of_bounded_plants_pj=round(max(0.0, lows - tot), 4)))
        grp = groups_of(c)
        for sc in ("BAU", "NDC", "LTS"):
            v = view(m, S4.data_path(ROOT, m, sc))
            years = [y for y in v.years if int(y) >= LAST]
            for g, (techs, lim) in grp.items():
                need, res = {}, {}
                for y in years:
                    n = r = 0.0
                    for t in techs:
                        if t not in v.techs:
                            continue
                        lo = v.val("TotalTechnologyAnnualActivityLowerLimit", t, y) or 0.0
                        pu = per_unit(v, t, y)
                        if lo > 0 and pu > 0:
                            n += lo / pu
                        r += v.val("ResidualCapacity", t, y) or 0.0
                    need[y], res[y] = n, r
                for i, y in enumerate(years[1:], 1):
                    p = years[i - 1]
                    inc = need[y] - need[p]
                    fall = max(0.0, res[p] - res[y])
                    build = max(0.0, inc + fall) if inc > 0 else 0.0
                    pace.append(dict(country=c, model=m["model"], scenario=sc, group=g, year=y,
                                     capacity_needed_gw=round(need[y], 6), increase_gw=round(inc, 6),
                                     residual_fall_gw=round(fall, 6), build_needed_gw=round(build, 6),
                                     record_limit_gw="" if lim is None else round(lim, 6),
                                     above_record="yes" if lim is not None and build > lim + 1e-9 else ""))
    for name, rows in (("build_rate_headroom.csv", head), ("build_rate_min_capacity.csv", minc),
                       ("pace_against_pathways.csv", pace)):
        with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["none"], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print("headroom rows", len(head), "gaps", sum(1 for r in head if r["finding"]))
    print("min capacity findings", len(minc))
    print("pace rows", len(pace), "above record", sum(1 for r in pace if r["above_record"]))


if __name__ == "__main__":
    main()
