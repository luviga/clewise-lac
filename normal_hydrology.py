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

Used by stage1_share_analyzer_v16.py and stage2_apply_v2.py for every year after history_end_year:
  hydro_freeze_pj   per existing hydro plant: normal hydro capacity factor x its capacity in service in anchor_year
                    (ResidualCapacity plus the TotalAnnualMinCapacityInvestment of the years up to anchor_year, of the
                    B1_Output_Params folder of the scenario) x capacity_pj_per_gw_year
  normal_shares     the shares of every power plant in a year with total plant generation G: hydro plants
                    hydro_freeze_pj / G; the rest of the generation shared among the other plant groups by their
                    normal shares (a group the model has no plant for gives its share to the others in proportion),
                    and inside a group among its plants by their anchor_year proportions (equally among the plants
                    of the group with history generation when the group had none in anchor_year); a plant of no
                    plant group of the records keeps its anchor_year share.
Plant groups come from config/scenarios/technology_types.csv group plant_group (first matching row).
"""
from __future__ import annotations

import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lac_tables as LT  # noqa: E402

ROOT = Path(__file__).resolve().parent
HIST = ROOT / "inputs" / "history"
NOT_PLANT = {"imports", "exports", "total_generation", "hydro_capacity", "other"}
HYDRO = "hydro"
COMPLETE_TOL = 0.01  # a year enters the shares when its groups make up the printed total within this share of it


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


def plant_groups_of(country, record_group, gm=None):
    gm = group_map() if gm is None else gm
    return gm.get(country, {}).get(record_group) or gm.get("all", {}).get(record_group) or [record_group]


def _is_plant_record(country, g, gm):
    return g != HYDRO and (g not in NOT_PLANT or g in gm.get(country, {}) or g in gm.get("all", {}))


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
    gm = group_map()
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
        groups = [g for g in rec if _is_plant_record(c, g, gm)]
        # a record group mapped to one plant group is counted with that plant group
        target = {}
        for g in groups:
            pgs = plant_groups_of(c, g, gm)
            target[g] = pgs[0] if len(pgs) == 1 else g
        keys = sorted(set(target.values()))
        shares = defaultdict(list)
        used, left = [], []
        tot_rec = rec.get("total_generation", {})
        for y in range(first, last + 1):
            vals = defaultdict(float)
            for g in groups:
                vals[target[g]] += rec[g].get(y, 0.0)
            tot = sum(vals.values())
            if tot <= 0:
                continue
            if y in tot_rec:  # a year whose groups do not make up the printed total (with or without imports) is left out
                whole = tot + rec.get(HYDRO, {}).get(y, 0.0)
                imp = rec.get("imports", {}).get(y, 0.0)
                if min(abs(whole - tot_rec[y]), abs(whole + imp - tot_rec[y])) > COMPLETE_TOL * tot_rec[y]:
                    left.append(y)
                    continue
            used.append(y)
            for k in keys:
                shares[k].append(vals[k] / tot)
        for k in keys:
            if used:
                rows.append(dict(country=c, item="normal_share", group=k,
                                 value=round(sum(shares[k]) / len(used), 6), unit="share of non-hydro generation",
                                 years_used="|".join(str(y) for y in used),
                                 note="mean of the yearly shares of the generation of the plant groups other than hydro"
                                      + (f"; left out (groups short of the printed total): "
                                         f"{' '.join(str(y) for y in left)}" if left else "")))
    return rows


def table(path=None):
    """{country: {'cf': normal hydro capacity factor, 'shares': {group: share}, 'lowest': (cf, year)}}."""
    p = path or HIST / "normal_hydrology.csv"
    out = {}
    if not Path(p).exists():
        return out
    for r in _csv(p):
        d = out.setdefault(r["country"], {"cf": None, "shares": {}, "lowest": None})
        if r["item"] == "normal_hydro_capacity_factor":
            d["cf"] = float(r["value"])
        elif r["item"] == "normal_share":
            d["shares"][r["group"]] = float(r["value"])
        elif r["item"] == "lowest_hydro_capacity_factor":
            d["lowest"] = (float(r["value"]), int(r["note"].split()[-1]))
    return {c: d for c, d in out.items() if d["cf"] is not None and d["shares"]}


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


def normal_shares(country, total_gen, freeze, anchor_shares, history_shares, tab=None, log=None):
    """{tech: share} of one year (see the module text). total_gen: plant generation of the year (PJ); freeze:
    {hydro tech: PJ}; anchor_shares: {tech: share of anchor_year}; history_shares: {(tech, year): share} of the
    history years. log: a list that gets one text per group without a plant."""
    tab = table() if tab is None else tab
    gm = group_map()
    pg0 = plant_group(country)
    rg_of = {}
    for rg in tab[country]["shares"]:
        for g in plant_groups_of(country, rg, gm):
            rg_of[g] = rg

    def pg(t):  # the record group of a plant
        return rg_of.get(pg0(t))
    techs = sorted(anchor_shares)
    out = {}
    h = {t: (freeze.get(t, 0.0) / total_gen if total_gen > 0 else 0.0) for t in freeze}
    out.update(h)
    others = [t for t in techs if t not in freeze]
    loose = [t for t in others if pg(t) not in tab[country]["shares"]]
    for t in loose:
        out[t] = anchor_shares.get(t, 0.0)
    rest = max(0.0, 1.0 - sum(h.values()) - sum(out[t] for t in loose))
    by_g = defaultdict(list)
    for t in others:
        if t not in loose:
            by_g[pg(t)].append(t)
    gsh = {g: s for g, s in tab[country]["shares"].items() if by_g.get(g)}
    for g, s in tab[country]["shares"].items():
        if s > 0 and not by_g.get(g) and log is not None:
            log.append(f"{country}: plant group {g} (normal share {s:g}) has no plant in the model; its share goes to "
                       f"the other groups in proportion")
    gs = sum(gsh.values())
    for g, members in by_g.items():
        share_g = rest * gsh.get(g, 0.0) / gs if gs > 0 else 0.0
        a = {t: anchor_shares.get(t, 0.0) for t in members}
        if sum(a.values()) <= 0:
            had = [t for t in members if any(v > 0 for (tt, y), v in history_shares.items() if tt == t)]
            a = {t: (1.0 if t in had else 0.0) for t in members} if had else {t: 1.0 for t in members}
        tot = sum(a.values())
        for t in members:
            out[t] = share_g * a[t] / tot if tot > 0 else 0.0
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write_dry_factors(tab, rows, path=None):
    """Adds to inputs/scenarios/dry_hydro_factors.csv the operator record columns and the factor used (the
    operator's where both records exist); the Ember columns stay as they are."""
    p = Path(path or ROOT / "inputs" / "scenarios" / "dry_hydro_factors.csv")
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
            new["factor"] = new["operator_factor"]
            new["factor_used_record"] = "operator"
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


def main(argv=None):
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
