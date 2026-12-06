"""Gates of steps 8 to 10 on the Stage 4 data files (no solve), by parsed values (gates.gmpl):

  opt       history keys (years up to history_end_year) of OPT identical to BAU in every parameter; the keys that
            differ from BAU are exactly the released pin keys of opt_classes.csv (stage4_apply.py --classes-out);
            every EmissionsPenalty 0; cost completeness: technologies OPT frees (a released pin key) with CapitalCost,
            FixedCost and VariableCost all 0 or absent in every year after history_end_year that can produce a fuel
            that reaches a demand.
  ltsopt    LTSOPT differs from OPT only in AnnualEmissionLimit keys, which exist for every energy_cap label and year
            after history_end_year (placeholders); EmissionsPenalty 0.
  cases     for each case file: only the parameter of the case differs from the base file (fuel: VariableCost cells
            of the value table; dry_hydro: hydro CapacityFactor after history_end_year); history identical.
Usage: python -I stage4_checks.py <opt|ltsopt|cases> [--scenarios BAU NDC LTS] ; writes CSVs in the job folder.
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import sys
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402
from gates import gmpl  # noqa: E402

LAST = int(LT.controller("history_end_year"))


def read(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write(name, rows, fields=None):
    with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields or (list(rows[0]) if rows else ["none"]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load(m, path):
    dims = gmpl.model_dims(str(ROOT / m["path"] / "OSeMOSYS_Model.txt"))
    return gmpl.read_data(str(path), dims), dims


def year_of(dims, name, key):
    sets = dims.get(name, [])
    return int(key[sets.index("YEAR")]) if "YEAR" in sets else None


def diff(a, b, dims):
    """[(param, key, va, vb)] of every key whose values differ (absent reads as the file's declared default)."""
    out = []
    for name in dims:
        pa, pb = a.params.get(name), b.params.get(name)
        if pa is None and pb is None:
            continue
        keys = set(pa.values if pa else {}) | set(pb.values if pb else {})
        for k in keys:
            va = pa.get(k, 0.0) if pa else 0.0
            vb = pb.get(k, 0.0) if pb else 0.0
            if abs(va - vb) > 1e-9 * max(1.0, abs(va), abs(vb)):
                out.append((name, k, va, vb))
    return out


def penalties(d):
    p = d.params.get("EmissionsPenalty")
    n = sum(1 for v in (p.values.values() if p else []) if v != 0)
    return n + (1 if p is not None and p.default not in (None, 0.0) else 0)


def inputs_of(d):
    iar = d.params.get("InputActivityRatio")
    out = defaultdict(set)
    for k, v in (iar.values.items() if iar else []):
        if v > 0:
            out[k[1]].add(k[2])
    return out


def reaches_demand(d, region):
    """Fuels from which a demanded fuel can be reached (directly, or as input of a technology whose output reaches)."""
    dem = set()
    for name in ("SpecifiedAnnualDemand", "AccumulatedAnnualDemand"):
        p = d.params.get(name)
        if p:
            dem |= {k[1] for k, v in p.values.items() if v > 0}
    iar, oar = d.params.get("InputActivityRatio"), d.params.get("OutputActivityRatio")
    tin, tout = defaultdict(set), defaultdict(set)
    for k, v in (iar.values.items() if iar else []):
        if v > 0:
            tin[k[1]].add(k[2])
    for k, v in (oar.values.items() if oar else []):
        if v > 0:
            tout[k[1]].add(k[2])
    good = set(dem)
    changed = True
    while changed:
        changed = False
        for t, fins in tin.items():
            if tout.get(t, set()) & good:
                for f in fins - good:
                    good.add(f)
                    changed = True
    return good, tout


def check_opt():
    root = ROOT
    classes = read(JOB / "opt_classes.csv")
    released = defaultdict(set)
    for r in classes:
        if r["cls"] == "pin" and abs(float(r["opt_value"]) - float(r["value"])) > 1e-12:
            released[r["model"]].add((r["parameter"], tuple(r["key"].split("|"))))
    out, costs = [], []
    for m in S4.models(root):
        base = S4.data_path(root, m, "BAU")
        opt = S4.out_path(root, m, "OPT")
        if not opt.exists():
            continue
        a, dims = load(m, base)
        b, _ = load(m, opt)
        ds = diff(a, b, dims)
        hist = [x for x in ds if (year_of(dims, x[0], x[1]) or 9999) <= LAST]
        got = {(x[0], x[1]) for x in ds}
        rel = released[m["model"]]
        out.append(dict(model=m["model"], keys_differ=len(ds), history_keys_differ=len(hist),
                        released_pin_keys=len(rel), differ_not_released=len(got - rel),
                        released_not_differ=len(rel - got), penalties_nonzero=penalties(b),
                        result="pass" if not hist and got == rel and penalties(b) == 0 else "FAIL"))
        print(out[-1], flush=True)
        # cost completeness
        freed = {k[1] for (p, k) in rel}
        region = (b.sets.get("REGION") or [""])[0]
        good, tout = reaches_demand(b, region)
        tin = inputs_of(b)
        for t in sorted(freed):
            nz = False
            for name in ("CapitalCost", "FixedCost", "VariableCost"):
                p = b.params.get(name)
                if p is None:
                    continue
                sets = dims[name]
                ti, yi = sets.index("TECHNOLOGY"), sets.index("YEAR")
                if p.default not in (None, 0.0):
                    nz = True
                for k, v in p.values.items():
                    if k[ti] == t and int(k[yi]) > LAST and v != 0:
                        nz = True
            if nz:
                continue
            outs = tout.get(t, set())
            if outs & good:
                costs.append(dict(model=m["model"], technology=t, outputs="|".join(sorted(outs)),
                                  outputs_reaching_demand="|".join(sorted(outs & good)),
                                  inputs="|".join(sorted(tin.get(t, set()))),
                                  kind="takes an input fuel (its inputs carry the costs upstream)" if tin.get(t)
                                  else "no input fuel: a free source once released",
                                  finding="freed by OPT, no capital, fixed or variable cost after history_end_year"))
    write("opt_gates.csv", out)
    write("opt_cost_completeness.csv", costs, ["model", "technology", "outputs", "outputs_reaching_demand", "inputs",
                                                "kind", "finding"])
    print("cost completeness findings:", len(costs))


def check_ltsopt():
    out = []
    for m in S4.models(ROOT):
        if not S4.out_path(ROOT, m, "LTSOPT").exists():
            continue
        a, dims = load(m, S4.out_path(ROOT, m, "OPT"))
        b, _ = load(m, S4.out_path(ROOT, m, "LTSOPT"))
        ds = diff(a, b, dims)
        other = [x for x in ds if x[0] != "AnnualEmissionLimit"]
        p = b.params.get("AnnualEmissionLimit")
        labels = LT.emissions("energy_cap", m["country"]) if m["kind"] == "energy" else []
        years = [y for y in b.sets["YEAR"] if int(y) > LAST]
        region = b.sets["REGION"][0]
        have = sum(1 for lab in labels for y in years if p and (region, lab, y) in p.values)
        out.append(dict(model=m["model"], labels="|".join(labels), limit_keys=have, expected=len(labels) * len(years),
                        other_keys_differ=len(other), penalties_nonzero=penalties(b),
                        marked="yes" if any(ln.startswith("# LTSOPT") for ln in
                                            open(S4.out_path(ROOT, m, "LTSOPT"), encoding="utf-8")) else "no",
                        result="pass" if not other and have == len(labels) * len(years) and penalties(b) == 0
                        else "FAIL"))
        print(out[-1], flush=True)
    write("ltsopt_gates.csv", out)


def check_cases(scens):
    fuel = defaultdict(set)
    for r in read(ROOT / "inputs" / "scenarios" / "fuel_prices_cases.csv"):
        if r["case"] != "central":
            fuel[(r["model"], r["case"])].add((r["technology"], r["mode"], r["year"]))
    out = []
    for m in S4.models(ROOT):
        for sc in scens:
            base = S4.data_path(ROOT, m, sc)
            if not base.exists():
                continue
            a, dims = load(m, base)
            for case in ("fuel_high", "fuel_low", "dry_hydro"):
                f = S4.out_path(ROOT, m, f"{sc}_{case}")
                if not f.exists():
                    out.append(dict(model=m["model"], scenario=sc, case=case, result="no file"))
                    continue
                b, _ = load(m, f)
                ds = diff(a, b, dims)
                hist = [x for x in ds if (year_of(dims, x[0], x[1]) or 9999) <= LAST]
                if case.startswith("fuel"):
                    allowed = {("VariableCost",) + x for x in fuel[(m["model"], case)]}
                    bad = [x for x in ds if not (x[0] == "VariableCost" and (x[0], x[1][1], x[1][2], x[1][3]) in allowed)]
                else:
                    hy = set(S4.hydro_techs(a.sets.get("TECHNOLOGY", []), m["country"]))
                    bad = [x for x in ds if not (x[0] == "CapacityFactor" and x[1][1] in hy and int(x[1][3]) > LAST)]
                out.append(dict(model=m["model"], scenario=sc, case=case, keys_differ=len(ds),
                                history_keys_differ=len(hist), keys_outside_case=len(bad),
                                penalties_nonzero=penalties(b),
                                result="pass" if not hist and not bad and penalties(b) == 0 else "FAIL"))
                print(out[-1], flush=True)
    write("case_gates.csv", out)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "opt":
        check_opt()
    elif what == "ltsopt":
        check_ltsopt()
    else:
        sc = sys.argv[sys.argv.index("--scenarios") + 1:] if "--scenarios" in sys.argv else ["BAU", "NDC", "LTS"]
        check_cases(sc)
