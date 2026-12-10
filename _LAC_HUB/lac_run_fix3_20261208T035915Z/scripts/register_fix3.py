"""Rows of the job's scenario_difference_register.csv for the cells R5 finds without a row after rule A: a technology
that gains a key where its scenario now differs from BAU. Read from the R5 FAIL rows of a gates folder:
  maximum or minimum capacity investment up to scenario_start_year: rule 8 (stage3_apply.py --hold-base-builds holds
      the solved BAU builds, which now include builds the rule A limits ask for)
  any other parameter after scenario_start_year: the policy measure and source of the register rows of the same model,
      parameter and scenario (the Stage 3 controller from the published targets), because BAU moved under rule A while
      the policy row stayed
Rows already in the job register for the same model, parameter, scenario, technology and years are replaced; other rows
stay (stage4_register_fix.py writes the Stage 4 rows into the same file; run this after it).
Usage: python -I register_fix3.py <gates folder> [<gates folder> ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import sys

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402

FIELDS = ["model", "parameter", "scenario", "technology", "fuel", "emission", "year_group", "cells", "first_year",
          "last_year", "example_year", "bau_value", "policy_value", "policy_measure", "source"]
S = int(LT.controller("scenario_start_year"))
LAST = int(LT.controller("history_end_year"))
PATH = {r["model"]: r["path"] for r in csv.DictReader(open(ROOT / "config/gates/models.csv", encoding="utf-8"))}
RULE8 = ("rule 8 (stage4_apply.hold_base): the solved BAU new capacity held through scenario_start_year, maximum and "
         "minimum investment (decision F1 of 7 December 2026)")
others = {}
for f in sorted((ROOT / "_LAC_HUB").glob("*/scenario_difference_register.csv")):
    if f.parent == JOB:
        continue
    for r in csv.DictReader(open(f, encoding="utf-8")):
        others.setdefault((r["model"], r["parameter"], r["scenario"]), (r["policy_measure"], r["source"]))
new = []
for g in sys.argv[1:]:
    for r in csv.DictReader(open(ROOT / g / "gate_results.csv" if not g[1:3] == ":/" else g + "/gate_results.csv",
                                 encoding="utf-8")):
        if r["check"] != "R5" or r["class"] != "FAIL":
            continue
        m = re.search(r"\((\d+) cells, (\d{4})(?:-(\d{4}))?", r["message"])
        if not m:
            continue
        cells, fy, ly = int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
        v = re.match(r"\S+ (\S+) vs \S+ (\S+)", r["values"])
        path = PATH[r["model"]]
        if r["parameter"] in ("TotalAnnualMaxCapacityInvestment", "TotalAnnualMinCapacityInvestment") and ly <= S:
            measure, src = RULE8, "stage3_apply.py --hold-base-builds on BAU"
        else:
            measure, src = others.get((path, r["parameter"], r["scenario"]), ("", ""))
            if not measure:
                print("no measure for", r["model"], r["parameter"], r["scenario"], r["technology"])
                continue
        new.append(dict(model=path, parameter=r["parameter"], scenario=r["scenario"], technology=r["technology"],
                        fuel=r["fuel"], emission=r["emission"], year_group="history" if ly <= LAST else "projection",
                        cells=cells, first_year=fy, last_year=ly, example_year=r["year"],
                        bau_value=v.group(1) if v else "", policy_value=v.group(2) if v else "",
                        policy_measure=measure, source=src))
out = JOB / "scenario_difference_register.csv"
old = list(csv.DictReader(open(out, encoding="utf-8"))) if out.exists() else []
key = lambda r: (r["model"], r["parameter"], r["scenario"], r["technology"], str(r["first_year"]), str(r["last_year"]))  # noqa: E731
nk = {key(r) for r in new}
rows = [r for r in old if key(r) not in nk] + new
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("register rows added", len(new), "total", len(rows))
