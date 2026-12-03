"""Step 2: config/scenarios/opt_limit_classes.csv with the OPT rules of 1 and 2 December 2026 as rows. Adds the columns
selection (pattern or computed) and computed_set (the computation of a computed row), and the class kept. The new
rows go after the rows of residual capacity, hydrogen and committed builds and ahead of R04 to R10, so the first
matching row still decides. Usage: python -I write_opt_classes_table.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

F = M.ROOT / "config" / "scenarios" / "opt_limit_classes.csv"
FIELDS = ["model", "parameter", "technology_pattern", "class", "release_to", "rule_id", "selection", "computed_set",
          "basis"]
NEW = [
    dict(model="JAM_TRANSPORT", parameter="all", technology_pattern=".*", **{"class": "kept"}, release_to="",
         rule_id="OPT6b", selection="pattern", computed_set="",
         basis="OPT rule 6, transport structure: every limit of JAM_TRANSPORT stays as in BAU (its electricity supply "
               "has no cost and its result does not feed JAM_ENERGY)"),
    dict(model="all", parameter="TotalAnnualMaxCapacity", technology_pattern="group:power_plant_prefix",
         **{"class": "physical"}, release_to="compiled_base", rule_id="OPT2", selection="computed",
         computed_set="zero_in_compiled_base",
         basis="OPT rule 2, menu of power plants: a power plant (group power_plant_prefix) whose TotalAnnualMaxCapacity "
               "is 0 in every year after history_end_year in the compiled BAU data file (Executables BAU_0, the file "
               "before Stage 3) keeps 0 in those years; computed every run from that file and parameter"),
    dict(model="all", parameter="all", technology_pattern="rule:R09", **{"class": "kept"}, release_to="",
         rule_id="OPT6a", selection="computed", computed_set="output_fuel_has_demand",
         basis="OPT rule 6, transport structure: a technology with R09 keys whose output fuel carries a demand "
               "(SpecifiedAnnualDemand or AccumulatedAnnualDemand above 0 in the compiled BAU data file) is a "
               "vehicle class or mode technology and keeps every limit as in BAU, so OPT never moves travel between "
               "classes or modes; computed every run from the OutputActivityRatio of the BAU FINAL data file and "
               "those two parameters"),
    dict(model="all", parameter="all", technology_pattern="group:power_plant_prefix+rule:R09", **{"class": "kept"},
         release_to="", rule_id="OPT3", selection="computed", computed_set="capital_cost_at_or_below_placeholder",
         basis="OPT rule 3, cost: a power plant (group power_plant_prefix) or vehicle type (a technology with R09 "
               "keys that is not a class or mode technology of OPT6a) whose CapitalCost is absent or at or below "
               "placeholder_cost_at_or_below (config/gates thresholds table) in any year after history_end_year "
               "keeps every limit of the BAU FINAL data file; computed every run from the CapitalCost of that file"),
    dict(model="all", parameter="TotalAnnualMaxCapacityInvestment", technology_pattern="group:power_plant_prefix",
         **{"class": "physical"}, release_to="build_rate_limit", rule_id="OPT7", selection="computed",
         computed_set="build_rate_table",
         basis="OPT rule 7, pace: a power plant named in a row of the build rate table of its country "
               "(config/scenarios/rules, largest single-year addition 2000 to 2024) that holds a value gets that "
               "value in GW as TotalAnnualMaxCapacityInvestment in every year after history_end_year; where the BAU "
               "FINAL data file commits a larger build (TotalAnnualMinCapacityInvestment) the limit is that build, "
               "and a smaller TotalAnnualMaxCapacityInvestment of the file stays"),
]


def main():
    rows = list(csv.DictReader(open(F, encoding="utf-8", newline="")))
    rows = [r for r in rows if not r["rule_id"].startswith("OPT")]
    for r in rows:
        r["selection"], r["computed_set"] = "pattern", ""
    at = next(i for i, r in enumerate(rows) if r["rule_id"] == "R04")
    rows[at:at] = NEW
    with open(F, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
