"""Normal hydrology (decisions F2 and F3 of 7 December 2026): BAU plant shares after the history years rest on the mean
hydrology of the last ten history years, not on the last history year; drought belongs to the dry hydro case only.

Tables (all values from the national grid operator or regulator of each country, with their sources):
  inputs/history/normal_hydrology_records.csv  country, year, group, value, unit, source_id, locator: generation by
                                               plant group (GWh) and installed hydro capacity at year end (MW) per
                                               year; an Ember cross-check column (ember_value) where Ember has the
                                               same item
  inputs/history/normal_hydrology_sources.csv  source_id, title, publisher, year, url, retrieval_date, sha256
  inputs/history/normal_hydrology_groups.csv   country, record_group, plant_groups: a record group that covers
                                               several plant groups of the model (a fossil thermal total), or a
                                               record group of another name; any other record group is the plant
                                               group of the same name
  inputs/history/normal_hydrology.csv          written by this script (python normal_hydrology.py): per country the
                                               normal hydro capacity factor and the normal share of each other plant
                                               group, and the lowest hydro capacity factor of the record
  inputs/scenarios/dry_hydro_factors.csv       columns operator_* and the factor used (written by this script)

Rules (years from the stage controller: normal_hydrology_first_year and normal_hydrology_last_year, both history):
  hydro capacity factor (y)  = hydro generation (y) / (mid-year hydro capacity (y) x hours of the year), mid-year
                               capacity = mean of the year-end capacity of y and of y - 1 (the year-end capacity of y
                               when y - 1 has none)
  normal hydro capacity factor = mean of the hydro capacity factor over the years of the window
  normal share of a group    = mean over the window of the group's generation over the generation of every plant
                               group but hydro (imports, exports and totals are not plant groups); a year whose
                               groups (hydro included) miss the printed total, or the total less imports, by more than
                               1 percent of it is left out of the mean (a year the record gives in part)
  lowest hydro capacity factor = the smallest yearly hydro capacity factor of the whole record (every year with
                               generation and capacity), with its year; dry factor = lowest / normal

Rule A (decision of 7 December 2026, hub 29), used by stage1_share_analyzer_v16.py and stage2_apply_v2.py for the
plateau years (2025 and 2026) and as the start of the projection after cutoff_year:
  anchor_activity   each power plant's output in anchor_year as BAU holds it in history: the activity the inputs fix
                    for anchor_year (TotalTechnologyAnnualActivityLowerLimit of B1_Output_Params/<BAU>, where the same
                    folder gives an upper limit of at most the lower limit x lower_to_upper_factor), else the output
                    of the Stage 0 BAU solve of the same run in anchor_year (_STAGE0_OUTPUT/STAGE0_SHARES.csv, Gen_PJ)
  hydro_normal_pj   normal hydro capacity factor x the hydro capacity in service in anchor_year (capacity_in_service)
                    x capacity_pj_per_gw_year
  hydro_split       that total among the hydro plants by their anchor_year output (0 for a plant without output);
                    the hydro freeze of every year after history_end_year
  rule_a_shares     the shares of a year with plant generation G: hydro plants hydro_split / G; delta = anchor_year
                    hydro shares summed less the new hydro shares summed; each fossil plant (plant groups of the record
                    group fossil thermal, country all, of the groups table) its anchor_year share plus delta x its part
                    of the fossil anchor_year shares; when delta is negative and larger in size than the fossil shares,
                    the fossil shares go to 0 and the rest is taken from the other non-hydro plants in proportion to
                    their anchor_year shares (also where a country has no fossil anchor_year output); every other
                    plant keeps its anchor_year share. The shares sum to 1.
  A country without normal hydrology keeps its anchor shares (Stage 1).
Rule K (LAC_RUN_FIX4; stage controller row fossil_capacity_factor_floor = anchor_year): a fossil plant whose
anchor-year output is above the output its capacity in service gives at a plateau year's capacity factor (tested with
the capacity factors before the rule) gets, in every year after anchor_year and every time slice, a capacity factor of
at least its anchor_year value (fossil_capacity_factor_floor). A plant that can still give its own anchor-year output
is left as it is, even where its anchor share of a grown generation asks for more (the fill of rule A). output_potential uses the capacity factors after the rule, so rule A, the hydro freeze
and the fill see the potential the solver gets; Stage 3 writes them into every FINAL data file.
An earlier rule (LAC_RUN_FIX2), kept in the code:
  hydro_freeze_pj   per existing hydro plant: normal hydro capacity factor x its capacity in service in anchor_year
                    (ResidualCapacity plus the TotalAnnualMinCapacityInvestment of the years up to anchor_year, of the
                    B1_Output_Params folder of the scenario) x capacity_pj_per_gw_year
Plant groups come from config/scenarios/technology_types.csv group plant_group (first matching row).

Dry factors (write_dry_factors): the operator's factor where the operator record has at least
dry_factor_min_operator_years years (stage controller), else the Ember factor.
"""
from __future__ import annotations

import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT  # noqa: E402

ROOT = LT.ROOT
HIST = ROOT / "inputs" / "history"
HYDRO = "hydro"


