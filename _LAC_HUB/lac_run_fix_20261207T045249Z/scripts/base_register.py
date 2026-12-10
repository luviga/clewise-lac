"""LAC_RUN_FIX: rows of the job's scenario_difference_register.csv for the NDC and LTS cells that differ from BAU only
since this job's start-year rule (step 2.3): a measure line that now starts at scenario_start_year from the BAU value of
that year reaches values in the years up to its next published value that the earlier lines did not, so cells that
were equal to BAU (no register row) now differ by little. The rows are taken from the R5 findings of a suite run (the
cells R5 finds without a row), with the measure named. Usage: python -I base_register.py <gate_results.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import sys

ROOT, JOB = M.ROOT, M.JOB
FIELDS = ["model", "parameter", "scenario", "technology", "fuel", "emission", "year_group", "cells", "first_year",
          "last_year", "example_year", "bau_value", "policy_value", "policy_measure", "source"]
paths = {r["model"]: r["path"] for r in csv.DictReader(open(ROOT / "config" / "gates" / "models.csv", encoding="utf-8"))}
rows = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
    if r["check"] != "R5" or r["class"] != "FAIL":
        continue
    m = re.search(r"\((\d+) cells, (\d{4})(?:-(\d{4}))?", r["message"])
    v = re.match(r"\S+ (\S+) vs \S+ (\S+)", r["values"])
    rows.append(dict(model=paths[r["model"]], parameter=r["parameter"], scenario=r["scenario"],
                     technology=r.get("technology", ""), fuel=r.get("fuel", ""), emission=r.get("emission", ""),
                     year_group="projection", cells=m.group(1), first_year=m.group(2),
                     last_year=m.group(3) or m.group(2), example_year=m.group(2),
                     bau_value=v.group(1) if v else "", policy_value=v.group(2) if v else "",
                     policy_measure="measure line of the scenario workbook (vehicle adoption or mode shift) that starts "
                                    "at scenario_start_year from the BAU value of that year and runs to the next "
                                    "published or configured value (decision D1 of 6 December 2026)",
                     source="B1 runner rule lac_tables.policy_start_year and apply_start_year_rule (LAC_RUN_FIX)"))
out = JOB / "scenario_difference_register.csv"
keep = []
if out.exists():
    keep = [r for r in csv.DictReader(open(out, encoding="utf-8")) if r["source"].startswith("stage4_apply")]
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows + keep)
print(len(rows), "base rows,", len(keep), "Stage 4 rows kept")
