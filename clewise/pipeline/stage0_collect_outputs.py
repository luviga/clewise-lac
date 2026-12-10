#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
STAGE 0: Collect Outputs and Compute Empirical Denominators
=============================================================
Run from: MODELS_LAC_4/   (after stage0_run_all.bat completes)

Usage:
  python stage0_collect_outputs.py [--countries Ecuador Jamaica]
"""

import os, sys, argparse, re
from pathlib import Path
import pandas as pd
import numpy as np

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT

MODELS_LAC_ROOT = "./"
OUTPUT_DIR = LT.folder_rel("stage0_output")
SUFFIX = "_S0"
SOURCE_SCENARIOS = LT.scenarios()
PP_PREFIXES = tuple(LT.techs("power_plant_prefix"))  # Must match Stage 1's PWR_PREFIXES
ELEC_FUEL_PATTERNS = LT.fuels("electricity_fuel_token")
TD_PATTERNS = LT.techs("transmission_distribution_token")

COUNTRY_CONFIG = LT.country_table("model_dir")

def is_pp(t): return str(t).upper().startswith(PP_PREFIXES)
def read_csv(d, f):
    p = d / f
    return pd.read_csv(p) if p.exists() else None


def parse_glpk_output(path):
    """
    Parse GLPK old-style -o output. Format is pairs of lines:
      Line N:    <num> <VarName>[<idx1>,<idx2>,...]\n
      Line N+1:                     <status>  <activity>  <lower>  <upper>
    B1's data_processor reads these with step=2, extracting the variable
    name from line N and the activity value from line N+1.

    TotalTechnologyAnnualActivity indices: [region, tech, year]
    or sometimes [region, mode, tech, year] — we handle both.
    """
    rows = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    # Find the column section
    col_start = None
    col_end = None
    for i, line in enumerate(lines):
        if "No. Column name" in line and "Activity" in line:
            col_start = i + 2  # skip header + separator line
        if col_start and i > col_start and line.strip().startswith("End of output"):
            col_end = i
            break

    if col_start is None:
        # Try alternate: just scan all lines
        col_start = 0
        col_end = len(lines)

    # Parse pairs of lines
    i = col_start
    while i < (col_end or len(lines)) - 1:
        line1 = lines[i]
        line2 = lines[i + 1] if i + 1 < len(lines) else ""

        # Check if line1 contains a variable with brackets
        if "TotalTechnologyAnnualActivity[" in line1:
            # Extract variable and indices from line1
            bracket_match = re.search(r"TotalTechnologyAnnualActivity\[([^\]]+)\]", line1)
            if bracket_match:
                indices = bracket_match.group(1).split(",")

                # Extract activity value from line2
                parts2 = line2.split()
                activity = None
                if len(parts2) >= 2:
                    # parts2 looks like: ['BS', '0.75291', '0', ''] or ['*', '5.123', '0']
                    # The activity is typically the second non-empty element
                    for p in parts2:
                        try:
                            val = float(p)
                            if activity is None:
                                activity = val
                                break
                        except ValueError:
                            continue

                if activity is not None and activity != 0:
                    # Parse indices: [region, tech, year] or [region, mode, tech, year]
                    if len(indices) == 3:
                        region, tech, year = indices[0].strip(), indices[1].strip(), indices[2].strip()
                    elif len(indices) == 4:
                        region, _mode, tech, year = [x.strip() for x in indices]
                    else:
                        i += 2
                        continue

                    try:
                        rows.append({
                            "REGION": region,
                            "TECHNOLOGY": tech,
                            "YEAR": int(year),
                            "Value": float(activity),
                        })
                    except ValueError:
                        pass

            i += 2
            continue

        # Also capture ProductionByTechnologyAnnual as fallback
        if "ProductionByTechnologyAnnual[" in line1:
            bracket_match = re.search(r"ProductionByTechnologyAnnual\[([^\]]+)\]", line1)
            if bracket_match:
                indices = bracket_match.group(1).split(",")
                parts2 = line2.split()
                activity = None
                for p in parts2:
                    try:
                        activity = float(p)
                        break
                    except ValueError:
                        continue
                # indices: [region, tech, fuel, year] typically
                # We'll skip this for now, TotalTechnologyAnnualActivity is primary

        i += 2  # Always step by 2 in the column section

    return pd.DataFrame(rows)


def get_elec_demand(b1_dir, scenario):
    df = read_csv(b1_dir / scenario, "SpecifiedAnnualDemand.csv")
    if df is None or "FUEL" not in df.columns: return pd.Series(dtype=float)
    d = df[df["FUEL"].astype(str).str.contains("|".join(ELEC_FUEL_PATTERNS), case=False, na=False)].copy()
    if d.empty: return pd.Series(dtype=float)
    d["YEAR"] = pd.to_numeric(d["YEAR"], errors="coerce").astype(int)
    return d.groupby("YEAR")["Value"].sum().sort_index()

def get_loss(b1_dir, scenario, years):
    result = pd.Series(1.0, index=years, dtype=float)
    iar = read_csv(b1_dir / scenario, "InputActivityRatio.csv")
    oar = read_csv(b1_dir / scenario, "OutputActivityRatio.csv")
    if iar is None or oar is None: return result
    all_t = set(iar["TECHNOLOGY"].astype(str).unique()) if "TECHNOLOGY" in iar.columns else set()
    td = [t for t in all_t if any(p.upper() in t.upper() for p in TD_PATTERNS)]
    for tech in td:
        i = iar[iar["TECHNOLOGY"].astype(str)==tech].copy()
        o = oar[oar["TECHNOLOGY"].astype(str)==tech].copy()
        if i.empty or o.empty: continue
        i["YEAR"]=pd.to_numeric(i["YEAR"],errors="coerce").astype(int)
        o["YEAR"]=pd.to_numeric(o["YEAR"],errors="coerce").astype(int)
        iby=i.groupby("YEAR")["Value"].mean(); oby=o.groupby("YEAR")["Value"].mean()
        for y in years:
            iv=iby.get(y,1.0); ov=oby.get(y,1.0)
            if ov>0: result.loc[y]*=(iv/ov)
    return result


# ---------------------------------------------------------------------------------------------------- electricity the demand needs
# LAC_RUN_FIX step 3 (decision D2 of 6 December 2026): Electricity the demand of a year needs, from a Stage 0 solve (LAC_RUN_FIX step 3, decision D2 of 6 December 2026).
#
# The controller multiplies the plant shares of a year by a plant generation. That generation must be the generation the
# demand of the year needs with the plant mix of the controller, not the generation of the Stage 0 solve, whose mix
# differs: the Stage 0 solve may move output between grid plants and distributed plants (whose output skips transmission
# and distribution losses) and between plants and non-plant supply such as electricity imports. This module measures,
# for one Stage 0 solve:
#
#   delivery factor e(f, y)  of an electricity fuel f in year y: 1 for a fuel that no transmission or distribution
#                            technology (group transmission_distribution_token of config/scenarios/technology_types.csv)
#                            takes; for a fuel that one takes, its output per unit of input in that year times the
#                            delivery factor of its output fuel (the first such technology in name order; the output
#                            fuel with the largest ratio). A power plant delivers e of its output fuel per unit of output.
#   non-plant supply         technologies that are not power plants (group power_plant_prefix) and not transmission or
#                            distribution technologies, that produce a fuel power plants produce and take no fuel that
#                            power plants or the network carry (electricity imports), and that are not a backstop.
#   backstop                 a technology whose VariableCost, FixedCost or CapitalCost in the data file is at or above
#                            backstop_cost_at_or_above (config/gates/thresholds.csv): never counted as supply; what it
#                            gives in the Stage 0 solve is delivered electricity the plants must give (LAC_RUN_FIX2)
#   delivered (y)            sum over plants, non-plant supply and backstops of e x production in the Stage 0 solve (PJ)
#   non-plant share          delivered by non-plant supply over delivered, in the anchor year (anchor_year of the stage
#                            controller, a history year): the supply mix of the anchor year, which the controller shares
#                            hold for the plants, is held for the non-plant supply too, as far as its limits allow
#   most non-plant (y)       sum over non-plant supply of e x its largest output ratio x its largest yearly activity in
#                            the data file (TotalTechnologyAnnualActivityUpperLimit, and TotalAnnualMaxCapacity x
#                            CapacityToActivityUnit, the declared defaults applied; a value at or above
#                            no_limit_at_or_above is no limit) (LAC_RUN_FIX2 step 1)
#   plant need (y)           delivered (y) less the smaller of non-plant share x delivered (y) and most non-plant (y):
#                            what the plants must deliver; the non-plant supply is never counted above what its limits
#                            let it give, so the plants never need a backstop to meet the demand
#
# Stage 2 (stage2_apply_v2.recalc_limits) turns the plant need into the plant generation of each year after
# history_end_year with the shares of the controller (see there). Values come from the solve and the data file only.
from collections import defaultdict  # noqa: E402


def _ratios(data_file):
    """({(tech, year): {fuel: ratio}} of OutputActivityRatio and of InputActivityRatio) of a data file."""
    import stage4_apply as S4
    df = S4.DataFile(data_file)
    oar, iar = defaultdict(dict), defaultdict(dict)
    for k, (_, _, v) in df.cells("OutputActivityRatio").items():
        oar[(k[1], int(k[4]))][k[2]] = max(v, oar[(k[1], int(k[4]))].get(k[2], 0.0))
    for k, (_, _, v) in df.cells("InputActivityRatio").items():
        iar[(k[1], int(k[4]))][k[2]] = max(v, iar[(k[1], int(k[4]))].get(k[2], 0.0))
    return oar, iar


def _supply_limits(data_file):
    """{'backstops': technologies with a VariableCost, FixedCost or CapitalCost at or above backstop_cost_at_or_above,
    'largest': f(tech, year) -> largest yearly activity the data file allows (the smaller of the activity upper limit
    and the maximum capacity times CapacityToActivityUnit, the declared defaults applied; a value at or above
    no_limit_at_or_above is no limit, inf)} (LAC_RUN_FIX2 step 1)."""
    import stage4_apply as S4
    thr = S4.thresholds(LT.ROOT)
    big = float(thr["no_limit_at_or_above"])
    cost_hi = float(thr["backstop_cost_at_or_above"])
    df = S4.DataFile(data_file)
    back = set()
    for p in ("VariableCost", "FixedCost", "CapitalCost"):
        for k, (_, _, v) in df.cells(p).items():
            if v is not None and v >= cost_hi:
                back.add(k[1])
    tabs = {}
    for p in ("TotalTechnologyAnnualActivityUpperLimit", "TotalAnnualMaxCapacity"):
        tabs[p] = ({(k[1], int(k[2])): v for k, (_, _, v) in df.cells(p).items()}, df.default(p))
    cau = {k[1]: v for k, (_, _, v) in df.cells("CapacityToActivityUnit").items()}
    cau_d = df.default("CapacityToActivityUnit")

    def largest(t, y):
        out = float("inf")
        cells, d = tabs["TotalTechnologyAnnualActivityUpperLimit"]
        v = cells.get((t, y), d)
        if v is not None and v < big:
            out = min(out, v)
        cells, d = tabs["TotalAnnualMaxCapacity"]
        v = cells.get((t, y), d)
        c = cau.get(t, cau_d)
        if v is not None and v < big and c is not None:
            out = min(out, v * c)
        return max(out, 0.0)
    return dict(backstops=back, largest=largest)


def delivery(output_file, data_file, anchor_year=None):
    """(rows by year, rows by plant and year) of one Stage 0 solve; see the module text. rows by year: Year,
    Plant_Delivered_PJ, NonPlant_Delivered_PJ, Backstop_Delivered_PJ, Delivered_PJ, NonPlant_Share_Anchor,
    NonPlant_Most_PJ, Plant_Need_Delivered_PJ.
    rows by plant: Technology, Year, Output_Fuel, Delivery_Factor."""
    from stage3_results import parse_glpk_output
    anchor = int(anchor_year if anchor_year is not None else LT.controller("anchor_year"))
    pre = tuple(LT.techs("power_plant_prefix"))
    td = tuple(t.upper() for t in LT.techs("transmission_distribution_token"))
    oar, iar = _ratios(data_file)
    techs = {t for (t, y) in oar}
    plants = {t for t in techs if t.upper().startswith(pre)}
    tdt = sorted(t for t in techs if any(x in t.upper() for x in td) and t not in plants)
    pfuels = {f for (t, y), o in oar.items() if t in plants for f in o}
    net = set(pfuels) | {f for (t, y), o in oar.items() if t in tdt for f in o}
    nonplant = {t for (t, y), o in oar.items() if t not in plants and t not in tdt and set(o) & pfuels
                and not (set(iar.get((t, y), {})) & net)}
    lim = _supply_limits(data_file)
    back = nonplant & lim["backstops"]
    nonplant -= back
    memo = {}

    def efac(f, y, seen=()):
        key = (f, y)
        if key in memo:
            return memo[key]
        val = 1.0
        for t in tdt:
            ins = iar.get((t, y), {})
            outs = oar.get((t, y), {})
            if f in ins and ins[f] > 0 and outs and f not in seen:
                g, o = max(outs.items(), key=lambda kv: (kv[1], kv[0]))
                val = o / ins[f] * efac(g, y, seen + (f,))
                break
        memo[key] = val
        return val

    res = parse_glpk_output(Path(output_file), ["ProductionByTechnologyAnnual"])["ProductionByTechnologyAnnual"]
    pl, npl, bk = defaultdict(float), defaultdict(float), defaultdict(float)
    for (r, t, f, y), v in res:
        y = int(y)
        if f not in pfuels:
            continue
        if t in plants:
            pl[y] += efac(f, y) * v
        elif t in nonplant:
            npl[y] += efac(f, y) * v
        elif t in back:
            bk[y] += efac(f, y) * v
    years = sorted({y for (t, y) in oar})
    tot_a = pl.get(anchor, 0.0) + npl.get(anchor, 0.0) + bk.get(anchor, 0.0)
    mu = npl.get(anchor, 0.0) / tot_a if tot_a > 0 else 0.0
    most = defaultdict(float)  # most non-plant delivery of each year (LAC_RUN_FIX2 step 1)
    for t in nonplant:
        for y in years:
            o = oar.get((t, y), {})
            fs = [g for g in o if g in pfuels]
            if fs:
                most[y] += max(o[g] * efac(g, y) for g in fs) * lim["largest"](t, y)
    by_year = []
    for y in years:
        dl = pl.get(y, 0.0) + npl.get(y, 0.0) + bk.get(y, 0.0)
        held = min(mu * dl, most.get(y, 0.0))
        by_year.append(dict(Year=y, Plant_Delivered_PJ=pl.get(y, 0.0), NonPlant_Delivered_PJ=npl.get(y, 0.0),
                            Backstop_Delivered_PJ=bk.get(y, 0.0), Delivered_PJ=dl, NonPlant_Share_Anchor=mu,
                            NonPlant_Most_PJ=most.get(y, 0.0) if most.get(y, 0.0) < float("inf") else "",
                            Plant_Need_Delivered_PJ=dl - held))
    by_plant = []
    for t in sorted(plants):
        for y in years:
            o = oar.get((t, y), {})
            f = next((g for g in sorted(o, key=lambda g: (-o[g], g)) if g in pfuels), None)
            if f is not None:
                by_plant.append(dict(Technology=t, Year=y, Output_Fuel=f, Delivery_Factor=efac(f, y)))
    return by_year, by_plant


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--countries", nargs="*", default=[])
    args = parser.parse_args()

    root = Path(MODELS_LAC_ROOT).resolve()
    out_dir = Path(OUTPUT_DIR); out_dir.mkdir(parents=True, exist_ok=True)

    print("="*70)
    print("STAGE 0: Collect Outputs")
    print("="*70)

    all_denom, all_hr, all_shares = [], [], []
    all_deliv_year, all_deliv_plant = [], []
    status_rows = []

    for cname, cfg in COUNTRY_CONFIG.items():
        if args.countries and cname not in args.countries: continue
        cdir = root / LT.folder_rel("areas") / cname
        if not cdir.exists(): continue
        mdir = cdir / cfg["model_dir"]
        exec_dir = mdir / "Executables"
        b1_dir = mdir / "B1_Output_Params"

        print(f"\n{'='*60}\n{cname}")

        for sc_base in SOURCE_SCENARIOS:
            sc_s0 = f"{sc_base}{SUFFIX}"
            folder = exec_dir / f"{sc_s0}_0"
            if not folder.exists():
                print(f"  [SKIP] {sc_s0}: folder not found")
                status_rows.append({"Country":cname,"Scenario":sc_s0,"Status":"SKIP"})
                continue

            # Find output
            out_files = list(folder.glob("*_output.txt"))
            if not out_files:
                print(f"  [WARN] {sc_s0}: no output file")
                status_rows.append({"Country":cname,"Scenario":sc_s0,"Status":"NO_OUTPUT"})
                continue

            op = out_files[0]

            # Check if OPTIMAL or INFEASIBLE
            with open(op, "r", encoding="utf-8", errors="replace") as f:
                header = f.read(5000)  # first 5KB
            if "PROBLEM HAS NO" in header or "INFEASIBLE" in header.upper():
                print(f"  [INFEASIBLE] {sc_s0}")
                status_rows.append({"Country":cname,"Scenario":sc_s0,"Status":"INFEASIBLE"})
                continue

            if "OPTIMAL" not in header.upper():
                print(f"  [WARN] {sc_s0}: status unclear in output")

            print(f"\n  {sc_s0}: parsing {op.name}...")
            activity = parse_glpk_output(op)

            if activity.empty:
                print(f"    No TotalTechnologyAnnualActivity data found")
                status_rows.append({"Country":cname,"Scenario":sc_s0,"Status":"NO_DATA"})
                continue

            # Filter to PP techs
            pp = activity[activity["TECHNOLOGY"].apply(is_pp)].copy()
            all_techs = activity["TECHNOLOGY"].nunique()
            pp_techs = pp["TECHNOLOGY"].nunique()

            if pp.empty:
                print(f"    {all_techs} techs found but 0 PP-prefix")
                status_rows.append({"Country":cname,"Scenario":sc_s0,"Status":"NO_PP"})
                continue

            emp_gen = pp.groupby("YEAR")["Value"].sum().sort_index()
            by_tech = pp.pivot_table(index="TECHNOLOGY", columns="YEAR",
                                     values="Value", aggfunc="sum").fillna(0)

            print(f"    {pp_techs} PP techs | {all_techs} total techs | "
                  f"{emp_gen.min():.1f}-{emp_gen.max():.1f} PJ")
            status_rows.append({"Country":cname,"Scenario":sc_s0,"Status":"OK",
                               "PP_Techs":pp_techs,"Total_Techs":all_techs,
                               "Min_PJ":round(emp_gen.min(),LT.controller("status_digits_pj", "0")),"Max_PJ":round(emp_gen.max(),LT.controller("status_digits_pj", "0"))})

            # Save
            co = out_dir / cname; co.mkdir(exist_ok=True)
            emp_gen.reset_index().rename(columns={"YEAR":"Year","Value":"Empirical_Gen_PJ"}).to_csv(
                co / f"EMPIRICAL_GEN__{cname}__{sc_s0}.csv", index=False)
            by_tech.to_csv(co / f"PRODUCTION_BY_TECH__{cname}__{sc_s0}.csv")

            # Electricity the demand needs (LAC_RUN_FIX step 3): delivered electricity and delivery factors
            data_file = folder / f"{sc_s0}_0.txt"
            if data_file.exists():
                dy, dp = delivery(op, data_file)
                all_deliv_year += [dict(Country=cname, Scenario=sc_s0, **r) for r in dy]
                all_deliv_plant += [dict(Country=cname, Scenario=sc_s0, **r) for r in dp]

            # Shares: each tech as % of total generation per year
            # Only historical years (<=2024) — Stage 1 handles 2025+ composition
            for yr in sorted(by_tech.columns):
                if yr > LT.controller("history_end_year"):
                    continue
                total = emp_gen.get(yr, 0)
                if total < 0.001:
                    continue
                for tech in sorted(by_tech.index):
                    gen = float(by_tech.loc[tech, yr])
                    if gen > LT.controller("min_share_generation_pj", "0"):
                        all_shares.append({
                            "Country": cname, "Scenario": sc_s0, "Year": yr,
                            "Technology": tech,
                            "Gen_PJ": round(gen, LT.controller("digits_pj", "0")),
                            "Total_Gen_PJ": round(total, LT.controller("digits_pj", "0")),
                            "Share_Pct": round(gen / total * 100, LT.controller("digits_pct", "0")),
                        })

            # Analytical comparison
            if b1_dir.exists():
                demand = get_elec_demand(b1_dir, sc_base)
                years = sorted(emp_gen.index)
                loss = get_loss(b1_dir, sc_base, years)
                for y in years:
                    d=demand.get(y,0); l=loss.get(y,1); analytical=d*l
                    empirical=emp_gen.get(y,0)
                    delta=empirical-analytical
                    dpct=(delta/analytical*100) if analytical>0 else 0
                    all_denom.append({"Country":cname,"Scenario":sc_s0,"Year":y,
                        "Empirical_Gen_PJ":round(empirical,LT.controller("digits_pj", "0")),
                        "Analytical_RequiredGen_PJ":round(analytical,LT.controller("digits_pj", "0")),
                        "Delta_PJ":round(delta,LT.controller("digits_pj", "0")),"Delta_Pct":round(dpct,1)})

                # Headroom
                ll = read_csv(b1_dir / sc_base, "TotalTechnologyAnnualActivityLowerLimit.csv")
                if ll is not None and not ll.empty:
                    ll["YEAR"]=pd.to_numeric(ll["YEAR"],errors="coerce").astype(int)
                    ll["Value"]=pd.to_numeric(ll["Value"],errors="coerce").fillna(0)
                    ups = ll.pivot_table(index="TECHNOLOGY",columns="YEAR",values="Value",aggfunc="sum")
                    for t in sorted(set(by_tech.index)&set(ups.index)):
                        for yr in sorted(set(by_tech.columns)&set(ups.columns)):
                            a=float(by_tech.loc[t,yr]); f=float(ups.loc[t,yr])
                            if a>0.001 or f>0.001:
                                all_hr.append({"Country":cname,"Scenario":sc_s0,
                                    "Technology":t,"Year":yr,
                                    "Actual_PJ":round(a,LT.controller("digits_pj", "0")),"Floor_PJ":round(f,LT.controller("digits_pj", "0")),
                                    "Headroom_PJ":round(a-f,LT.controller("digits_pj", "0"))})

    # Write
    print(f"\n{'='*70}\nWriting outputs...")

    # Status summary
    df_status = pd.DataFrame(status_rows)
    df_status.to_csv(out_dir / "STAGE0_RUN_STATUS.csv", index=False)
    print(f"  [Wrote] STAGE0_RUN_STATUS.csv")
    ok = len(df_status[df_status.get("Status","")=="OK"]) if "Status" in df_status.columns else 0
    inf = len(df_status[df_status.get("Status","")=="INFEASIBLE"]) if "Status" in df_status.columns else 0
    print(f"  Results: {ok} OK, {inf} INFEASIBLE, {len(df_status)-ok-inf} other")

    if all_deliv_plant:
        pd.DataFrame(all_deliv_plant).to_csv(out_dir / "STAGE0_DELIVERY.csv", index=False)
        print(f"  [Wrote] STAGE0_DELIVERY.csv ({len(all_deliv_plant)} rows)")
    if all_denom:
        dd = pd.DataFrame(all_denom)
        if all_deliv_year:  # delivered electricity and the plant need of each year (read by Stage 2)
            dd = dd.merge(pd.DataFrame(all_deliv_year), on=["Country", "Scenario", "Year"], how="left")
        with pd.ExcelWriter(out_dir/"STAGE0_DENOMINATORS.xlsx", engine="openpyxl") as w:
            for sc in SOURCE_SCENARIOS:
                sub=dd[dd["Scenario"]==f"{sc}{SUFFIX}"]
                if not sub.empty: sub.to_excel(w, sheet_name=f"{sc}{SUFFIX}", index=False)
            dd.to_excel(w, sheet_name="ALL", index=False)
        print(f"  [Wrote] STAGE0_DENOMINATORS.xlsx")
        big=dd[abs(dd["Delta_Pct"])>LT.controller("report_delta_pct", "0")]
        if not big.empty:
            print(f"\n  {len(big)} rows with >5% delta:")
            for _,r in big.head(8).iterrows():
                print(f"    {r['Country']}/{r['Scenario']}/{r['Year']}: {r['Delta_Pct']:.1f}%")

    if all_hr:
        pd.DataFrame(all_hr).to_csv(out_dir/"STAGE0_HEADROOM_DECOMPOSITION.csv", index=False)
        print(f"  [Wrote] STAGE0_HEADROOM_DECOMPOSITION.csv ({len(all_hr)} rows)")

    if all_shares:
        df_shares = pd.DataFrame(all_shares)
        df_shares.to_csv(out_dir/"STAGE0_SHARES.csv", index=False)
        print(f"  [Wrote] STAGE0_SHARES.csv ({len(df_shares)} rows)")

        # Quick sanity: check share sums per country/scenario/year
        sums = df_shares.groupby(["Country","Scenario","Year"])["Share_Pct"].sum()
        bad = sums[(sums - 100.0).abs() > LT.controller("share_sum_tolerance_pct", "0")]
        if len(bad) > 0:
            print(f"\n  [WARN] {len(bad)} country/scenario/year combos where shares don't sum to 100%:")
            for idx, val in bad.head(5).items():
                print(f"    {idx}: {val:.2f}%")
        else:
            print(f"  [OK] All share sums = 100.0% (+/- 0.1%)")

    print(f"\n{'='*70}\nDONE.")
    print("Stage 1 reads:")
    print("  shares = pd.read_csv('_STAGE0_OUTPUT/STAGE0_SHARES.csv')")
    print("  denoms = pd.read_csv('_STAGE0_OUTPUT/{country}/EMPIRICAL_GEN__{country}__BAU_S0.csv')")

if __name__ == "__main__":
    main()
