"""Step 1 inventory of the Guatemala energy model demand rows, loss steps and GDP inputs.

Reads the demand workbook, the compiled BAU tables, the projection drivers and the
GDP reference table of the model folder, and writes inventory tables to the job folder.
No model file is written.
"""
import sys
from pathlib import Path

import pandas as pd

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
MODEL = ROOT / "areas" / "Guatemala" / "GUA_ENERGY"
B1 = MODEL / "B1_Output_Params" / "BAU"
YEARS = list(range(2018, 2051))
OUT = JOB / "work"
OUT.mkdir(exist_ok=True)


def write(df, name):
    df.to_csv(OUT / name, index=False, lineterminator="\n")


def demand_sheet(path):
    sheets = pd.ExcelFile(path).sheet_names
    d = pd.read_excel(path, "Demand_Projection" if "Demand_Projection" in sheets else sheets[0])
    d.columns = [int(c) if isinstance(c, (int, float)) or str(c).isdigit() else c for c in d.columns]
    return d


def main():
    wb = demand_sheet(MODEL / "A1_Outputs" / "A-O_Demand.xlsx")
    comp = pd.read_csv(B1 / "SpecifiedAnnualDemand.csv")
    comp = comp.pivot_table(index="FUEL", columns="YEAR", values="Value", aggfunc="first")

    # Which workbook reaches the compiled file: compare every demand row of the three variants.
    variants = {}
    for name in ["A-O_Demand.xlsx", "A-O_Demand_COMPLETED.xlsx", "A-O_Demand_Guatemala.xlsx"]:
        v = demand_sheet(MODEL / "A1_Outputs" / name)
        diffs = 0
        rows = 0
        for _, r in v[v["Demand/Share"] == "Demand"].iterrows():
            f = r["Fuel/Tech"]
            if f not in comp.index:
                continue
            for y in YEARS:
                x = r.get(y)
                if pd.isna(x):
                    continue
                rows += 1
                if abs(float(x) - float(comp.loc[f, y])) > 1e-6:
                    diffs += 1
        variants[name] = (rows, diffs)
    write(pd.DataFrame([{"workbook": k, "typed_cells_compared": v[0], "cells_differing_from_compiled": v[1]}
                        for k, v in variants.items()]), "workbook_vs_compiled.csv")

    # Emission factor of each first-level fuel at the model's own factor (CO2e_sources, Mt per PJ).
    ear = pd.read_csv(B1 / "EmissionActivityRatio.csv")
    ear = ear[ear.EMISSION == "CO2e_sources"]
    oar = pd.read_csv(B1 / "OutputActivityRatio.csv")
    iar = pd.read_csv(B1 / "InputActivityRatio.csv")
    fuel_ef = {}
    for tech in ear.TECHNOLOGY.unique():
        outs = oar[oar.TECHNOLOGY == tech].FUEL.unique()
        for f in outs:
            fuel_ef[f] = ear[ear.TECHNOLOGY == tech].set_index("YEAR")["Value"]
    supplier = {}
    for f in comp.index:
        t = oar[(oar.FUEL == f)].TECHNOLOGY.unique()
        if len(t) == 1:
            ins = iar[(iar.TECHNOLOGY == t[0]) & (iar.YEAR == 2024)]
            supplier[f] = (t[0], ins.FUEL.tolist()[0] if len(ins) else "", float(ins.Value.iloc[0]) if len(ins) else 0.0)

    rows = []
    for _, r in wb.iterrows():
        code = r["Fuel/Tech"]
        kind = r["Demand/Share"]
        vals = {}
        if kind == "Demand" and code in comp.index:
            vals = {y: float(comp.loc[code, y]) for y in YEARS}
            # workbook typed cells equal compiled
            typed = [y for y in YEARS if not pd.isna(r.get(y))]
            wb_equal = all(abs(float(r[y]) - vals[y]) <= 1e-6 for y in typed)
        else:
            vals = {y: (float(r[y]) if not pd.isna(r.get(y)) else None) for y in YEARS}
            wb_equal = None
        growth = {}
        for y in YEARS[1:]:
            a, b = vals.get(y - 1), vals.get(y)
            growth[y] = (b / a - 1) if (a not in (None, 0) and b is not None) else None
        # last observed year: the year before the first year from which growth is one constant rate to 2050
        last_obs = None
        const_rate = None
        for y0 in range(2019, 2050):
            seq = [growth[y] for y in range(y0, 2051)]
            if all(g is not None for g in seq) and max(seq) - min(seq) < 1e-4:
                last_obs = y0 - 1
                const_rate = sum(seq) / len(seq)
                break
        flat_all = all(vals.get(y) == vals.get(2018) for y in YEARS)
        if last_obs is None and kind == "Demand":
            last_obs = 2024
        lo = last_obs if last_obs else 2024

        def avg(y1):
            a, b = vals.get(lo), vals.get(y1)
            if a in (None, 0) or b is None:
                return None
            return (b / a) ** (1 / (y1 - lo)) - 1

        sup = supplier.get(code, ("", "", 0.0))
        ef = fuel_ef.get(sup[1])
        em = {}
        fu = {}
        for y in (2024, 2035, 2050):
            v = vals.get(y)
            if kind == "Demand" and v is not None and sup[1]:
                fu[y] = v * sup[2]
                em[y] = fu[y] * (float(ef.loc[y]) if ef is not None else 0.0) * 1000.0
        rows.append({
            "code": code, "kind": kind, "name": str(r["Name"]).strip(), "unit": r["Target.Unit"],
            "mode": r["Projection.Mode"], "workbook_equals_compiled": wb_equal,
            "supply_technology": sup[0], "input_fuel": sup[1],
            "emission_factor_kt_per_pj": (float(ef.loc[2024]) * 1000.0 if ef is not None else 0.0) if sup[1] else None,
            "last_observed_year": last_obs, "constant_rate_after": const_rate, "flat_all_years": flat_all,
            "avg_rate_to_2035": avg(2035), "avg_rate_to_2050": avg(2050),
            **{f"v{y}": vals.get(y) for y in YEARS},
            **{f"g{y}": growth.get(y) for y in YEARS[1:]},
            "fuel_pj_2024": fu.get(2024), "fuel_pj_2035": fu.get(2035), "fuel_pj_2050": fu.get(2050),
            "kt_2024": em.get(2024), "kt_2035": em.get(2035), "kt_2050": em.get(2050),
        })
    inv = pd.DataFrame(rows)
    write(inv, "inventory_demand.csv")

    # Loss steps, every year
    loss = iar[iar.TECHNOLOGY.isin(["ELE_TRANS", "ELE_DIST"])][["TECHNOLOGY", "FUEL", "YEAR", "Value"]]
    loss = loss.merge(oar[oar.TECHNOLOGY.isin(["ELE_TRANS", "ELE_DIST"])][["TECHNOLOGY", "FUEL", "YEAR"]]
                      .rename(columns={"FUEL": "OUTPUT_FUEL"}), on=["TECHNOLOGY", "YEAR"])
    loss["implied_loss_share_of_input"] = 1 - 1 / loss.Value
    write(loss.sort_values(["TECHNOLOGY", "YEAR"]), "inventory_losses.csv")

    # GDP inputs: reference table (B1) and projection drivers (A2)
    g = pd.read_excel(MODEL / "_GDP_Ref.xlsx", "GDP")
    e = pd.read_excel(MODEL / "_GDP_Ref.xlsx", "Elasticities")
    i = pd.read_excel(MODEL / "_GDP_Ref.xlsx", "Intensities")
    ref = g.merge(e, on="Year", how="left").merge(i, on="Year", how="left")
    ref["GDP_growth_computed"] = ref.GDP.pct_change() * 100
    write(ref, "inventory_gdp_ref.csv")
    p = pd.read_excel(MODEL / "A2_Extra_Inputs" / "A-Xtra_Projections.xlsx", "Projections")
    write(p, "inventory_projection_drivers.csv")
    print(pd.DataFrame([{"workbook": k, "cells": v[0], "diff": v[1]} for k, v in variants.items()]))
    print(inv[["code", "mode", "last_observed_year", "constant_rate_after", "avg_rate_to_2050", "v2024", "v2050", "kt_2050"]].to_string())


if __name__ == "__main__":
    sys.exit(main())
