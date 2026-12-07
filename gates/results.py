"""Layer X: checks on extracted results (results_summary.csv format of the solved runs)."""
from __future__ import annotations

from collections import defaultdict

from . import config as C
from .findings import row

FAIL, WARN = "FAIL", "WARN"


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _label(r):
    """Scenario label of a results row: the scenario, or <scenario>_<case> for a stress case (column case)."""
    return f"{r['scenario']}_{r['case']}" if r.get("case") else r["scenario"]


def _model(r):
    """Model key of a results row: the column model when the file has one, else the country."""
    return r.get("model") or r["country"]


def layer_x(root, results_file, ctx, models=None, scenarios=None):
    """X1 to X4 and X6 to X8 and X10 on the results summary, keyed by country, model and scenario label (scenario and
    case), X5 on the technology activity table, X9 on the fuel balance table, X10 also on the paper indicators
    table and X11 on the backstop activity table beside it."""
    thr = ctx["thr"]
    rows = C.read_csv(results_file)
    by = defaultdict(dict)
    for r in rows:
        if models and r["country"] not in models and _model(r) not in models:
            continue
        if scenarios and r["scenario"] not in scenarios:
            continue
        by[((r["country"], _model(r)), _label(r))][int(r["year"])] = r
    cols = rows[0].keys() if rows else []
    emi_cols = [c for c in str(thr["x1_emissions_columns"]).split("|") if c in cols]
    gen_cols = [c for c in cols if c.startswith(str(thr["x1_generation_prefix"]))]
    cap_cols = [c for c in cols if c.startswith(str(thr["x1_capacity_prefix"]))]
    # X1 (a WARN list; the pairs X8 reads are left to X8)
    x8_scen, start = _x8_scenarios(root), int(float(C.controller(root, "scenario_start_year")))
    for ((c, mo), sc), yrs in sorted(by.items()):
        ys = sorted(yrs)
        c2 = dict(ctx, model=mo, scenario=sc)
        for a, b in zip(ys, ys[1:]):
            for col in ([] if (sc in x8_scen and b > start) else emi_cols):
                x, y = _f(yrs[a][col]), _f(yrs[b][col])
                if x and y is not None and abs(y - x) > thr["x1_emissions_jump"] * abs(x):
                    yield row(c2, "X1", WARN, parameter=col, year=str(b), values=f"{a} {x:g} -> {b} {y:g}",
                              message=f"energy emissions change by {100 * (y - x) / x:.1f} percent in one year")
            for col in gen_cols:
                x, y = _f(yrs[a][col]) or 0.0, _f(yrs[b][col]) or 0.0
                if max(x, y) >= thr["x1_generation_floor"] and abs(y - x) > thr["x1_generation_jump"] * max(x, 1e-12):
                    yield row(c2, "X1", WARN, parameter=col, year=str(b), values=f"{a} {x:g} -> {b} {y:g}",
                              message="generation of the group changes by more than the threshold in one year")
            for col in cap_cols:
                x, y = _f(yrs[a][col]) or 0.0, _f(yrs[b][col]) or 0.0
                if abs(y - x) > thr["x1_capacity_jump"]:
                    yield row(c2, "X1", WARN, parameter=col, year=str(b), values=f"{a} {x:g} -> {b} {y:g}",
                              message="new capacity of the group changes by more than the threshold in one year")
    # X2: loaded targets met (renewable share and energy emission reduction levers of scenario_values.csv)
    tol = thr["x2_tolerance"]
    targets = defaultdict(list)
    for r in C.read_csv(root / "inputs" / "scenarios" / "scenario_values.csv"):
        targets[(r["country"], r["scenario"], r["lever"])].append((int(r["year"]), float(r["value"]), r.get("value_id", "")))
    keys = sorted({k for k, _ in by})
    for (c, sc, lever), ts in targets.items():
        ts.sort()
        for key in [k for k in keys if k[0] == c and (k, sc) in by]:
            yrs = by[(key, sc)]
            c2 = dict(ctx, model=key[1], scenario=sc)
            if lever == "renewable_share":
                for y in sorted(yrs):
                    held = [t for t in ts if t[0] <= y]
                    if not held:
                        continue
                    ty, tv, vid = held[-1]
                    got = _f(yrs[y].get("renewable_share"))
                    if got is not None and got < tv - tol:
                        yield row(c2, "X2", FAIL, parameter="renewable_share", year=str(y),
                                  values=f"result {got:g} < target {tv:g}",
                                  message=f"renewable share target {vid or ''} (from {ty}, held after) not met")
            elif lever == "energy_emission_reduction_vs_bau":
                base = by.get((key, "BAU"), {})
                for ty, r_, vid in ts:
                    e = _f(yrs.get(ty, {}).get(emi_cols[0])) if emi_cols else None
                    b = _f(base.get(ty, {}).get(emi_cols[0])) if emi_cols else None
                    if e is None or b is None:
                        continue
                    cap = b * (1 - r_)
                    if e > cap + tol * abs(cap):
                        yield row(c2, "X2", FAIL, parameter=emi_cols[0], year=str(ty),
                                  values=f"result {e:g} > BAU {b:g} x (1 - {r_:g}) = {cap:g}",
                                  message="energy emission reduction against BAU not met")
    # X4: LTS energy emissions at most NDC in every year after lts_equals_ndc_until (rule of 30 November)
    roles = {r["role"]: r["scenario"] for r in C.catalogue(root)}
    ndc_s, lts_s = roles.get("ndc"), roles.get("lts")
    until = int(float(C.controller(root, "lts_equals_ndc_until")))
    for key in keys:
        yn, yl = by.get((key, ndc_s)), by.get((key, lts_s))
        if not yn or not yl or not emi_cols:
            continue
        c2 = dict(ctx, model=key[1], scenario=lts_s)
        for y in sorted(yl):
            if y <= until or y not in yn:
                continue
            for col in emi_cols:
                a, b = _f(yn[y].get(col)), _f(yl[y].get(col))
                if a is None or b is None:
                    continue
                if b > a + tol * abs(a):
                    yield row(c2, "X4", FAIL, parameter=col, year=str(y), values=f"{ndc_s} {a:g} vs {lts_s} {b:g}",
                              message=f"LTS energy emissions above {ndc_s} after {until}")
    # X3: history identical across scenarios
    last = int(C.controller(root, thr["history_end_year_key"]))
    xcols = [c for c in str(thr["x3_columns"]).split("|") if c in cols]
    for key in keys:
        base = by.get((key, "BAU"))
        if not base:
            continue
        for (kk, sc), yrs in sorted(by.items()):
            if kk != key or sc == "BAU":
                continue
            c2 = dict(ctx, model=key[1], scenario=sc)
            for y in sorted(yrs):
                if y > last or y not in base:
                    continue
                for col in xcols:
                    a, b = _f(base[y].get(col)), _f(yrs[y].get(col))
                    if a is None or b is None:
                        continue
                    scale = 100.0 if col.endswith("share") and max(abs(a), abs(b)) <= 1 else 1.0
                    if abs(a - b) * scale > thr["x3_tolerance"]:
                        yield row(c2, "X3", WARN, parameter=col, year=str(y), values=f"BAU {a:g} vs {sc} {b:g}",
                                  message="solved history differs from BAU although history inputs are identical")
    yield from placeholder_plants_idle(root, results_file, ctx, models, scenarios)
    yield from start_year_results(root, by, emi_cols, ctx)
    yield from emissions_not_above_bau(root, by, emi_cols, ctx)
    yield from no_emission_cliff(root, by, emi_cols, ctx)
    yield from unused_production(root, results_file, ctx, models, scenarios)
    yield from no_limit_values(root, results_file, ctx)
    yield from backstop_idle(root, results_file, ctx, models, scenarios)


