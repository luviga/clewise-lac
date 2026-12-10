"""Checks of the published targets under rule E (LAC_ENERGY_FIX, rules of 29 November 2026).

R6  a published target loaded into a Tech_Adoption row is exact: Restriction_Type Min/Max, the sheet holds the
    loaded value in the loaded column, and in NDC the value sits in the column of its own year.
R9  every loaded published value equals the compiled value in its own year, in the scenario it belongs to:
      Tech_Adoption shares   share of class output = activity lower limit of the class technology divided by
                             (lower_security_factor x the lower limit of its group, the technology that takes the
                             class technology's output fuel);
      storage and distributed capacity (scenario_values.csv levers storage_capacity and distributed_capacity):
                             minimum capacity and maximum capacity both equal to the value in GW;
      blend shares (inputs/scenarios/blend_shares.csv rows with a value id): the biofuel input ratio of the mixer
                             (technology_types.csv blend_mixer) or 1 - (emission factor of a blended technology /
                             the base scenario's factor) (gasoline_blend, diesel_blend), against the energy share
                             the blend rule computes from the published value (a volume share is converted);
      renewable shares (final point; scenario_values.csv renewable_share): sum of the activity lower limits of the
                             renewable power plants over the sum over all power plants, except a released scenario
                             (energy emission cap) from cap_start_year, where the published share is a floor.
R10 in every LTS scenario no published lever is below the NDC value of the same year (rule E part 6), on the same
    compiled quantities (renewable shares at the final point, released years excepted).
Every tolerance is a row of config/gates/thresholds.csv.
"""
from __future__ import annotations

import re
from collections import defaultdict

import yaml

from . import config as C
from .findings import row

FAIL = "FAIL"
PKG_ROOT = __import__("pathlib").Path(__file__).resolve().parents[2]  # tables of the pipeline (lac_tables, execution yaml)


def _lt(root=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location("lac_tables", str(PKG_ROOT / "lac_tables.py"))
    lt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lt)
    return lt


def _country(lt, path):
    for c in lt.countries():
        if lt.model_path(c) == path:
            return c
    return None


def _lsf(root=None):
    d = yaml.safe_load(open(PKG_ROOT / "config" / "execution" / "Config_MOMF_T1_AB.yaml", encoding="utf-8"))
    return float((d.get("general") or {}).get("lower_security_factor", 1.0))


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def loaded_tech_adoption(root, thr, path):
    """[(scenario, tech, column, value_written, value_id, year, published scenario)] of the latest
    published_values_loaded.csv rows loaded into this model's Tech_Adoption."""
    f = C.latest_job_file(root, thr["register_published"])
    out = []
    if f is None:
        return out
    for r in C.read_csv(f):
        if r.get("result") != "loaded":
            continue
        mi = r.get("model_input", "")
        if not mi.startswith(path + "/"):
            continue
        parts = mi[len(path) + 1:].split()
        if len(parts) >= 5 and parts[1] == "Tech_Adoption":
            out.append((parts[2], parts[3], parts[4], r.get("value_written", ""), r["value_id"], r.get("year", ""),
                        r.get("scenario", "")))
    return out


# ------------------------------------------------------------------------------------------------------ R6
def published_targets_exact(model_row, views, ctx, root):
    """R6 (b1 point)."""
    thr = ctx["thr"]
    path = model_row["path"]
    rows = loaded_tech_adoption(root, thr, path)
    if not rows:
        return
    import pandas as pd
    ta = pd.read_excel(C.area(root) / path / "B1_Scenario_Config.xlsx", sheet_name="Tech_Adoption")
    roles = {r["scenario"]: r["role"] for r in C.catalogue(root)}
    seen_rt = set()
    own_year = defaultdict(set)
    for sc, tech, col, val, vid, year, _ in rows:
        sel = ta[(ta["Scenario"].astype(str) == sc) & (ta["Tech_Set"].astype(str) == tech)]
        c2 = dict(ctx, scenario=sc)
        if sel.empty:
            yield row(c2, "R6", FAIL, parameter="Tech_Adoption", technology=tech,
                      message=f"published target {vid} names a Tech_Adoption row that does not exist")
            continue
        r0 = sel.iloc[0]
        if (sc, tech) not in seen_rt:
            seen_rt.add((sc, tech))
            rt = str(r0.get("Restriction_Type", ""))
            if rt.replace(" ", "") != "Min/Max":
                yield row(c2, "R6", FAIL, parameter="Tech_Adoption Restriction_Type", technology=tech,
                          values=f"Restriction_Type {rt}", message=f"published target ({vid}) is not exact: rule E writes "
                          f"it as Min/Max (B1_Scenario_Config.xlsx Tech_Adoption, row {sel.index[0] + 2})")
        if col == "Restriction_Type":
            continue
        cell = r0.get(col) if col in ta.columns else None
        a, b = _num(cell), _num(val)
        same = (a is not None and b is not None and abs(a - b) <= 1e-9 * max(1.0, abs(a))) or \
               (a is None and b is None and str(cell).strip() == str(val).strip())
        if not same:
            yield row(c2, "R6", FAIL, parameter="Tech_Adoption " + col, technology=tech,
                      values=f"sheet {cell} vs loaded {val}",
                      message=f"the Tech_Adoption cell differs from the loaded value of {vid} (row {sel.index[0] + 2})")
        if roles.get(sc) == "ndc":
            own_year[(sc, tech, vid, year)].add(col)
    for (sc, tech, vid, year), cols in sorted(own_year.items()):
        m = re.match(r"(\d{4})", str(year))
        if m and f"v_{m.group(1)}" not in cols:
            yield row(dict(ctx, scenario=sc), "R6", FAIL, parameter="Tech_Adoption", technology=tech, year=m.group(1),
                      values=f"columns {', '.join(sorted(cols))}",
                      message=f"published target {vid} of {m.group(1)} is not in the column of its own year (v_{m.group(1)})")