def _csv(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def window():
    return (int(LT.controller("normal_hydrology_first_year")), int(LT.controller("normal_hydrology_last_year")))


def hours(y):
    y = int(y)
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    return 8784.0 if leap else 8760.0


def group_map(path=None):
    """{country: {record group: [plant groups]}} of the groups table (rows of country all apply everywhere)."""
    out = defaultdict(dict)
    p = path or HIST / "normal_hydrology_groups.csv"
    if Path(p).exists():
        for r in _csv(p):
            out[r["country"]][r["record_group"]] = r["plant_groups"].split("|")
    return out


def equal_margin():
    """equal_rel_margin of the stage controller: two values computed from the same inputs are equal within this
    share of the value."""
    return float(LT.controller("equal_rel_margin"))


def plant_groups_of(country, record_group, gm=None):
    gm = group_map() if gm is None else gm
    return gm.get(country, {}).get(record_group) or gm.get("all", {}).get(record_group) or [record_group]


def records(path=None):
    """{country: {group: {year: value}}} of the records table (generation in GWh, capacity in MW)."""
    out = defaultdict(lambda: defaultdict(dict))
    for r in _csv(path or HIST / "normal_hydrology_records.csv"):
        if r.get("value", "") == "":
            continue
        out[r["country"]][r["group"]][int(r["year"])] = float(r["value"])
    return out


def capacity_factors(rec):
    """{year: hydro capacity factor} of one country's records (every year with generation and capacity)."""
    gen, cap = rec.get(HYDRO, {}), rec.get("hydro_capacity", {})
    out = {}
    for y, g in sorted(gen.items()):
        if y not in cap:
            continue
        c = (cap[y] + cap[y - 1]) / 2.0 if (y - 1) in cap else cap[y]
        if c > 0:
            out[y] = g * 1000.0 / (c * hours(y))  # GWh x 1000 / (MW x h)
    return out


def build(rec_all, first, last):
    """Rows of normal_hydrology.csv."""
    rows = []
    for c in sorted(rec_all):
        rec = rec_all[c]
        cf = capacity_factors(rec)
        win = [y for y in range(first, last + 1) if y in cf]
        if win:
            rows.append(dict(country=c, item="normal_hydro_capacity_factor", group=HYDRO,
                             value=round(sum(cf[y] for y in win) / len(win), 6), unit="share",
                             years_used="|".join(str(y) for y in win), note="mean of the yearly hydro capacity factors"))
        if cf:
            ylo = min(cf, key=lambda y: (cf[y], y))
            rows.append(dict(country=c, item="lowest_hydro_capacity_factor", group=HYDRO, value=round(cf[ylo], 6),
                             unit="share", years_used="|".join(str(y) for y in sorted(cf)),
                             note=f"lowest year {ylo}"))
    return rows


def table(path=None):
    """{country: {'cf': normal hydro capacity factor, 'lowest': (cf, year)}}."""
    p = path or HIST / "normal_hydrology.csv"
    out = {}
    if not Path(p).exists():
        return out
    for r in _csv(p):
        d = out.setdefault(r["country"], {"cf": None, "lowest": None})
        if r["item"] == "normal_hydro_capacity_factor":
            d["cf"] = float(r["value"])
        elif r["item"] == "lowest_hydro_capacity_factor":
            d["lowest"] = (float(r["value"]), int(r["note"].split()[-1]))
    return {c: d for c, d in out.items() if d["cf"] is not None}


def plant_group(country):
    """tech -> plant group (config/scenarios/technology_types.csv group plant_group, first matching row), or None."""
    rows = [r for r in _csv(ROOT / "config" / "scenarios" / "technology_types.csv")
            if r["group"] == "plant_group" and r["country"] in ("all", country)]

    def f(t):
        u = t.upper()
        for r in rows:
            tok = r["technology"].upper()
            if (r["match"] == "prefix" and u.startswith(tok)) or (r["match"] == "token" and tok in u) or \
                    (r["match"] == "name" and u == tok):
                return r["value"]
        return None
    return f


def _b1(b1_dir, name):
    p = Path(b1_dir) / name
    return _csv(p) if p.exists() else []


def capacity_in_service(b1_dir, techs, year):
    """{tech: GW} in service in year: ResidualCapacity of the year plus TotalAnnualMinCapacityInvestment of the years
    up to it (B1_Output_Params folder of a scenario)."""
    out = defaultdict(float)
    for r in _b1(b1_dir, "ResidualCapacity.csv"):
        if r["TECHNOLOGY"] in techs and int(float(r["YEAR"])) == year:
            out[r["TECHNOLOGY"]] += float(r["Value"])
    for r in _b1(b1_dir, "TotalAnnualMinCapacityInvestment.csv"):
        if r["TECHNOLOGY"] in techs and int(float(r["YEAR"])) <= year and float(r["Value"]) > 0:
            out[r["TECHNOLOGY"]] += float(r["Value"])
    return dict(out)


def hydro_freeze_pj(country, b1_dir, hydro_techs, tab=None):
    """{hydro tech: PJ}: normal hydro capacity factor x capacity in service in anchor_year x capacity_pj_per_gw_year;
    None when the country has no normal hydrology."""
    tab = table() if tab is None else tab
    if country not in tab:
        return None
    anchor = int(LT.controller("anchor_year"))
    pj = float(LT.controller("capacity_pj_per_gw_year", "1"))
    cap = capacity_in_service(b1_dir, set(hydro_techs), anchor)
    return {t: tab[country]["cf"] * cap.get(t, 0.0) * pj for t in hydro_techs}


# ---------------------------------------------------------------------------------------------- rule A (hub 29)
FOSSIL_RECORD_GROUP = "fossil thermal"  # the row of the groups table (country all) that lists the fossil plant groups


def is_hydro(t):
    """A hydro plant as Stage 1 and Stage 2 classify it (a hydro token of technology_types.csv in the name)."""
    u = str(t).upper()
    return any(tok in u for tok in LT.techs("hydro_token"))


def fossil_plants(country, techs):
    """The plants of techs whose plant group is one of the fossil plant groups (not hydro)."""
    fg = set(plant_groups_of("all", FOSSIL_RECORD_GROUP))
    pg = plant_group(country)
    return {t for t in techs if not is_hydro(t) and pg(t) in fg}


def anchor_activity(country, b1_dir, techs, s0_dir=None, year=None, source=None):
    """{tech: PJ} of anchor_year (see the module text). source: a dict that gets 'input' or 'stage0' per tech."""
    year = int(LT.controller("anchor_year")) if year is None else int(year)
    fac = float(LT.controller("lower_to_upper_factor", "3"))
    lo, up = {}, {}
    for name, d in (("TotalTechnologyAnnualActivityLowerLimit.csv", lo), ("TotalTechnologyAnnualActivityUpperLimit.csv", up)):
        for r in _b1(b1_dir, name):
            if int(float(r["YEAR"])) == year:
                d[r["TECHNOLOGY"]] = float(r["Value"])
    s0 = {}
    p = Path(s0_dir or LT.folder("stage0_output")) / "STAGE0_SHARES.csv"
    scen = f"{LT.scenario('base')}_S0"
    if p.exists():
        for r in _csv(p):
            if r["Country"] == country and r["Scenario"] == scen and int(r["Year"]) == year:
                s0[r["Technology"]] = float(r["Gen_PJ"])
    out = {}
    for t in techs:
        a, b = lo.get(t, 0.0), up.get(t)
        if a > 0 and b is not None and b <= a * fac * (1 + equal_margin()):
            out[t] = a
            if source is not None:
                source[t] = "input"
        else:
            out[t] = s0.get(t, 0.0)
            if source is not None:
                source[t] = "stage0"
    return out


def hydro_normal_pj(country, b1_dir, hydro_techs, tab=None):
    """Normal hydro output (PJ): normal hydro capacity factor x hydro capacity in service in anchor_year x
    capacity_pj_per_gw_year; None when the country has no normal hydrology."""
    tab = table() if tab is None else tab
    if country not in tab:
        return None
    anchor = int(LT.controller("anchor_year"))
    pj = float(LT.controller("capacity_pj_per_gw_year", "1"))
    cap = capacity_in_service(b1_dir, set(hydro_techs), anchor)
    return tab[country]["cf"] * sum(cap.get(t, 0.0) for t in hydro_techs) * pj


def hydro_split(total_pj, anchor_pj, hydro_techs):
    """{hydro tech: PJ}: total_pj among the hydro plants by their anchor_year output (0 without output)."""
    h = sum(anchor_pj.get(t, 0.0) for t in hydro_techs)
    return {t: (total_pj * anchor_pj.get(t, 0.0) / h if h > 0 else 0.0) for t in hydro_techs}


def rule_a_shares(total_gen, anchor_pj, hydro_techs, hydro_total_pj, fossil):
    """{tech: share} of a year with plant generation total_gen (rule A, see the module text). anchor_pj: {tech: PJ}
    of anchor_year for every plant; hydro_techs: the hydro plants; hydro_total_pj: the normal hydro output; fossil:
    the fossil plants."""
    a_tot = sum(anchor_pj.values())
    s24 = {t: (v / a_tot if a_tot > 0 else 0.0) for t, v in anchor_pj.items()}
    hyd = [t for t in anchor_pj if t in set(hydro_techs)]
    split = hydro_split(hydro_total_pj, anchor_pj, hyd)
    out = {t: (split[t] / total_gen if total_gen > 0 else s24[t]) for t in hyd}
    if sum(out.values()) > 1.0:  # normal hydro above the whole generation of the year: hydro takes all
        k = 1.0 / sum(out.values())
        out = {t: v * k for t, v in out.items()}
    delta = sum(s24[t] for t in hyd) - sum(out.values())
    fos = [t for t in anchor_pj if t in fossil and t not in out]
    oth = [t for t in anchor_pj if t not in out and t not in fos]
    f24 = sum(s24[t] for t in fos)
    o24 = sum(s24[t] for t in oth)
    for t in oth:
        out[t] = s24[t]
    if delta >= 0 and f24 > 0:
        for t in fos:
            out[t] = s24[t] + delta * s24[t] / f24
    elif delta >= 0:  # no fossil output in anchor_year: the other non-hydro plants take the difference
        for t in fos:
            out[t] = 0.0
        for t in oth:
            out[t] = s24[t] + (delta * s24[t] / o24 if o24 > 0 else 0.0)
    elif -delta <= f24:
        for t in fos:
            out[t] = s24[t] * (1.0 + delta / f24)
    else:
        rest = -delta - f24
        for t in fos:
            out[t] = 0.0
        for t in oth:
            out[t] = max(0.0, s24[t] - (rest * s24[t] / o24 if o24 > 0 else 0.0))
    return out


def output_potential(b1_dir, techs, years, solved_cap=None, anchor=None, cf_after=None):
    """{(tech, year): PJ} the output the capacity in service of a plant can give in a year: capacity x
    CapacityToActivityUnit x sum over time slices of CapacityFactor x YearSplit x AvailabilityFactor (B1_Output_Params
    folder; CapacityFactor and AvailabilityFactor 1 where the folder gives none, held within 0 and 1). Capacity of a
    year: with solved_cap ({tech: GW} solved in anchor_year, the Stage 0 BAU solve of the same run, which holds the
    capacity built in the history years) that capacity less the fall of ResidualCapacity from anchor_year plus the
    TotalAnnualMinCapacityInvestment after anchor_year up to the year; without it ResidualCapacity of the year plus the
    TotalAnnualMinCapacityInvestment of the years up to it. cf_after: {(tech, time slice, year): CapacityFactor} that
    replace the folder's values (rule K, fossil_capacity_factor_floor), so the potential is the one the solver gets."""
    techs, years = set(techs), set(int(y) for y in years)
    anchor = int(LT.controller("anchor_year")) if anchor is None else int(anchor)
    ys = defaultdict(dict)
    for r in _b1(b1_dir, "YearSplit.csv"):
        ys[int(float(r["YEAR"]))][r["TIMESLICE"]] = float(r["Value"])
    cf = defaultdict(dict)
    for r in _b1(b1_dir, "CapacityFactor.csv"):
        if r["TECHNOLOGY"] in techs:
            cf[(r["TECHNOLOGY"], int(float(r["YEAR"])))][r["TIMESLICE"]] = min(max(float(r["Value"]), 0.0), 1.0)
    for (t, sl, y), v in (cf_after or {}).items():
        if t in techs:
            cf[(t, int(y))][sl] = min(max(float(v), 0.0), 1.0)
    af = {(r["TECHNOLOGY"], int(float(r["YEAR"]))): min(max(float(r["Value"]), 0.0), 1.0)
          for r in _b1(b1_dir, "AvailabilityFactor.csv") if r["TECHNOLOGY"] in techs}
    cau = {r["TECHNOLOGY"]: float(r["Value"]) for r in _b1(b1_dir, "CapacityToActivityUnit.csv")
           if r["TECHNOLOGY"] in techs}
    res = defaultdict(float)
    for r in _b1(b1_dir, "ResidualCapacity.csv"):
        if r["TECHNOLOGY"] in techs:
            res[(r["TECHNOLOGY"], int(float(r["YEAR"])))] += float(r["Value"])
    mci = defaultdict(float)
    for r in _b1(b1_dir, "TotalAnnualMinCapacityInvestment.csv"):
        if r["TECHNOLOGY"] in techs and float(r["Value"]) > 0:
            mci[(r["TECHNOLOGY"], int(float(r["YEAR"])))] += float(r["Value"])
    out = {}
    for t in techs:
        for y in years:
            if solved_cap is not None:
                cap = solved_cap.get(t, 0.0) - max(0.0, res.get((t, anchor), 0.0) - res.get((t, y), 0.0)) +                     sum(v for (tt, yy), v in mci.items() if tt == t and anchor < yy <= y)
            else:
                cap = res.get((t, y), 0.0) + sum(v for (tt, yy), v in mci.items() if tt == t and yy <= y)
            sl = ys.get(y, {"All": 1.0})
            f = sum(cf.get((t, y), {}).get(sl_k, 1.0) * w for sl_k, w in sl.items())
            out[(t, y)] = max(0.0, cap) * cau.get(t, 1.0) * f * af.get((t, y), 1.0)
    return out


# ---------------------------------------------------------------------------------------------- rule K (LAC_RUN_FIX4)
RULE_K_KEY = "fossil_capacity_factor_floor"  # stage controller row; value anchor_year switches the rule on


def rule_k_on():
    """True when the stage controller row fossil_capacity_factor_floor (country all) holds anchor_year."""
    try:
        return str(LT.controller(RULE_K_KEY)).strip() == "anchor_year"
    except KeyError:
        return False


def capacity_factor_cells(b1_dir, techs):
    """{(tech, time slice, year): CapacityFactor} of a B1_Output_Params folder, as the folder gives them."""
    techs = set(techs)
    return {(r["TECHNOLOGY"], r["TIMESLICE"], int(float(r["YEAR"]))): float(r["Value"])
            for r in _b1(b1_dir, "CapacityFactor.csv") if r["TECHNOLOGY"] in techs}


def rule_k(anchor_pj, fossil, potential, cf_cells, anchor, years):
    """Rule K on given values: {(tech, time slice, year): CapacityFactor after the rule} for every fossil plant whose
    anchor-year output anchor_pj[t] is above its potential {(tech, y): PJ} in some year y of years, every time slice
    of cf_cells and every year after anchor: the larger of the cell and the anchor-year cell of the same time slice.
    (LAC_RUN_FIX4 step 6: the first form tested the anchor share of the year's generation; it also caught a plant
    whose own output fits its capacity but whose share of a grown generation does not, and the higher factor then
    made new capacity of that plant cheaper per PJ in every later year.)"""
    out = {}
    for t in sorted(fossil):
        a = anchor_pj.get(t, 0.0)
        if a <= 0 or not any(a > potential.get((t, y), 0.0) * (1 + equal_margin()) for y in years):
            continue
        base = {sl: v for (tt, sl, y), v in cf_cells.items() if tt == t and y == anchor}
        for (tt, sl, y), v in cf_cells.items():
            if tt == t and y > anchor and sl in base:
                out[(t, sl, y)] = max(v, base[sl])
    return out


def fossil_capacity_factor_floor(country, b1_dir, techs, s0_dir=None, s0_output=None, tab=None):
    """Rule K (LAC_RUN_FIX4; switched on by the stage controller row fossil_capacity_factor_floor = anchor_year): a
    fossil plant whose anchor-year output is above the output its capacity in service gives at a plateau year's
    capacity factor gets, in every year after anchor_year and every time slice, a capacity factor of at least its
    anchor_year value. The condition is tested with the capacity factors before the rule; every value comes from the
    B1_Output_Params folder b1_dir of the base scenario and the Stage 0 BAU solve of the same run (anchor activity,
    the 2024 capacity of the potential). techs: the plants of the country's shares. Returns
    {(tech, time slice, year): CapacityFactor after the rule} of the plants under the rule, every year after
    anchor_year (cells equal to the folder's value included); {} when the rule is off or the country has no normal
    hydrology (no rule A). Stage 3 writes these values into every FINAL data file."""
    tab = table() if tab is None else tab
    if not rule_k_on() or country not in tab:
        return {}
    techs = sorted(techs)
    anchor = int(LT.controller("anchor_year"))
    years = [int(y) for y in LT.controller_list("plateau_years", "1")]
    a = anchor_activity(country, b1_dir, techs, s0_dir)
    fos = fossil_plants(country, techs)
    base = LT.scenario("base")
    out_file = s0_output or Path(b1_dir).parent.parent / "Executables" / f"{base}_S0_0" / f"{base}_S0_0_output.txt"
    cap = solved_capacity(out_file, techs, anchor)
    pot = output_potential(b1_dir, fos, years, cap if cap else None, anchor)
    return rule_k(a, fos, pot, capacity_factor_cells(b1_dir, fos), anchor, years)


def solved_capacity(output_file, techs, year):
    """{tech: GW} TotalCapacityAnnual of year in a solved output file (stage3_results.parse_glpk_output); {} when
    the file is absent."""
    if not Path(output_file).exists():
        return {}
    key = str(Path(output_file).resolve())
    if key not in _CAP_CACHE:
        from stage3_results import parse_glpk_output
        _CAP_CACHE[key] = parse_glpk_output(Path(key), ["TotalCapacityAnnual"])["TotalCapacityAnnual"]
    techs = set(techs)
    out = {}
    for k, v in _CAP_CACHE[key]:
        if k[1] in techs and int(k[2]) == int(year):
            out[k[1]] = out.get(k[1], 0.0) + float(v)
    return out


_CAP_CACHE = {}  # solved output file -> TotalCapacityAnnual rows (read once per run of a stage)


def rule_a_capped(shares, total_gen, anchor_pj, hydro_techs, fossil, potential):
    """Rule A within the output the capacity in service can give (LAC_RUN_FIX3, check X12): a hydro plant gives at most
    its potential (the hydro below normal is a larger difference for the fossil plants); a fossil plant at most the
    larger of its potential and its anchor-year share of the year's generation; the part of the fossil difference the
    fossil plants cannot give goes to the fossil plants with room in proportion to their room, then to the hydro plants
    with room, then to the other non-hydro plants in proportion to their anchor-year shares. shares: rule_a_shares of
    the year; potential: {tech: PJ} of the year. Returns the shares (sum 1)."""
    if total_gen <= 0:
        return dict(shares)
    a_tot = sum(anchor_pj.values())
    s24 = {t: (v / a_tot if a_tot > 0 else 0.0) for t, v in anchor_pj.items()}
    out = dict(shares)
    hyd = [t for t in out if t in set(hydro_techs)]
    cap = {t: potential.get(t, 0.0) / total_gen for t in out}
    over = 0.0
    for t in hyd:
        if out[t] > cap[t]:
            over += out[t] - cap[t]
            out[t] = cap[t]
    fos = [t for t in out if t in fossil and t not in hyd]
    fcap = {t: max(cap[t], s24.get(t, 0.0)) for t in fos}
    if fos and over > 0:  # the hydro shortfall is more fossil difference, in proportion to the anchor shares
        f24 = sum(s24.get(t, 0.0) for t in fos)
        for t in fos:
            out[t] += over * (s24.get(t, 0.0) / f24 if f24 > 0 else 1.0 / len(fos))
        over = 0.0
    for t in fos:
        if out[t] > fcap[t]:
            over += out[t] - fcap[t]
            out[t] = fcap[t]
    for group, room_of in ((fos, fcap), (hyd, cap)):
        while over > 1e-12:
            room = {t: room_of[t] - out[t] for t in group if room_of[t] - out[t] > 1e-12}
            if not room:
                break
            tot = sum(room.values())
            give = min(over, tot)
            for t, r in room.items():
                out[t] += give * r / tot
            over -= give
    if over > 1e-12:
        oth = [t for t in out if t not in fos and t not in hyd]
        o24 = sum(s24.get(t, 0.0) for t in oth)
        for t in oth:
            out[t] += over * (s24.get(t, 0.0) / o24 if o24 > 0 else 1.0 / len(oth))
    return out


def rule_a_fixed(base, fixed, fossil):
    """{tech: share}: the shares base of a year with the shares of fixed ({tech: share}, a correction row) set, the
    difference going the rule A way: to the fossil plants in proportion to their shares in base; when the fixed plants
    take more than the fossil shares give, the fossil shares go to 0 and the rest comes from the other plants in
    proportion (also where there is no fossil share). Used by stage2_apply_v2.py for a correction row of a plateau
    year."""
    out = dict(base)
    out.update(fixed)
    diff = sum(base.get(t, 0.0) for t in fixed) - sum(fixed.values())  # > 0: the others gain
    fos = [t for t in base if t in fossil and t not in fixed]
    oth = [t for t in base if t not in fixed and t not in fos]
    f = sum(base[t] for t in fos)
    o = sum(base[t] for t in oth)
    if diff >= 0 and f > 0:
        for t in fos:
            out[t] = base[t] + diff * base[t] / f
    elif diff >= 0:
        for t in oth:
            out[t] = base[t] + (diff * base[t] / o if o > 0 else 0.0)
    elif -diff <= f:
        for t in fos:
            out[t] = base[t] * (1.0 + diff / f)
    else:
        rest = -diff - f
        for t in fos:
            out[t] = 0.0
        for t in oth:
            out[t] = max(0.0, base[t] - (rest * base[t] / o if o > 0 else 0.0))
    return out


def rule_a_inputs(country, b1_bau, techs, s0_dir=None, tab=None, source=None, s0_output=None):
    """(anchor_pj, hydro plants, hydro freeze {tech: PJ}, normal hydro PJ, fossil plants, potential {(tech, year): PJ}
    of the plateau years) of a country with normal hydrology, or None without it. b1_bau: B1_Output_Params/<BAU> of
    the country's model; s0_output: the solved Stage 0 BAU output file of the same run (the 2024 capacity of the
    potential; default Executables/<BAU>_S0_0 beside b1_bau). The hydro freeze of the years after cutoff_year is the
    normal hydro output split by the anchor-year output, each plant at most its potential of cutoff_year."""
    tab = table() if tab is None else tab
    if country not in tab:
        return None
    techs = sorted(techs)
    a = anchor_activity(country, b1_bau, techs, s0_dir, source=source)
    hyd = [t for t in techs if is_hydro(t)]
    tot = hydro_normal_pj(country, b1_bau, hyd, tab)
    base = LT.scenario("base")
    out_file = s0_output or Path(b1_bau).parent.parent / "Executables" / f"{base}_S0_0" / f"{base}_S0_0_output.txt"
    anchor = int(LT.controller("anchor_year"))
    cap = solved_capacity(out_file, techs, anchor)
    years = [int(y) for y in LT.controller_list("plateau_years", "1")]
    # rule K (LAC_RUN_FIX4): the potential uses the capacity factors after the rule, the ones the solver gets
    kf = fossil_capacity_factor_floor(country, b1_bau, techs, s0_dir, out_file, tab)
    pot = output_potential(b1_bau, techs, years, cap if cap else None, anchor, cf_after=kf)
    cut = int(LT.controller("cutoff_year", "1"))
    freeze = {t: min(v, pot.get((t, cut), v)) for t, v in hydro_split(tot, a, hyd).items()}
    return a, hyd, freeze, tot, fossil_plants(country, techs), pot


def rule_a_year(ra, total_gen, year, fixed=None):
    """{tech: share} of a plateau year: rule_a_shares within the output potential (rule_a_capped), then a correction
    row of the year set the rule A way (rule_a_fixed, fixed: {tech: share}). ra: the tuple of rule_a_inputs."""
    a, hyd, freeze, tot, fos, pot = ra
    sh = rule_a_shares(total_gen, a, hyd, tot, fos)
    sh = rule_a_capped(sh, total_gen, a, hyd, fos, {t: pot.get((t, int(year)), 0.0) for t in a})
    if fixed:
        sh = rule_a_fixed(sh, fixed, fos)
    return sh


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write_dry_factors(tab, rows, path=None):
    """Adds to inputs/scenarios/dry_hydro_factors.csv the operator record columns and the factor used: the operator's
    where its record has at least dry_factor_min_operator_years years (LAC_RUN_FIX3: the longer record decides), else
    the Ember factor; the Ember columns stay as they are."""
    p = Path(path or ROOT / "inputs" / "scenarios" / "dry_hydro_factors.csv")
    min_years = int(float(LT.controller("dry_factor_min_operator_years")))
    old = _csv(p)
    info = {}
    for r in rows:
        info.setdefault(r["country"], {})[r["item"]] = r
    out = []
    for r in old:
        c = r["country"]
        n = info.get(c, {}).get("normal_hydro_capacity_factor")
        lo = info.get(c, {}).get("lowest_hydro_capacity_factor")
        e_factor = r.get("ember_factor") or r.get("factor")
        new = {k: v for k, v in r.items() if not k.startswith("operator_") and k not in ("factor", "ember_factor",
                                                                                       "factor_used_record")}
        new["ember_factor"] = e_factor
        if n and lo:
            yrs = lo["years_used"].split("|")
            new["operator_years_used"] = f"{yrs[0]}-{yrs[-1]}"
            new["operator_number_of_years"] = len(yrs)
            new["operator_normal_capacity_factor"] = n["value"]
            new["operator_lowest_capacity_factor"] = lo["value"]
            new["operator_lowest_year"] = lo["note"].split()[-1]
            new["operator_factor"] = round(float(lo["value"]) / float(n["value"]), 4)
            if len(yrs) >= min_years:
                new["factor"] = new["operator_factor"]
                new["factor_used_record"] = "operator"
            else:
                new["factor"] = e_factor
                new["factor_used_record"] = "Ember"
        else:
            for k in ("operator_years_used", "operator_number_of_years", "operator_normal_capacity_factor",
                      "operator_lowest_capacity_factor", "operator_lowest_year", "operator_factor"):
                new[k] = ""
            new["factor"] = e_factor
            new["factor_used_record"] = "Ember"
        out.append(new)
    fields = list(out[0])
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)


