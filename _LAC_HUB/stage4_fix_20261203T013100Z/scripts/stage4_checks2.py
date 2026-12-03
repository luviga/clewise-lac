"""Gates of step 6 on the Stage 4 data files (no solve), by parsed values (keydiff, the suite's parser):

  opt       OPT against the BAU FINAL file of the same model (JAM_TRANSPORT: its compiled BAU), key by key: history keys
            identical; the keys that differ are exactly the released pin keys, the rule 2 capacities and the rule 7
            build limits of opt_classes.csv (stage4_apply.py opt --classes-out) whose value changes; JAM_TRANSPORT
            differs in 0 keys; the class and mode technologies (OPT6a) and the technologies of opt_no_cost.csv (OPT3)
            differ in 0 keys apart from their rule 2 capacity; every EmissionsPenalty 0. Writes opt_gates.csv.
  ltsopt    LTSOPT differs from OPT only in AnnualEmissionLimit keys (placeholders on every energy_cap label and year
            after history_end_year); EmissionsPenalty 0. Writes ltsopt_gates.csv.
  cases     each case file against its base: fuel cases only VariableCost cells of the value table; dry hydro only
            hydro CapacityFactor, hydro activity limits and fossil activity upper limits after history_end_year, and
            exactly the cells of dry_hydro_cells.csv; history identical. Writes case_gates.csv and prints the Costa
            Rica BAU 2030 spot values (dry_hydro_spot.csv).
Usage: python -I stage4_checks2.py <opt|ltsopt|cases>
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

from keydiff import diff, read

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

LAST = int(LT.controller("history_end_year"))


def write(name, rows):
    with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
        fields = list(dict.fromkeys(k for r in rows for k in r)) if rows else ["none"]
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def year_of(dims, name, key):
    sets = dims.get(name, [])
    return int(key[sets.index("YEAR")]) if "YEAR" in sets else None


def penalties(d):
    p = d.params.get("EmissionsPenalty")
    n = sum(1 for v in (p.values.values() if p else []) if v != 0)
    return n + (1 if p is not None and p.default not in (None, 0.0) else 0)


def load(m, path):
    return read(path, m["path"])


def check_opt():
    classes = list(csv.DictReader(open(JOB / "opt_classes.csv", encoding="utf-8")))
    expect, rule_of = defaultdict(set), {}
    for r in classes:
        if abs(float(r["opt_value"]) - float(r["value"])) > 1e-12:
            k = (r["parameter"], tuple(r["key"].split("|")))
            expect[r["model"]].add(k)
            rule_of[(r["model"],) + k] = (r["cls"], r["rule"])
    sets = defaultdict(lambda: defaultdict(set))
    for r in csv.DictReader(open(JOB / "opt_sets.csv", encoding="utf-8")):
        sets[r["model"]][r["rule"]].add(r["technology"])
    out = []
    for m in S4.models(ROOT):
        base, opt = S4.data_path(ROOT, m, "BAU"), S4.out_path(ROOT, m, "OPT")
        a, b = load(m, base), load(m, opt)
        ds = [x for x in diff(a, b) if not x[0].startswith("set:")]
        dims = a.dims
        hist = [x for x in ds if (year_of(dims, x[0], x[1]) or 9999) <= LAST]
        got = {(x[0], x[1]) for x in ds}
        exp = expect[m["model"]]
        kinds = defaultdict(int)
        for k in got & exp:
            c, rule = rule_of[(m["model"],) + k]
            kinds["pin released" if c == "pin" else rule] += 1
        kept = sets[m["model"]]["OPT6a"] | sets[m["model"]]["OPT3"]
        kept_diff = [x for x in ds if len(x[1]) > 1 and x[1][1] in kept
                     and not (x[0] == "TotalAnnualMaxCapacity" and x[1][1] in sets[m["model"]]["OPT2"])]
        cls6 = [x for x in ds if len(x[1]) > 1 and x[1][1] in sets[m["model"]]["OPT6a"]]
        ok = not hist and got == exp and penalties(b) == 0 and not kept_diff and \
            (m["model"] != "JAM_TRANSPORT" or not ds)
        out.append(dict(model=m["model"], keys_differ=len(ds), history_keys_differ=len(hist),
                        expected_keys=len(exp), differ_not_expected=len(got - exp), expected_not_differ=len(exp - got),
                        released_pin_keys=kinds["pin released"], rule2_capacity_keys=kinds["OPT2"],
                        rule7_build_limit_keys=kinds["OPT7"], class_mode_tech_keys_differ=len(cls6),
                        no_cost_tech_keys_differ=len(kept_diff) - len(cls6), penalties_nonzero=penalties(b),
                        result="pass" if ok else "FAIL"))
        print(out[-1], flush=True)
    write("opt_gates.csv", out)


def check_ltsopt():
    out = []
    for m in S4.models(ROOT):
        a, b = load(m, S4.out_path(ROOT, m, "OPT")), load(m, S4.out_path(ROOT, m, "LTSOPT"))
        ds = [x for x in diff(a, b) if not x[0].startswith("set:")]
        other = [x for x in ds if x[0] != "AnnualEmissionLimit"]
        p = b.params.get("AnnualEmissionLimit")
        labels = LT.emissions("energy_cap", m["country"]) if m["kind"] == "energy" else []
        years = [y for y in b.sets["YEAR"] if int(y) > LAST]
        region = b.sets["REGION"][0]
        have = sum(1 for lab in labels for y in years if p and (region, lab, y) in p.values)
        out.append(dict(model=m["model"], labels="|".join(labels), limit_keys=have, expected=len(labels) * len(years),
                        other_keys_differ=len(other), penalties_nonzero=penalties(b),
                        result="pass" if not other and have == len(labels) * len(years) and penalties(b) == 0
                        else "FAIL"))
        print(out[-1], flush=True)
    write("ltsopt_gates.csv", out)


def check_cases():
    fuel = defaultdict(set)
    for r in csv.DictReader(open(ROOT / "inputs" / "scenarios" / "fuel_prices_cases.csv", encoding="utf-8")):
        if r["case"] != "central":
            fuel[(r["model"], r["case"])].add((r["technology"], r["mode"], r["year"]))
    cells = defaultdict(dict)
    for r in csv.DictReader(open(JOB / "dry_hydro_cells.csv", encoding="utf-8")):
        cells[(r["model"], r["scenario"])][(r["parameter"], r["technology"], r["year"])] = float(r["after"])
    out, spot = [], []
    cases = list(dict.fromkeys(r["case"] for r in S4._csv(ROOT / "config" / "scenarios" / "stage4_cases.csv")))
    for m in S4.models(ROOT):
        for sc in ("BAU", "NDC", "LTS"):
            base = S4.data_path(ROOT, m, sc)
            a = load(m, base)
            dims = a.dims
            techs = a.sets.get("TECHNOLOGY", [])
            hyd = set(S4.hydro_techs(techs, m["country"]))
            fos = set(S4.fossil_techs(techs, m["country"]))
            for case in cases:
                f = S4.out_path(ROOT, m, f"{sc}_{case}")
                b = load(m, f)
                ds = [x for x in diff(a, b) if not x[0].startswith("set:")]
                hist = [x for x in ds if (year_of(dims, x[0], x[1]) or 9999) <= LAST]
                row = dict(model=m["model"], scenario=sc, case=case, keys_differ=len(ds), history_keys_differ=len(hist))
                if case.startswith("fuel"):
                    allowed = fuel[(m["model"], case)]
                    bad = [x for x in ds if not (x[0] == "VariableCost" and (x[1][1], x[1][2], x[1][3]) in allowed)]
                else:
                    want = cells.get((m["model"], sc), {})
                    lim = {(x[0], x[1][1], x[1][2]): x[3] for x in ds if x[0] != "CapacityFactor"}
                    bad = [x for x in ds if not (
                        (x[0] == "CapacityFactor" and x[1][1] in hyd and int(x[1][3]) > LAST)
                        or (x[0] in ("TotalTechnologyAnnualActivityLowerLimit",
                                     "TotalTechnologyAnnualActivityUpperLimit") and x[1][1] in hyd
                            and int(x[1][2]) > LAST)
                        or (x[0] == "TotalTechnologyAnnualActivityUpperLimit" and x[1][1] in fos
                            and int(x[1][2]) > LAST))]
                    mism = sum(1 for k, v in want.items() if k not in lim or abs(lim[k] - v) > 1e-9) + \
                        sum(1 for k in lim if k not in want)
                    row.update(hydro_cf_keys=sum(1 for x in ds if x[0] == "CapacityFactor"),
                               hydro_limit_keys=sum(1 for x in ds if x[0] != "CapacityFactor" and x[1][1] in hyd),
                               fossil_upper_keys=sum(1 for x in ds if x[0] != "CapacityFactor" and x[1][1] in fos),
                               cells_table_mismatch=mism)
                    bad = bad + ([("cells", (), mism, 0)] if mism else [])
                    if m["model"] == "CR_ENERGY" and sc == "BAU":
                        for t, p in (("PWRHYDDAM", "TotalTechnologyAnnualActivityLowerLimit"),
                                     ("PWRHYDDAM", "TotalTechnologyAnnualActivityUpperLimit"),
                                     ("PWRHYDROR", "TotalTechnologyAnnualActivityLowerLimit"),
                                     ("PWRDSL", "TotalTechnologyAnnualActivityLowerLimit"),
                                     ("PWRDSL", "TotalTechnologyAnnualActivityUpperLimit"),
                                     ("PWRFOI", "TotalTechnologyAnnualActivityLowerLimit"),
                                     ("PWRFOI", "TotalTechnologyAnnualActivityUpperLimit")):
                            k = (a.sets["REGION"][0], t, "2030")
                            pa, pb = a.params[p], b.params[p]
                            spot.append(dict(model="CR_ENERGY", scenario="BAU", year=2030, technology=t, parameter=p,
                                             before=pa.values.get(k, pa.default), after=pb.values.get(k, pb.default)))
                row.update(keys_outside_case=len(bad), penalties_nonzero=penalties(b),
                           result="pass" if not hist and not bad and penalties(b) == 0 else "FAIL")
                out.append(row)
                print(row, flush=True)
    write("case_gates.csv", out)
    write("dry_hydro_spot.csv", spot)
    for s in spot:
        print(s)


if __name__ == "__main__":
    {"opt": check_opt, "ltsopt": check_ltsopt, "cases": check_cases}[sys.argv[1]]()
