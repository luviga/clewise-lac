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
    """X1 to X4 on the results summary, keyed by country, model and scenario label (scenario and case), and X5 on
    the technology activity table beside it."""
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
    # X1
    for ((c, mo), sc), yrs in sorted(by.items()):
        ys = sorted(yrs)
        c2 = dict(ctx, model=mo, scenario=sc)
        for a, b in zip(ys, ys[1:]):
            for col in emi_cols:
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
