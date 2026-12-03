"""Rows of the job's scenario_difference_register.csv for the Stage 4 files: every key in which a Stage 4 file
differs from the file it starts from (OPT from BAU, LTSOPT from OPT, <scenario>_<case> from the scenario), grouped by
parameter, technology, fuel and emission, with the rule behind it. R5 of the suite (--stage4) then proves that each
file differs only where its rule says. Usage: python -I stage4_register.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import stage4_apply as S4  # noqa: E402
from stage4_checks import diff, load  # noqa: E402

FIELDS = ["model", "parameter", "scenario", "technology", "fuel", "emission", "year_group", "cells", "first_year",
          "last_year", "example_year", "bau_value", "policy_value", "policy_measure", "source"]
classes = {}
for r in csv.DictReader(open(JOB / "opt_classes.csv", encoding="utf-8")):
    classes[(r["model"], r["parameter"], r["key"])] = r["rule"]
MEASURE = {
    "OPT": "OPT: Stage 4 rule {rule} of config/scenarios/opt_limit_classes.csv after history_end_year (a scenario pin "
           "released, a plant the compiled BAU holds at capacity 0 kept at 0 (OPT2), or a build limit of the record "
           "(OPT7))",
    "fuel_high": "fuel prices high: WEO 2025 Current Policies path of the benchmark, central ratio kept "
                 "(inputs/scenarios/fuel_prices_cases.csv)",
    "fuel_low": "fuel prices low: WEO 2025 Net Zero Emissions by 2050 path of the benchmark, central ratio kept "
                "(inputs/scenarios/fuel_prices_cases.csv)",
    "dry_hydro": "dry hydro year: hydro capacity factor and hydro activity limits times the country factor, fossil "
                 "activity upper limits released (inputs/scenarios/dry_hydro_factors.csv; config/scenarios/"
                 "stage4_cases.csv)",
}
cases = list(dict.fromkeys(r["case"] for r in S4._csv(ROOT / "config" / "scenarios" / "stage4_cases.csv")))
rows = []
for m in S4.models(ROOT):
    pairs = [("OPT", "BAU"), ("LTSOPT", "OPT")] + [(f"{s}_{c}", s) for s in ("BAU", "NDC", "LTS", "OPT", "LTSOPT")
                                                   for c in cases]
    for name, src in pairs:
        f, fs = S4.out_path(ROOT, m, name), S4.data_path(ROOT, m, src)
        if not f.exists() or not fs.exists():
            continue
        a, dims = load(m, fs)
        b, _ = load(m, f)
        grp = defaultdict(list)
        for p, k, va, vb in diff(a, b, dims):
            sets = dims[p]
            parts = dict(zip(sets, k))
            rule = classes.get((m["model"], p, "|".join(k)), "") if name == "OPT" else ""
            grp[(p, parts.get("TECHNOLOGY", ""), parts.get("FUEL", ""), parts.get("EMISSION", ""), rule)].append(
                (int(parts["YEAR"]) if "YEAR" in parts else 0, va, vb))
        case = next((c for c in cases if name.endswith("_" + c)), name)
        for (p, t, fu, e, rule), items in sorted(grp.items()):
            items.sort()
            ys = [i[0] for i in items]
            rows.append(dict(model=m["path"], parameter=p, scenario=name, technology=t, fuel=fu, emission=e,
                             year_group="projection", cells=len(items), first_year=min(ys), last_year=max(ys),
                             example_year=items[0][0], bau_value=items[0][1], policy_value=items[0][2],
                             policy_measure=MEASURE.get(case, case).format(rule=rule),
                             source=f"stage4_apply.py on {src}"))
with open(JOB / "scenario_difference_register.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows")
