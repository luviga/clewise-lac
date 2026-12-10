"""One-off patch of gates/results.py for LAC_RUN_FIX step 5 (checks X6 to X10; X1 leaves out what X8 covers).
Run once: python -I patch_results_gates.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'gates' / 'results.py'
s = p.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)


rep('''    """X1 to X4 on the results summary, keyed by country, model and scenario label (scenario and case), and X5 on
    the technology activity table beside it."""''', '''    """X1 to X4 and X6 to X8 and X10 on the results summary, keyed by country, model and scenario label (scenario and
    case), X5 on the technology activity table, X9 on the fuel balance table and X10 also on the paper indicators
    table beside it."""''')
rep('''    # X1
    for ((c, mo), sc), yrs in sorted(by.items()):
        ys = sorted(yrs)
        c2 = dict(ctx, model=mo, scenario=sc)
        for a, b in zip(ys, ys[1:]):
            for col in emi_cols:''', '''    # X1 (a WARN list; the pairs X8 reads are left to X8)
    x8_scen, start = _x8_scenarios(root), int(float(C.controller(root, "scenario_start_year")))
    for ((c, mo), sc), yrs in sorted(by.items()):
        ys = sorted(yrs)
        c2 = dict(ctx, model=mo, scenario=sc)
        for a, b in zip(ys, ys[1:]):
            for col in ([] if (sc in x8_scen and b > start) else emi_cols):''')
rep('''    yield from placeholder_plants_idle(root, results_file, ctx, models, scenarios)
''', '''    yield from placeholder_plants_idle(root, results_file, ctx, models, scenarios)
    yield from start_year_results(root, by, emi_cols, ctx)
    yield from emissions_not_above_bau(root, by, emi_cols, ctx)
    yield from no_emission_cliff(root, by, emi_cols, ctx)
    yield from unused_production(root, results_file, ctx, models, scenarios)
    yield from no_limit_values(root, results_file, ctx)
''')
s = s.rstrip('\n') + '''


# ---------------------------------------------------------------------------------------------- X6 to X10 (LAC_RUN_FIX)
def _roles(root):
    return {r["role"]: r["scenario"] for r in C.catalogue(root)}


def _x8_scenarios(root):
    """The scenarios without a case that X8 reads: roles base, ndc, lts, opt and lts_optimal."""
    ro = _roles(root)
    return {ro[k] for k in ("base", "ndc", "lts", "opt", "lts_optimal") if k in ro}


def _exception_labels(root):
    """{model: emission labels} that the start year exceptions table touches (config/scenarios/rules)."""
    f = root / "config" / "scenarios" / "rules" / "start_year_exceptions.csv"
    out = defaultdict(set)
    if f.exists():
        for r in C.read_csv(f):
            if r.get("emission"):
                out[r["model"]].add(r["emission"])
    return out


def start_year_results(root, by, emi_cols, ctx):
    """X6 (FAIL): through scenario_start_year, the energy emissions and the renewable share of every scenario and
    case equal those of BAU of the same model within x6_identity_rel_tol of the BAU value; the emission labels that
    the start year exceptions table touches are taken out of both totals (their columns emissions_kt_<label>)."""
    thr = ctx["thr"]
    tol = float(thr["x6_identity_rel_tol"])
    start = int(float(C.controller(root, "scenario_start_year")))
    base_s = _roles(root).get("base", "BAU")
    exc = _exception_labels(root)
    for ((c, mo), sc), yrs in sorted(by.items()):
        if sc == base_s:
            continue
        base = by.get(((c, mo), base_s))
        if not base:
            continue
        c2 = dict(ctx, model=mo, scenario=sc)
        drop = [f"emissions_kt_{lab}" for lab in sorted(exc.get(mo, ()))]
        for y in sorted(yrs):
            if y > start or y not in base:
                continue
            for col in list(emi_cols) + ["renewable_share"]:
                a, b = _f(base[y].get(col)), _f(yrs[y].get(col))
                if a is None or b is None:
                    continue
                if col in emi_cols and drop:
                    a -= sum(_f(base[y].get(d)) or 0.0 for d in drop)
                    b -= sum(_f(yrs[y].get(d)) or 0.0 for d in drop)
                if abs(a - b) > tol * abs(a) + 1e-9:
                    yield row(c2, "X6", FAIL, parameter=col, year=str(y), values=f"{base_s} {a:g} vs {sc} {b:g}",
                              message=f"differs from {base_s} by more than {tol:g} of its value up to the start year "
                                      f"{start}" + (f" (labels of the start year exceptions left out: "
                                                    f"{', '.join(d[13:] for d in drop)})" if drop else ""))


def emissions_not_above_bau(root, by, emi_cols, ctx):
    """X7 (FAIL): in every year after scenario_start_year, the energy emissions of NDC and of LTS (no case) are at
    most those of BAU plus x3_tolerance (result units)."""
    thr = ctx["thr"]
    tol = float(thr["x3_tolerance"])
    start = int(float(C.controller(root, "scenario_start_year")))
    ro = _roles(root)
    base_s = ro.get("base", "BAU")
    for ((c, mo), sc), yrs in sorted(by.items()):
        if sc not in (ro.get("ndc"), ro.get("lts")):
            continue
        base = by.get(((c, mo), base_s), {})
        c2 = dict(ctx, model=mo, scenario=sc)
        for y in sorted(yrs):
            if y <= start or y not in base:
                continue
            for col in emi_cols:
                a, b = _f(base[y].get(col)), _f(yrs[y].get(col))
                if a is None or b is None:
                    continue
                if b > a + tol:
                    yield row(c2, "X7", FAIL, parameter=col, year=str(y), values=f"{base_s} {a:g} vs {sc} {b:g}",
                              message=f"energy emissions above {base_s} after the start year {start}")


def no_emission_cliff(root, by, emi_cols, ctx):
    """X8 (FAIL): in BAU, NDC, LTS, OPT and LTSOPT (no case), for every pair of consecutive years whose later year is
    after scenario_start_year, energy emissions change by at most x1_emissions_jump of the earlier year."""
    thr = ctx["thr"]
    jump = float(thr["x1_emissions_jump"])
    start = int(float(C.controller(root, "scenario_start_year")))
    scen = _x8_scenarios(root)
    for ((c, mo), sc), yrs in sorted(by.items()):
        if sc not in scen:
            continue
        ys = sorted(yrs)
        c2 = dict(ctx, model=mo, scenario=sc)
        for a, b in zip(ys, ys[1:]):
            if b <= start:
                continue
            for col in emi_cols:
                x, y = _f(yrs[a].get(col)), _f(yrs[b].get(col))
                if x is None or y is None:
                    continue
                if abs(y - x) > jump * abs(x):
                    yield row(c2, "X8", FAIL, parameter=col, year=str(b), values=f"{a} {x:g} -> {b} {y:g}",
                              message=f"energy emissions change by {100 * (y - x) / x if x else float('inf'):.1f} "
                                      f"percent in one year after the start year {start}")


FUEL_BALANCE_FILE = "fuel_balance.csv"  # written by results_tables.py beside the results summary
INDICATORS_FILE = "paper_indicators.csv"


def unused_production(root, results_file, ctx, models=None, scenarios=None):
    """X9 (FAIL): in every solved run without a case, for every fuel that power plants produce and every year after
    history_end_year, production exceeds demand plus use by at most x9_unused_share of production (fuel balance
    table beside the results summary: model, scenario, case, fuel, year, production, use, demand)."""
    thr = ctx["thr"]
    f = results_file.parent / FUEL_BALANCE_FILE
    if not f.exists():
        yield row(dict(ctx, model="", scenario=""), "X9", FAIL, parameter=FUEL_BALANCE_FILE,
                  message="no fuel balance table beside the results summary")
        return
    share = float(thr["x9_unused_share"])
    last = int(C.controller(root, thr["history_end_year_key"]))
    for r in C.read_csv(f):
        if r.get("case") or int(r["year"]) <= last:
            continue
        if models and r.get("country") not in models and _model(r) not in models:
            continue
        if scenarios and r["scenario"] not in scenarios:
            continue
        p, u, d = (_f(r["production"]) or 0.0), (_f(r["use"]) or 0.0), (_f(r["demand"]) or 0.0)
        if p - (d + u) > share * p:
            yield row(dict(ctx, model=_model(r), scenario=r["scenario"]), "X9", FAIL, fuel=r["fuel"], year=r["year"],
                      values=f"production {p:g}, use {u:g}, demand {d:g}: unused {p - d - u:g} "
                             f"({100 * (p - d - u) / p:.2f} percent)",
                      message=f"production of a fuel that power plants produce exceeds demand plus use by more than "
                              f"{share:g} of production")


def no_limit_values(root, results_file, ctx):
    """X10 (FAIL): no value at or above no_limit_at_or_above in the results summary or the paper indicators table.
    Money is left out (columns ending in _musd, indicators in M US$): a cumulated discounted cost legitimately passes
    the no-limit value, which is a limit in PJ or GW."""
    big = float(ctx["thr"]["no_limit_at_or_above"])
    for f in (results_file, results_file.parent / INDICATORS_FILE):
        if not f.exists():
            continue
        for r in C.read_csv(f):
            for k, v in r.items():
                x = _f(v)
                if k in ("year",) or x is None or k.endswith("_musd") or (k == "value" and r.get("unit") == "M US$"):
                    continue
                if abs(x) >= big:
                    yield row(dict(ctx, model=_model(r) if r.get("country") else "", scenario=_label(r)
                                   if r.get("scenario") else ""), "X10", FAIL, parameter=k if k != "value" else
                              r.get("indicator", k), year=r.get("year", ""), values=f"{x:g} in {f.name}",
                              message=f"a result value at or above the no-limit value {big:g}")
'''
p.write_bytes(s.encode('utf-8'))
print('patched')
