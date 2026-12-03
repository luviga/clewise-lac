"""Step 2 tables from the OPT run (stage4_apply.py opt --classes-out opt_classes.csv --sets-out opt_sets.csv):

  opt_zero_capacity.csv        rule 2: model, technology, TotalAnnualMaxCapacity after history_end_year in the compiled
                               BAU, in the BAU FINAL file and in OPT (one value, or lowest to highest);
  opt_no_cost.csv              rule 3: model, technology, lowest CapitalCost after history_end_year or absent, keys kept;
  opt_transport_structure.csv  rule 6: model, technology, demand fuel, keys kept (rule 6a and rule 6b);
  opt_build_limits.csv         rule 7: model, technology, group, year, record limit, committed build, value written,
                               guard applied.
Usage: python -I opt_tables.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict

from keydiff import read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

LAST = int(LT.controller("history_end_year"))


def write(name, rows, fields):
    with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def span(d, p, t):
    par = d.params.get(p)
    if par is None:
        return "parameter absent"
    r = d.sets["REGION"][0]
    vals = [par.values.get((r, t, y), par.default) for y in d.sets["YEAR"] if int(y) > LAST]
    lo, hi = min(vals), max(vals)
    return f"{lo:g}" if lo == hi else f"{lo:g} to {hi:g}"


def main():
    classes = list(csv.DictReader(open(JOB / "opt_classes.csv", encoding="utf-8")))
    sets = defaultdict(lambda: defaultdict(dict))
    for r in csv.DictReader(open(JOB / "opt_sets.csv", encoding="utf-8")):
        sets[r["model"]][r["rule"]][r["technology"]] = dict(x.split("=", 1) for x in r["details"].split(";") if x)
    kept = Counter((r["model"], r["rule"], r["technology"]) for r in classes if r["cls"] == "kept")
    groups = {}
    for r in csv.DictReader(open(ROOT / "config" / "scenarios" / "rules" / "build_rate_limits.csv", encoding="utf-8")):
        for t in r["technologies"].split("|"):
            groups[(r["country"], t)] = r["technology_group"]
    zero, nocost, trans, build = [], [], [], []
    for m in S4.models(ROOT):
        mod = m["model"]
        if sets[mod]["OPT2"]:
            c0 = read(S4.compiled_base_path(ROOT, m), m["path"])
            bf = read(S4.data_path(ROOT, m, "BAU"), m["path"])
            op = read(S4.out_path(ROOT, m, "OPT"), m["path"])
            for t in sorted(sets[mod]["OPT2"]):
                zero.append(dict(model=mod, technology=t,
                                 compiled_bau=span(c0, "TotalAnnualMaxCapacity", t),
                                 bau_final=span(bf, "TotalAnnualMaxCapacity", t),
                                 opt=span(op, "TotalAnnualMaxCapacity", t)))
        for t, det in sorted(sets[mod]["OPT3"].items()):
            nocost.append(dict(model=mod, technology=t, lowest_capital_cost_after_history=det["lowest_capital_cost"],
                               keys_kept=kept[(mod, "OPT3", t)]))
        for t, det in sorted(sets[mod]["OPT6a"].items()):
            trans.append(dict(model=mod, rule="OPT6a", technology=t, demand_fuel=det["demand_fuel"],
                              keys_kept=kept[(mod, "OPT6a", t)]))
        for (mm, rule, t), n in sorted(kept.items()):
            if mm == mod and rule == "OPT6b":
                trans.append(dict(model=mod, rule="OPT6b", technology=t, demand_fuel="(every technology of the model)",
                                  keys_kept=n))
        rows7 = [r for r in classes if r["model"] == mod and r["rule"] == "OPT7"]
        if rows7:
            bf = read(S4.data_path(ROOT, m, "BAU"), m["path"])
            mi = bf.params.get("TotalAnnualMinCapacityInvestment")
            for r in rows7:
                k = tuple(r["key"].split("|"))
                t = r["technology"]
                build.append(dict(model=mod, technology=t, group=groups.get((m["country"], t), ""), year=r["year"],
                                  record_limit_gw=round(float(sets[mod]["OPT7"][t]["limit_gw"]), 6),
                                  committed_build_gw=mi.values.get(k, mi.default) if mi is not None else "",
                                  value_written_gw=round(float(r["opt_value"]), 6), guard=r["guard"] or "none"))
    write("opt_zero_capacity.csv", zero, ["model", "technology", "compiled_bau", "bau_final", "opt"])
    write("opt_no_cost.csv", nocost, ["model", "technology", "lowest_capital_cost_after_history", "keys_kept"])
    write("opt_transport_structure.csv", trans, ["model", "rule", "technology", "demand_fuel", "keys_kept"])
    write("opt_build_limits.csv", build, ["model", "technology", "group", "year", "record_limit_gw",
                                          "committed_build_gw", "value_written_gw", "guard"])
    print("guards", Counter(r["guard"] for r in build))


if __name__ == "__main__":
    main()