# ------------------------------------------------------------------------------------------------------ helpers
def _groups(v, tech):
    key = ("_grp", tech)
    if key in v._cache:
        return v._cache[key]
    outs = set()
    for y in v.years:
        outs |= set(v.outputs(tech, y))
    g = [t for t in v.techs if t != tech and any(f in outs for y in v.years[:1] + v.years[-1:]
                                                 for f in v.inputs(t, y))]
    v._cache[key] = g
    return g


def ta_share(v, tech, y, lsf):
    lo = v.explicit("TotalTechnologyAnnualActivityLowerLimit")
    tl = lo.get((tech, y))
    if tl is None:
        return None
    gl = sum(lo.get((g, y), 0.0) for g in _groups(v, tech))
    if gl <= 0:
        return None
    return tl / (lsf * gl)


def capacity(v, tech, y):
    mn = v.explicit("TotalAnnualMinCapacity").get((tech, y))
    mx = v.explicit("TotalAnnualMaxCapacity").get((tech, y), v.default("TotalAnnualMaxCapacity"))
    return mn, mx


def blend_share(lt, country, views, sc, base, fuel, y):
    v = views[sc]
    for tech, spec in lt.tech_map("blend_mixer", country).items():
        if spec[0] == fuel:
            by = v.iar.get((tech, y), {}).get(spec[2])
            if by:
                return max(by.values())
            return 0.0
    group = "gasoline_blend" if fuel == "ethanol" else "diesel_blend"
    emap = lt.emission_map(group, country)
    if base not in views:
        return None
    for tech, emis in emap.items():
        for e in emis:
            a = v.ear.get((tech, y), {}).get(e)
            b = views[base].ear.get((tech, y), {}).get(e)
            if a and b and max(b.values()) > 0:
                return 1.0 - max(a.values()) / max(b.values())
    return None


def renewable_share(lt, v, y):
    pp = tuple(lt.techs("power_plant_prefix"))
    tok = tuple(lt.techs("renewable_token")) + tuple(lt.techs("solar_wind_token")) + tuple(lt.techs("hydro_token"))
    lo = v.explicit("TotalTechnologyAnnualActivityLowerLimit")
    tot = ren = 0.0
    for (t, yy), val in lo.items():
        if yy != y or not t.upper().startswith(pp):
            continue
        tot += val
        if any(k in t.upper() for k in tok):
            ren += val
    return ren / tot if tot > 0 else None


def _released(lt, country, sc, y):
    lever = "energy_emission_reduction_vs_bau"
    return sc in lt.scenario_values(lever, country) and int(y) >= int(lt.controller("cap_start_year", "3"))