# ------------------------------------------------------------------------------------- tables of the run (results/)
def _write_rows(path, rows, fields=None):
    fields = fields or (list(rows[0]) if rows else ["none"])
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(Path(path).name, len(rows), flush=True)


def _stage2_sheet(root, name):
    import pandas as pd
    return pd.read_excel(Path(root) / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx", sheet_name=name)


def _b1_of(root, country, scenario):
    return Path(root) / LT.folder_rel("areas") / country / LT.country_value(country, "model_dir") / \
        "B1_Output_Params" / scenario


def rule_k_rows(root=ROOT):
    """capacity_factor_floor.csv (every cell rule K changes: country, model, plant, year, time slice, value before,
    value after) and cf_floor_plants.csv (every fossil plant with the values of the condition, per plateau year), from
    the B1_Output_Params folder of the base scenario, the Stage 0 output of the run and the plants of the base
    scenario in the Stage 2 controller (the set Stage 3 passes)."""
    base = LT.scenario("base")
    anchor = int(LT.controller("anchor_year"))
    years = [int(y) for y in LT.controller_list("plateau_years", "1")]
    lo = _stage2_sheet(root, "CURRENT_LOWER")
    s0 = Path(root) / LT.folder_rel("stage0_output")
    rows, prow = [], []
    for c in sorted(LT.countries()):
        techs = sorted(set(lo[(lo.Country == c) & (lo.Scenario == base)].Tech))
        if not techs:
            continue
        mdir = LT.country_value(c, "model_dir")
        b1 = _b1_of(root, c, base)
        kf = fossil_capacity_factor_floor(c, b1, techs, s0)
        fos = fossil_plants(c, techs)
        cells = capacity_factor_cells(b1, fos)
        a = anchor_activity(c, b1, techs, s0)
        a_tot = sum(a.values())
        eg = s0 / c / f"EMPIRICAL_GEN__{c}__{base}_S0.csv"
        gen = {int(float(r["Year"])): float(r["Empirical_Gen_PJ"]) for r in _csv(eg)} if eg.exists() else {}
        out_file = b1.parent.parent / "Executables" / f"{base}_S0_0" / f"{base}_S0_0_output.txt"
        cap = solved_capacity(out_file, techs, anchor)
        pot = output_potential(b1, fos, years, cap if cap else None, anchor)
        eps = equal_margin()
        for t in sorted(fos):
            s24 = a.get(t, 0.0) / a_tot if a_tot else 0.0
            under = any(k[0] == t for k in kf)
            n = sum(1 for k, v in kf.items() if k[0] == t and abs(v - cells[k]) > eps * max(1.0, abs(cells[k])))
            for y in years:
                prow.append(dict(country=c, model=mdir, plant=t, year=y, anchor_output_pj=round(a.get(t, 0.0), 4),
                                 anchor_share=round(s24, 6), generation_pj=round(gen.get(y, 0.0), 4),
                                 share_x_generation_pj=round(s24 * gen.get(y, 0.0), 4),
                                 potential_before_pj=round(pot.get((t, y), 0.0), 4),
                                 under_rule="yes" if under else "no", cells_changed=n))
        for (t, sl, y), v in sorted(kf.items()):
            b = cells[(t, sl, y)]
            if abs(v - b) > eps * max(1.0, abs(b)):
                rows.append(dict(country=c, model=mdir, plant=t, year=y, time_slice=sl, value_before=b,
                                 value_after=v))
    return rows, prow


def rule_a_rows(root=ROOT):
    """rule_a_shares.csv: the base scenario, every power plant of the energy models, the plateau years: anchor
    activity (PJ) and its source (input or stage0), anchor share, rule A share, and the Stage 2 share and lower limit
    of the run."""
    base = LT.scenario("base")
    plateau = [int(y) for y in LT.controller_list("plateau_years", "1")]
    ts, cl = _stage2_sheet(root, "TARGET_SHARES"), _stage2_sheet(root, "CURRENT_LOWER")
    models = {r["path"]: r["model"] for r in _csv(Path(root) / "config" / "gates" / "models.csv")}

    def lookup(df, c, t, y):
        r = df[(df["Country"] == c) & (df["Scenario"] == base) & (df["Tech"] == t)]
        return float(r.iloc[0][y]) if not r.empty else None
    corr = {}  # (country, tech, year) -> share of a kept correction row of the base scenario
    for f in sorted((Path(root) / LT.folder_rel("stage2_corrections")).glob("*.csv")):
        with open(f, encoding="utf-8", errors="replace", newline="") as fh:
            for rr in csv.reader(fh):
                if not rr or rr[0].startswith("#") or rr[0] == "Country" or len(rr) < 5 or rr[1] != base:
                    continue
                try:
                    y = int(float(rr[3]))
                except ValueError:
                    continue
                if y in plateau:
                    corr[(rr[0], rr[2], y)] = float(rr[4]) / 100.0
    rows = []
    tab = table()
    for c in LT.countries():
        mo = models[LT.model_path(c)]
        techs = sorted(set(ts[(ts["Country"] == c) & (ts["Scenario"] == base)]["Tech"]))
        src = {}
        ra = rule_a_inputs(c, _b1_of(root, c, base), techs, Path(root) / LT.folder_rel("stage0_output"), tab, src)
        a_pj, hyd, freeze, htot, fos, pot = ra
        a_tot = sum(a_pj.values())
        gen = {int(r["Year"]): float(r["Empirical_Gen_PJ"]) for r in
               _csv(Path(root) / LT.folder_rel("stage0_output") / c / f"EMPIRICAL_GEN__{c}__{base}_S0.csv")}
        pgf = plant_group(c)
        for y in plateau:
            fixed = {t: v for (cc, t, yy), v in corr.items() if cc == c and yy == y}
            sh = rule_a_year(ra, gen.get(y, 0.0), y, fixed)
            for t in techs:
                rows.append(dict(country=c, model=mo, plant=t, plant_group=pgf(t) or "other",
                                 kind="hydro" if t in hyd else "fossil" if t in fos else "other", year=y,
                                 anchor_pj=round(a_pj.get(t, 0.0), 6), anchor_source=src.get(t, ""),
                                 anchor_share=round(a_pj.get(t, 0.0) / a_tot, 6) if a_tot else "",
                                 stage0_generation_pj=round(gen.get(y, 0.0), 4), normal_hydro_pj=round(htot, 4),
                                 rule_a_share_uncapped=round(rule_a_shares(gen.get(y, 0.0), a_pj, hyd, htot,
                                                                           fos).get(t, 0.0), 6),
                                 output_potential_pj=round(pot.get((t, y), 0.0), 4),
                                 rule_a_share=round(sh.get(t, 0.0), 6),
                                 stage2_share=lookup(ts, c, t, y), stage2_lower_pj=lookup(cl, c, t, y)))
    return rows


def write_tables(out_dir, root=ROOT):
    """capacity_factor_floor.csv, cf_floor_plants.csv and rule_a_shares.csv of the run into out_dir."""
    out_dir = Path(out_dir)
    cells, plants = rule_k_rows(root)
    _write_rows(out_dir / "capacity_factor_floor.csv", cells,
                ["country", "model", "plant", "year", "time_slice", "value_before", "value_after"])
    _write_rows(out_dir / "cf_floor_plants.csv", plants)
    _write_rows(out_dir / "rule_a_shares.csv", rule_a_rows(root))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["tables"]:  # python normal_hydrology.py tables <out folder>
        write_tables(argv[1])
        return
    first, last = window()
    rec = records()
    rows = build(rec, first, last)
    with open(HIST / "normal_hydrology.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["country", "item", "group", "value", "unit", "years_used", "note"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    write_dry_factors(table(), rows)
    print("normal_hydrology.csv", len(rows), "rows; dry_hydro_factors.csv updated")


if __name__ == "__main__":
    main()
