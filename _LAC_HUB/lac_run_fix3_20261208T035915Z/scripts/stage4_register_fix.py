"""LAC_RUN_FIX: rows of the job's scenario_difference_register.csv for the Stage 4 files of this run: every key in
which a Stage 4 file differs from the file it starts from (OPT from BAU, LTSOPT from LTS, <scenario>_<case> from the
scenario), grouped by parameter, technology, fuel and emission, with the rule behind it (from the classification
tables stage4_apply.py writes with --classes-out). R5 of the suite (--stage4) then proves that each file differs only
where its rule says. LAC_RUN_FIX2: also the NDC and LTS FINAL files against BAU on the build limits of rule 8 up to the
start year (stage3_apply.py --hold-base-builds), and rule 8 named on the build limit keys up to the start year of
every Stage 4 file. Usage: python -I stage4_register_fix.py <opt classes csv> <ltsopt classes csv>"""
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
from stage4_checks import diff, load  # noqa: E402

FIELDS = ["model", "parameter", "scenario", "technology", "fuel", "emission", "year_group", "cells", "first_year",
          "last_year", "example_year", "bau_value", "policy_value", "policy_measure", "source"]
classes = {}
for name, f in (("OPT", sys.argv[1]), ("LTSOPT", sys.argv[2])):
    for r in csv.DictReader(open(f, encoding="utf-8")):
        classes[(name, r["model"], r["parameter"], r["key"])] = r["rule"]
MEASURE = {
    "OPT": "OPT rule {rule} (config/scenarios/opt_limit_classes.csv; gradual release after scenario_start_year, "
           "decisions D2 to D4 of 6 December 2026)",
    "LTSOPT": "LTSOPT from LTS by the OPT rules, rule {rule} (config/scenarios/opt_limit_classes.csv; decision D3 of 6 "
              "December 2026); AnnualEmissionLimit: the solved LTS emissions after scenario_start_year",
    "fuel_high": "fuel prices high: WEO 2025 Current Policies path of the benchmark, central ratio kept, after "
                 "scenario_start_year (inputs/scenarios/fuel_prices_cases.csv)",
    "fuel_low": "fuel prices low: WEO 2025 Net Zero Emissions by 2050 path of the benchmark, central ratio kept, after "
                "scenario_start_year (inputs/scenarios/fuel_prices_cases.csv)",
    "dry_hydro": "dry hydro year after scenario_start_year: hydro capacity factor and limits times the country factor, "
                 "fossil upper limits released (inputs/scenarios/dry_hydro_factors.csv)",
}
HOLD = set(S4.HOLD_BUILD)
S = S4.start_year()
RULE8 = ("rule 8 (stage4_apply.hold_base): the solved BAU new capacity held through scenario_start_year, maximum "
         "and minimum investment (decision F1 of 7 December 2026)")
cases = list(dict.fromkeys(r["case"] for r in S4._csv(ROOT / "config" / "scenarios" / "stage4_cases.csv")))
rows = []
for m in S4.models(ROOT):
    pairs = [("OPT", LT.scenario("base")), ("LTSOPT", LT.scenario("lts"))] + \
            [(f"{s}_{c}", s) for s in LT.scenarios() + ["OPT"] for c in cases]
    if m.get("stage3") == "yes":
        pairs += [(LT.scenario("ndc"), LT.scenario("base")), (LT.scenario("lts"), LT.scenario("base"))]
    for name, src in pairs:
        held_only = name in (LT.scenario("ndc"), LT.scenario("lts"))
        f = S4.out_path(ROOT, m, name) if not held_only else S4.data_path(ROOT, m, name)
        fs = S4.data_path(ROOT, m, src) if src != "OPT" else S4.out_path(ROOT, m, src)
        if not f.exists() or not fs.exists():
            continue
        a, dims = load(m, fs)
        b, _ = load(m, f)
        grp = defaultdict(list)
        for p, k, va, vb in diff(a, b, dims):
            parts = dict(zip(dims[p], k))
            r8 = p in HOLD and "YEAR" in parts and int(parts["YEAR"]) <= S
            if held_only and not r8:
                continue
            rule = classes.get((name, m["model"], p, "|".join(k)), "") if name in ("OPT", "LTSOPT") else ""
            if r8:
                rule = "R8"
            grp[(p, parts.get("TECHNOLOGY", ""), parts.get("FUEL", ""), parts.get("EMISSION", ""), rule)].append(
                (int(parts["YEAR"]) if "YEAR" in parts else 0, va, vb))
        case = next((c for c in cases if name.endswith("_" + c)), name)
        for (p, t, fu, e, rule), items in sorted(grp.items()):
            items.sort()
            ys = [i[0] for i in items]
            rows.append(dict(model=m["path"], parameter=p, scenario=name, technology=t, fuel=fu, emission=e,
                             year_group="projection", cells=len(items), first_year=min(ys), last_year=max(ys),
                             example_year=items[0][0], bau_value=items[0][1], policy_value=items[0][2],
                             policy_measure=RULE8 if rule == "R8" else
                             MEASURE.get(case, case).format(rule=rule or "OPT8 or emission limit"),
                             source=(f"stage3_apply.py --hold-base-builds on {src}" if held_only
                                     else f"stage4_apply.py on {src}")))
reg = JOB / "scenario_difference_register.csv"
keep = []  # the rows of the base scenarios (base_register.py) stay
if reg.exists():
    keep = [r for r in csv.DictReader(open(reg, encoding="utf-8")) if not r["source"].startswith(("stage4_apply", "stage3_apply"))]
with open(reg, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(keep + rows)
print(len(rows), "rows")