ACTIVITY_FILE = "technology_activity.csv"  # written by results_tables.py beside the results summary


def placeholder_plants_idle(root, results_file, ctx, models=None, scenarios=None):
    """X5: FAIL for every power plant, model, scenario and case where the plant has a capital cost absent from the
    solved data file or at or below placeholder_cost_at_or_below in some year after history_end_year, and an
    activity above abs_tol in some year after history_end_year. Rows of the technology activity table: country,
    model, scenario, case, technology, year, activity_pj, capital_cost (default applied), capital_cost_in_file."""
    thr = ctx["thr"]
    f = results_file.parent / ACTIVITY_FILE
    if not f.exists():
        yield row(dict(ctx, model="", scenario=""), "X5", FAIL, parameter=ACTIVITY_FILE,
                  message="no technology activity table beside the results summary")
        return
    last = int(C.controller(root, thr["history_end_year_key"]))
    lim, tol = float(thr["placeholder_cost_at_or_below"]), float(thr["abs_tol"])
    pre = tuple(r["technology"].strip().upper() for r in C.read_csv(root / "config" / "scenarios" / "technology_types.csv")
                if r.get("group") == "power_plant_prefix" and r.get("technology"))
    runs = defaultdict(list)
    for r in C.read_csv(f):
        if models and r["country"] not in models and _model(r) not in models:
            continue
        if scenarios and r["scenario"] not in scenarios:
            continue
        if int(r["year"]) <= last or not r["technology"].upper().startswith(pre):
            continue
        runs[(_model(r), _label(r), r["technology"])].append(r)
    for (mo, sc, t), rs in sorted(runs.items()):
        low = [r for r in rs if r.get("capital_cost_in_file") == "no" or (_f(r["capital_cost"]) or 0.0) <= lim]
        if not low:
            continue
        used = [r for r in rs if (_f(r["activity_pj"]) or 0.0) > tol]
        if not used:
            continue
        top = max(used, key=lambda r: _f(r["activity_pj"]))
        cc = "absent" if low[0].get("capital_cost_in_file") == "no" else f"{_f(low[0]['capital_cost']):g}"
        yield row(dict(ctx, model=mo, scenario=sc), "X5", FAIL, technology=t, year=used[0]["year"],
                  values=f"activity {_f(used[0]['activity_pj']):g} PJ in {used[0]['year']}, at most "
                         f"{_f(top['activity_pj']):g} in {top['year']}; capital cost {cc} in {low[0]['year']}",
                  message=f"power plant with a placeholder or absent capital cost produces in {len(used)} years after "
                          f"{last}")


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
    after scenario_start_year, energy emissions change by at most x1_emissions_jump of the earlier year. A pair listed
    in config/gates/published_steps.csv (a step that a published value dates; LAC_RUN_FIX2) is a WARN."""
    thr = ctx["thr"]
    jump = float(thr["x1_emissions_jump"])
    start = int(float(C.controller(root, "scenario_start_year")))
    scen = _x8_scenarios(root)
    pf = root / "config" / "gates" / "published_steps.csv"
    steps = {(r["model"], r["scenario"], int(r["from_year"]), int(r["to_year"])): r["value_id"] or r["source_id"]
             for r in (C.read_csv(pf) if pf.exists() else [])}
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
                    pub = steps.get((mo, sc, a, b))
                    yield row(c2, "X8", WARN if pub else FAIL, parameter=col, year=str(b),
                              values=f"{a} {x:g} -> {b} {y:g}",
                              message=f"energy emissions change by {100 * (y - x) / x if x else float('inf'):.1f} "
                                      f"percent in one year after the start year {start}"
                                      + (f" (published step {pub}, config/gates/published_steps.csv)" if pub else ""))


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


BACKSTOP_FILE = "backstop_activity.csv"  # written by results_tables.py beside the results summary (LAC_RUN_FIX2)


def backstop_idle(root, results_file, ctx, models=None, scenarios=None):
    """X11 (FAIL): every technology whose VariableCost, FixedCost or CapitalCost in the solved data file is at or above
    backstop_cost_at_or_above (a backstop) has zero activity (within abs_tol) in every year of every solved scenario
    and case (backstop activity table beside the results summary: model, scenario, case, technology, year,
    activity_pj, largest_cost). One row per model, run and technology, with the years it runs."""
    thr = ctx["thr"]
    f = results_file.parent / BACKSTOP_FILE
    if not f.exists():
        yield row(dict(ctx, model="", scenario=""), "X11", FAIL, parameter=BACKSTOP_FILE,
                  message="no backstop activity table beside the results summary")
        return
    tol = float(thr["abs_tol"])
    runs = defaultdict(list)
    for r in C.read_csv(f):
        if models and r["country"] not in models and _model(r) not in models:
            continue
        if scenarios and r["scenario"] not in scenarios:
            continue
        if (_f(r["activity_pj"]) or 0.0) > tol:
            runs[(_model(r), _label(r), r["technology"])].append(r)
    for (mo, sc, t), rs in sorted(runs.items()):
        rs.sort(key=lambda r: int(r["year"]))
        top = max(rs, key=lambda r: _f(r["activity_pj"]))
        yield row(dict(ctx, model=mo, scenario=sc), "X11", FAIL, technology=t, year=rs[0]["year"],
                  values=f"activity in {len(rs)} years ({rs[0]['year']} to {rs[-1]['year']}), at most "
                         f"{_f(top['activity_pj']):g} PJ in {top['year']}; cost {_f(top['largest_cost']):g}",
                  message="a backstop (a cost at or above backstop_cost_at_or_above) runs in a solved file")
