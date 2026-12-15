"""Write gdp_basis.csv: the GDP inputs of RD_ENERGY against official values.

usage: python -I build_gdp.py
"""
import csv
import os

import pandas as pd

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(JOB))
MODEL = os.path.join(ROOT, "areas", "DominicanRepublic", "RD_ENERGY")

# BCRD, pib_origen_2018.xlsx, sheet PIBK_Trim_Acum, row Producto Interno Bruto, growth (E-D), percent
BCRD_GDP = {2019: 4.90, 2020: -7.64, 2021: 13.66, 2022: 5.27, 2023: 2.16, 2024: 4.77, 2025: 2.35}
# Ministerio de Hacienda y Economia, MFMP 2026-2030 (April 2026), Cuadro 5, real GDP growth, percent
MFMP = {2026: 3.75, 2027: 5.00, 2028: 5.00, 2029: 5.00, 2030: 5.00}
# model documentation (lead, not a source): sector growth and elasticity values it lists
DOC_E = {2019: 1.36, 2025: 0.89, 2030: 0.75, 2040: 0.52, 2050: 0.31}

USE_X = "drives the five E6 transport demands (A2 compiler: demand(y) = demand(y-1) x (1 + e(y) x Variation_GDP(y) / 100))"
USE_R = "read by the B1 runner only to divide results by GDP; no demand depends on it"


def main():
    x = pd.read_excel(os.path.join(MODEL, "A2_Extra_Inputs", "A-Xtra_Projections.xlsx"), sheet_name="Projections")
    g = pd.read_excel(os.path.join(MODEL, "_GDP_Ref.xlsx"), sheet_name=None)
    rows = []
    for _, r in x.iterrows():
        y = int(r.Year)
        if y in BCRD_GDP:
            off, src = BCRD_GDP[y], "DR-BCRD-PIB"
        elif y in MFMP:
            off, src = MFMP[y], "DR-MFMP2026"
        else:
            off, src = "", ""
        diff = f"{r.Variation_GDP - off:+.2f}" if off != "" else ""
        rows.append(["GDP growth (percent)", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", y,
                     round(r.Variation_GDP, 4), off, src, diff, USE_X,
                     "3.87, -1.52, then 3.5 in every year; follows neither the BCRD history nor the finance ministry path"])
    for col in ("e_Passenger", "e_Freight"):
        for _, r in x.iterrows():
            y = int(r.Year)
            note = ("no official source; e x Variation_GDP equals the sector growth listed in the model documentation "
                    "(5.29 in 2019, 3.12 in 2025, 2.62 in 2030, 1.83 in 2040, 1.09 in 2050)")
            if y in DOC_E:
                note += f"; the documentation lists {DOC_E[y]} for {y} as sector growth divided by population growth"
            rows.append([f"{col} elasticity", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", y,
                         round(float(r[col]), 6), "", "", "", USE_X, note])
    for col in ("Variation_km_Passenger", "Variation_km_Freight"):
        for _, r in x.iterrows():
            v = float(r[col])
            if v == 0:
                continue
            rows.append([f"{col} (percent)", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", int(r.Year), round(v, 4),
                         "", "", "", "changes the distance per vehicle of the vehicle groups (A2 compiler), not the demand",
                         "no official source; -25 in 2020 and +15.47 in 2021 and 2022 return the distance to its 2019 level"])
    gd = g["GDP"]
    for _, r in gd.iterrows():
        y = int(r.Year)
        prev = gd[gd.Year == y - 1]
        growth = (r.GDP / prev.GDP.iloc[0] - 1) * 100 if len(prev) else None
        off = BCRD_GDP.get(y, MFMP.get(y, ""))
        rows.append(["GDP level (unit not recorded)", "_GDP_Ref.xlsx", "GDP", y, round(r.GDP, 3),
                     off if y > 2018 else "", ("DR-BCRD-PIB" if y in BCRD_GDP else ("DR-MFMP2026" if y in MFMP else "")),
                     (f"implied growth {growth:.2f} vs official {off}" if growth is not None and off != "" else
                      (f"implied growth {growth:.2f}" if growth is not None else "")), USE_R,
                     "68004 in 2018, growth 3.87, -1.52, then 3.5; follows neither the BCRD history nor the finance ministry path"])
    for sh in ("Elasticities", "Intensities"):
        d = g[sh]
        for _, r in d.dropna(how="all", subset=list(d.columns[1:])).iterrows():
            rows.append([f"{sh} sheet: " + ", ".join(f"{c} {round(float(r[c]), 4)}" for c in d.columns[1:]), "_GDP_Ref.xlsx", sh,
                         int(r.Year), "", "", "", "", "not read by any Dominican Republic script",
                         "no source recorded; values between the filled years are blank"])
    with open(os.path.join(JOB, "gdp_basis.csv"), "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["item", "file", "sheet", "year", "model_value", "official_value", "source_id", "difference", "use_in_model", "note"])
        wr.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
