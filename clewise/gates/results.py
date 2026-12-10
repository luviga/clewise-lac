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
    table, X11 on the backstop activity table and X13 on the capacity use table beside it."""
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
    yield from join_steps(root, results_file, by, emi_cols, ctx, models, scenarios)
    yield from capacity_bought_without_use(root, results_file, ctx, models)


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


# ---------------------------------------------------------------------------------------------- X12 (LAC_RUN_FIX3)
def _hydro_tokens(root):
    return tuple(r["technology"].strip().upper() for r in C.read_csv(root / "config" / "scenarios" / "technology_types.csv")
                 if r.get("group") == "hydro_token" and r.get("technology"))


def _fossil_groups(root):
    """The plant groups of the record group fossil thermal (country all) of inputs/history/normal_hydrology_groups.csv,
    the fossil plant groups of rule A."""
    f = root / "inputs" / "history" / "normal_hydrology_groups.csv"
    for r in (C.read_csv(f) if f.exists() else []):
        if r["country"] == "all" and r["record_group"] == "fossil thermal":
            return set(r["plant_groups"].split("|"))
    return {"coal and petcoke", "natural gas", "oil products"}


def _build_groups(root):
    """{(country, group): (technologies, record GW or None)} of config/scenarios/rules/build_rate_limits.csv (the
    record year of additions of the pace rule, record_limit_gw)."""
    f = root / "config" / "scenarios" / "rules" / "build_rate_limits.csv"
    per_gw = float(C.controller(root, "capacity_mw_per_gw"))
    out = {}
    for r in (C.read_csv(f) if f.exists() else []):
        mw = str(r["largest_addition_mw"]).strip()
        out[(r["country"], r["technology_group"])] = ([t.strip() for t in r["technologies"].split("|") if t.strip()],
                                                     float(mw) / per_gw if mw else None)
    return out


def join_steps(root, results_file, by, emi_cols, ctx, models=None, scenarios=None):
    """X12 (FAIL), the join of history and projection (rule A, decision of 7 December 2026), on the technology
    activity table beside the results summary (activity_pj and new_capacity_gw of every power plant), for every
    model, scenario and case and every year y from anchor_year + 1 to scenario_start_year:
      - each plant neither hydro (a hydro token in its name) nor fossil (plant group of the fossil plant groups) with
        at least join_min_pj in anchor_year: output (y) / output (y - 1) differs from G (y) / G (y - 1) by at most
        join_ratio_tolerance (G: total plant generation);
      - the fossil plants together: (F (y) + H (y) - H (y - 1) x G (y) / G (y - 1)) / F (y - 1), the fossil output
        with the departure of hydro output H from the change of G added back, the same test;
      - new capacity of each plant group of config/scenarios/rules/build_rate_limits.csv in y: at most the larger of
        its record year of additions and the committed builds of config/gates/join_committed_builds.csv for that
        group and year (a group without a record: WARN above its committed builds).
    From scenario_start_year to the next year the X8 limit on energy emissions applies (the scenarios X8 reads;
    a pair of the published steps table is a WARN)."""
    thr = ctx["thr"]
    f = results_file.parent / ACTIVITY_FILE
    if not f.exists():
        yield row(dict(ctx, model="", scenario=""), "X12", FAIL, parameter=ACTIVITY_FILE,
                  message="no technology activity table beside the results summary")
        return
    anchor = int(float(C.controller(root, "anchor_year")))
    start = int(float(C.controller(root, "scenario_start_year")))
    min_pj, tol = float(thr["join_min_pj"]), float(thr["join_ratio_tolerance"])
    rel, abs_ = float(thr["rel_tol"]), float(thr["abs_tol"])
    hyd_tok, fossil = _hydro_tokens(root), _fossil_groups(root)
    pre = tuple(r["technology"].strip().upper() for r in C.read_csv(root / "config" / "scenarios" / "technology_types.csv")
                if r.get("group") == "power_plant_prefix" and r.get("technology"))
    groups = _build_groups(root)
    cf = root / "config" / "gates" / "join_committed_builds.csv"
    committed = defaultdict(float)
    for r in (C.read_csv(cf) if cf.exists() else []):
        committed[(r["model"], r["technology"], int(r["year"]))] += float(r["gw"])
    runs = defaultdict(lambda: defaultdict(dict))
    country_of = {}
    for r in C.read_csv(f):
        if models and r["country"] not in models and _model(r) not in models:
            continue
        if scenarios and r["scenario"] not in scenarios:
            continue
        y = int(r["year"])
        if y < anchor or y > start or not r["technology"].upper().startswith(pre):
            continue
        key = (_model(r), _label(r))
        country_of[key[0]] = r["country"]
        runs[key][r["technology"]][y] = (_f(r["activity_pj"]) or 0.0, _f(r.get("new_capacity_gw")) or 0.0,
                                          r.get("plant_group", ""))
    for (mo, sc), techs in sorted(runs.items()):
        c2 = dict(ctx, model=mo, scenario=sc)
        is_h = {t: any(tok in t.upper() for tok in hyd_tok) for t in techs}
        is_f = {t: (not is_h[t]) and any(v[2] in fossil for v in techs[t].values()) for t in techs}

        def act(t, y):
            return techs[t].get(y, (0.0, 0.0, ""))[0]
        for y in range(anchor + 1, start + 1):
            g0, g1 = sum(act(t, y - 1) for t in techs), sum(act(t, y) for t in techs)
            if g0 <= 0:
                continue
            rg = g1 / g0
            for t in sorted(techs):
                if is_h[t] or is_f[t] or act(t, anchor) < min_pj:
                    continue
                a0, a1 = act(t, y - 1), act(t, y)
                rp = a1 / a0 if a0 > 0 else (float("inf") if a1 > 0 else rg)
                if abs(rp - rg) > tol:
                    yield row(c2, "X12", FAIL, technology=t, year=str(y),
                              values=f"{y - 1} {a0:g} -> {y} {a1:g} PJ (ratio {rp:.4f}); plant generation "
                                     f"{g0:g} -> {g1:g} (ratio {rg:.4f})",
                              message=f"output of the plant leaves the change of total plant generation by more than "
                                      f"{tol:g} after {anchor}")
            f0 = sum(act(t, y - 1) for t in techs if is_f[t])
            f1 = sum(act(t, y) for t in techs if is_f[t])
            h0 = sum(act(t, y - 1) for t in techs if is_h[t])
            h1 = sum(act(t, y) for t in techs if is_h[t])
            if f0 >= min_pj:
                adj = f1 + h1 - h0 * rg
                if abs(adj / f0 - rg) > tol:
                    yield row(c2, "X12", FAIL, parameter="fossil plants", year=str(y),
                              values=f"fossil {f0:g} -> {f1:g} PJ, hydro {h0:g} -> {h1:g} PJ; fossil with the hydro "
                                     f"departure added back {adj:g} (ratio {adj / f0:.4f}); plant generation ratio "
                                     f"{rg:.4f}",
                              message=f"the fossil plants leave the change of total plant generation by more than {tol:g} "
                                      f"once the hydro departure is added back")
            for (cty, g), (members, rec) in sorted(groups.items()):
                if cty != country_of.get(mo):
                    continue
                built = sum(techs[t].get(y, (0.0, 0.0, ""))[1] for t in members if t in techs)
                com = sum(committed.get((mo, t, y), 0.0) for t in members)
                lim = max(rec, com) if rec is not None else com
                if built > lim + rel * max(lim, 1.0) + abs_ + 1e-6:
                    yield row(c2, "X12", FAIL if rec is not None else WARN, parameter=f"new capacity {g}", year=str(y),
                              values=f"{built:g} GW > " + (f"record year {rec:g} GW" if rec is not None else
                                                          "no record") + (f", committed {com:g} GW" if com else ""),
                              message="new capacity of the plant group above its record year of additions"
                                      if rec is not None else "new capacity of a plant group without a record year of "
                                                              "additions, above its committed builds")
    # the step from scenario_start_year to the next year: the X8 limit
    jump = float(thr["x1_emissions_jump"])
    scen = _x8_scenarios(root)
    pf = root / "config" / "gates" / "published_steps.csv"
    steps = {(r["model"], r["scenario"], int(r["from_year"]), int(r["to_year"])): r["value_id"] or r["source_id"]
             for r in (C.read_csv(pf) if pf.exists() else [])}
    for ((c, mo), sc), yrs in sorted(by.items()):
        if sc not in scen or start not in yrs or (start + 1) not in yrs:
            continue
        for col in emi_cols:
            x, y = _f(yrs[start].get(col)), _f(yrs[start + 1].get(col))
            if x is None or y is None or abs(y - x) <= jump * abs(x):
                continue
            pub = steps.get((mo, sc, start, start + 1))
            yield row(dict(ctx, model=mo, scenario=sc), "X12", WARN if pub else FAIL, parameter=col,
                      year=str(start + 1), values=f"{start} {x:g} -> {start + 1} {y:g}",
                      message=f"energy emissions change by more than {jump:g} from the start year {start} to the next "
                              f"year" + (f" (published step {pub})" if pub else ""))


def join_rule_inputs(root, ctx):
    """X12 at the final point (input form): the Stage 2 shares of BAU in the plateau years (sheet TARGET_SHARES of
    _STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx) equal the rule A shares (normal_hydrology.rule_a_year on the
    Stage 0 BAU generation of the year: within the output potential, with the kept correction rows of _STAGE2_INPUTS
    set the rule A way) within join_share_tolerance per plant. A plant year a correction row sets is a
    WARN naming the row. The other scenarios take the BAU values up to scenario_start_year (start year rule)."""
    import pandas as pd
    import clewise  # noqa: F401  (puts clewise/pipeline on the import path)
    import lac_tables as LT
    import normal_hydrology as NHY
    p = root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"
    if not p.exists():
        return
    base = LT.scenario("base")
    plateau = [int(y) for y in LT.controller_list("plateau_years", "1")]
    tol = float(ctx["thr"]["join_share_tolerance"])
    df = pd.read_excel(p, sheet_name="TARGET_SHARES")
    df = df[df["Scenario"] == base]
    got = defaultdict(dict)
    for _, r in df.iterrows():
        for y in plateau:
            got[r["Country"]][(r["Tech"], y)] = float(r[y])
    fixed = defaultdict(dict)  # (country, year) -> {tech: share} of the kept BAU correction rows
    for f in sorted((root / LT.folder_rel("stage2_corrections")).glob("*.csv")):
        for line in open(f, encoding="utf-8", errors="replace"):
            q = line.rstrip("\n").split(",")
            if line.startswith("#") or len(q) < 5 or q[1] != base:
                continue
            try:
                y = int(float(q[3]))
                v = float(q[4]) / 100.0
            except ValueError:
                continue
            if y in plateau:
                fixed[(q[0], y)][q[2]] = v
    tab = NHY.table()
    mdir = LT.country_table("model_dir")
    for c in sorted(got):
        if c not in tab or c not in mdir:
            continue
        techs = sorted({t for (t, y) in got[c]})
        ra = NHY.rule_a_inputs(c, root / LT.folder_rel("areas") / c / mdir[c]["model_dir"] / "B1_Output_Params" / base, techs,
                               root / LT.folder_rel("stage0_output"), tab)
        eg = root / LT.folder_rel("stage0_output") / c / f"EMPIRICAL_GEN__{c}__{base}_S0.csv"
        gen = {int(r["Year"]): float(r["Empirical_Gen_PJ"]) for r in C.read_csv(eg)} if eg.exists() else {}
        expect, fx = {}, {}
        for y in plateau:
            sh = NHY.rule_a_year(ra, gen.get(y, 0.0), y, fixed.get((c, y)))
            fx.update({(t, y): v for t, v in fixed.get((c, y), {}).items()})
            for t in techs:
                expect[(t, y)] = sh.get(t, 0.0)
        yield from compare_join_shares(dict(ctx, model=c, scenario=base), expect, got[c], fx, tol)


def compare_join_shares(c2, expect, got, fixed, tol):
    """X12 rows of one country at the final point: FAIL where a Stage 2 share differs from the rule A share by more
    than tol; WARN for each plant year a correction row sets (fixed: {(tech, year): share of the row})."""
    for (t, y) in sorted(expect, key=lambda k: (k[1], k[0])):
        e, g = expect[(t, y)], got.get((t, y), 0.0)
        if (t, y) in fixed:
            yield row(c2, "X12", WARN, technology=t, year=str(y), values=f"Stage 2 {g:g}, correction row {fixed[(t, y)]:g}",
                      message="a kept correction row sets the share of a plateau year (rule A for the other plants)")
        elif abs(e - g) > tol:
            yield row(c2, "X12", FAIL, technology=t, year=str(y), values=f"Stage 2 {g:g} vs rule A {e:g}",
                      message=f"the Stage 2 share of a plateau year differs from the rule A share by more than {tol:g}")


# ---------------------------------------------------------------------------------------------- X13 (LAC_RUN_FIX4)
CAPACITY_USE_FILE = "capacity_use.csv"  # written by results_tables.py beside the results summary


def capacity_bought_without_use(root, results_file, ctx, models=None):
    """X13 (FAIL), capacity bought without use in the years through the start year, on the capacity use table beside
    the results summary (the base scenario without a case; a results folder without the table gives no row): for
    every model, technology and year y after history_end_year up to scenario_start_year, extra = NewCapacity (y) less
    TotalAnnualMinCapacityInvestment (y) of the data file less the committed builds of
    config/gates/join_committed_builds.csv; a row where extra x CapitalCost (y) is at least join_capital_min_musd and
    either the capacity or the activity of y - 1 is zero, or capacity (y) / capacity (y - 1) is above
    activity (y) / activity (y - 1) by more than join_capacity_use_tolerance. The row gives the technology, its cost
    group, both ratios and the capital (M US$)."""
    thr = ctx["thr"]
    f = results_file.parent / CAPACITY_USE_FILE
    if not f.exists():
        return
    last = int(float(C.controller(root, thr["history_end_year_key"])))
    start = int(float(C.controller(root, "scenario_start_year")))
    tol, min_musd = float(thr["join_capacity_use_tolerance"]), float(thr["join_capital_min_musd"])
    cf = root / "config" / "gates" / "join_committed_builds.csv"
    committed = defaultdict(float)
    for r in (C.read_csv(cf) if cf.exists() else []):
        committed[(r["model"], r["technology"], int(r["year"]))] += float(r["gw"])
    tab = defaultdict(dict)
    meta = {}
    for r in C.read_csv(f):
        if r.get("case"):
            continue
        mo = _model(r)
        if models and r["country"] not in models and mo not in models:
            continue
        tab[(mo, r["scenario"], r["technology"])][int(r["year"])] = r
        meta[(mo, r["scenario"], r["technology"])] = r.get("cost_group", "")
    for (mo, sc, t), yrs in sorted(tab.items()):
        c2 = dict(ctx, model=mo, scenario=sc)
        for y in range(last + 1, start + 1):
            if y not in yrs or (y - 1) not in yrs:
                continue
            r0, r1 = yrs[y - 1], yrs[y]
            extra = (_f(r1["new_capacity"]) or 0.0) - (_f(r1["min_capacity_investment"]) or 0.0) -                 committed.get((mo, t, y), 0.0)
            capital = extra * (_f(r1["capital_cost"]) or 0.0)
            if capital < min_musd:
                continue
            c0, c1 = _f(r0["total_capacity"]) or 0.0, _f(r1["total_capacity"]) or 0.0
            a0, a1 = _f(r0["activity_pj"]) or 0.0, _f(r1["activity_pj"]) or 0.0
            rc = c1 / c0 if c0 > 0 else None
            ra = a1 / a0 if a0 > 0 else None
            if rc is not None and ra is not None and rc <= ra + tol:
                continue
            fmt = (lambda v: "n/a" if v is None else f"{v:.4f}")
            yield row(c2, "X13", FAIL, parameter=meta[(mo, sc, t)], technology=t, year=str(y),
                      values=f"capacity {c0:g} -> {c1:g} (ratio {fmt(rc)}); activity {a0:g} -> {a1:g} PJ (ratio "
                             f"{fmt(ra)}); new capacity {extra:g} beyond required investment and committed builds; "
                             f"capital {capital:.1f} M US$",
                      message="capacity bought without use: the capacity grows faster than the output it serves "
                              "(or one of them is zero the year before)")