# ------------------------------------------------------------------------------------------------------ R9
def published_values_compiled(model_row, views, ctx, root):
    thr = ctx["thr"]
    tol, ctol = thr["r9_share_tol"], thr["r9_capacity_rel_tol"]
    path = model_row["path"]
    lt = _lt(root)
    country = _country(lt, path)
    lsf = _lsf(root)
    base = ctx["base"]
    for sc, tech, col, val, vid, year, _ in loaded_tech_adoption(root, thr, path):
        m = re.fullmatch(r"v_(\d{4})", col)
        want = _num(val)
        if not m or want is None or sc not in views or m.group(1) not in views[sc].years:
            continue
        y = m.group(1)
        got = ta_share(views[sc], tech, y, lsf)
        if got is not None and abs(got - want) > tol:
            yield row(dict(ctx, scenario=sc), "R9", FAIL, parameter="Tech_Adoption share", technology=tech, year=y,
                      values=f"compiled {got:.4f} vs loaded {want:g}",
                      message=f"the compiled share of class output of {tech} in {y} differs from the loaded value "
                              f"{vid} ({col})")
    if country is None:
        return
    for r in C.read_csv(root / "inputs" / "scenarios" / "scenario_values.csv"):
        if r["country"] != country or r["lever"] not in ("storage_capacity", "distributed_capacity"):
            continue
        sc, tech, y = r["scenario"], r["lever_kind"], r["year"]
        if sc not in views or y not in views[sc].years:
            continue
        gw = float(r["value"]) / float(lt.controller("capacity_mw_per_gw", "1"))
        mn, mx = capacity(views[sc], tech, y)
        if mn is None or abs(mn - gw) > ctol * gw or mx is None or abs(mx - gw) > ctol * gw:
            yield row(dict(ctx, scenario=sc), "R9", FAIL, parameter="capacity", technology=tech, year=y,
                      values=f"minimum {mn} maximum {mx} vs published {gw:g} GW",
                      message=f"published capacity {r['value_id']} is not exact in its year (minimum and maximum "
                              f"capacity both equal to it)")
    bf = root / "inputs" / "scenarios" / "blend_shares.csv"
    if bf.exists():
        for r in C.read_csv(bf):
            if r["country"] != country or not r.get("value_id") or r["scenario"] not in views:
                continue
            sc, y = r["scenario"], r["year"]
            if y not in views[sc].years:
                continue
            got = blend_share(lt, country, views, sc, base, r["fuel"], y)
            # the compiled share is the energy share: a share published by volume is converted by the blend rule
            # (lac_tables.blend_shares, heating values of inputs/scenarios/fuel_heating_values.csv)
            want = lt.blend_shares(country, sc, r["fuel"], [int(y)])[0]
            if got is not None and abs(got - want) > tol:
                yield row(dict(ctx, scenario=sc), "R9", FAIL, parameter=f"blend share {r['fuel']}", year=y,
                          values=f"compiled {got:.4f} vs table {want:g}",
                          message=f"the compiled blend share differs from the published value {r['value_id']}")
    if ctx.get("point") == "final":
        for r in C.read_csv(root / "inputs" / "scenarios" / "scenario_values.csv"):
            if r["country"] != country or r["lever"] != "renewable_share" or r["scenario"] not in views:
                continue
            sc, y = r["scenario"], r["year"]
            if y not in views[sc].years or _released(lt, country, sc, y):
                continue
            got = renewable_share(lt, views[sc], y)
            want = float(r["value"])
            # a published share is a floor: where the base scenario already implies more (normal hydrology,
            # LAC_RUN_FIX2), the scenario keeps the base share (Stage 2: the larger of the target and the base)
            got_b = renewable_share(lt, views[base], y) if base in views and base != sc else None
            if got is not None and got > want and got_b is not None and got <= got_b + tol:
                continue
            if got is not None and abs(got - want) > tol:
                yield row(dict(ctx, scenario=sc), "R9", FAIL, parameter="renewable share", year=y,
                          values=f"implied {got:.4f} vs published {want:g}",
                          message=f"the renewable share the activity limits imply differs from {r['value_id']}")


# ------------------------------------------------------------------------------------------------------ R10
def lts_not_below_ndc(model_row, views, ctx, root):
    thr = ctx["thr"]
    tol = thr["r10_tol"]
    lt = _lt(root)
    ndc, lts = lt.scenario("ndc"), lt.scenario("lts")
    if ndc not in views or lts not in views:
        return
    path = model_row["path"]
    country = _country(lt, path)
    lsf = _lsf(root)
    vn, vl = views[ndc], views[lts]
    years = [y for y in vl.years if y in vn.years]
    bad = defaultdict(list)
    techs = sorted({t for sc, t, *_ in loaded_tech_adoption(root, thr, path) if sc == lts})
    for t in techs:
        for y in years:
            a, b = ta_share(vl, t, y, lsf), ta_share(vn, t, y, lsf)
            if a is not None and b is not None and a < b - tol:
                bad[("Tech_Adoption share", t)].append((y, a, b))
    if country is not None:
        caps = {r["lever_kind"] for r in C.read_csv(root / "inputs" / "scenarios" / "scenario_values.csv")
                if r["country"] == country and r["lever"] in ("storage_capacity", "distributed_capacity")}
        for t in sorted(caps):
            for y in years:
                a, b = capacity(vl, t, y)[0], capacity(vn, t, y)[0]
                if a is not None and b is not None and a < b - tol * max(1.0, b):
                    bad[("minimum capacity", t)].append((y, a, b))
        for fuel in ("ethanol", "biodiesel"):
            for y in years:
                a = blend_share(lt, country, views, lts, ctx["base"], fuel, y)
                b = blend_share(lt, country, views, ndc, ctx["base"], fuel, y)
                if a is not None and b is not None and a < b - tol:
                    bad[(f"blend share {fuel}", "")].append((y, a, b))
        if ctx.get("point") == "final":
            for y in years:
                if _released(lt, country, lts, y):
                    continue
                a, b = renewable_share(lt, vl, y), renewable_share(lt, vn, y)
                if a is not None and b is not None and a < b - tol:
                    bad[("renewable share", "")].append((y, a, b))
    for (what, t), items in sorted(bad.items()):
        y, a, b = items[0]
        yield row(dict(ctx, scenario=lts), "R10", FAIL, parameter=what, technology=t, year=y,
                  values=f"LTS {a:.4f} < NDC {b:.4f}",
                  message=f"LTS below NDC in {len(items)} years from {y} (rule E part 6: LTS is never below NDC)")
