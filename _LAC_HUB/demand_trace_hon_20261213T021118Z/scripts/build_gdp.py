"""GDP basis of the Honduras energy model: the GDP path, elasticities and intensities
the model holds, set against official series.

usage: python -I build_gdp.py <clone root>

Writes gdp_basis.csv (long: one line per item and year) and work/gdp_coupling_check.csv
(the transport demands recomputed from A-Xtra_Projections with the compiler's rule).
Official series: World Bank real GDP growth (NY.GDP.MKTP.KD.ZG, from the national
accounts of the central bank) and UN World Population Prospects 2022 medium variant.
"""
import csv
import json
import os
import sys

import pandas as pd

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = sys.argv[1]
MODEL = os.path.join(ROOT, "areas", "Honduras", "HON_ENERGY")


def main():
    wbj = json.load(open(os.path.join(JOB, "downloads", "wb_NY.GDP.MKTP.KD.ZG_HND.json")))
    wbg = {int(r["date"]): r["value"] for r in wbj[1] if r["value"] is not None}
    wpp = pd.read_excel(os.path.join(JOB, "downloads", "WPP2022_compact_wayback.xlsx"), "Medium variant", header=16)
    wpp = wpp[wpp["ISO3 Alpha-code"] == "HND"].set_index("Year")
    est = pd.read_excel(os.path.join(JOB, "downloads", "WPP2022_compact_wayback.xlsx"), "Estimates", header=16)
    est = est[est["ISO3 Alpha-code"] == "HND"].set_index("Year")
    pop = {int(y): float(v) * 1000 for y, v in pd.concat([est, wpp])["Total Population, as of 1 July (thousands)"].items()}

    rows = []

    def add(item, file, sheet, year, model, official, src, use, note=""):
        res = ""
        if official is not None and model is not None:
            res = f"diff {model - official:+.2f}"
        rows.append([item, file, sheet, year, "" if model is None else round(model, 4),
                     "" if official is None else round(official, 4), src if official is not None else "", res, use, note])

    px = pd.read_excel(os.path.join(MODEL, "A2_Extra_Inputs", "A-Xtra_Projections.xlsx"), sheet_name=0)
    use_d = "drives the four transport demands (compiler: demand(y) = demand(y-1) x (1 + elasticity x GDP growth / 100))"
    for _, r in px.iterrows():
        y = int(r.Year)
        add("GDP growth (percent)", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", y, r.Variation_GDP,
            wbg.get(y), "WB-GDP", use_d,
            "flat 3.5 from 2021; 2019 and 2020 (3.87, -1.52) are not Honduras" if y in (2019, 2020) else "")
    for col, lab in (("e_Passenger", "passenger elasticity"), ("e_Freight", "freight elasticity")):
        for _, r in px.iterrows():
            add(lab, "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", int(r.Year), r[col], None, "", use_d,
                "no source recorded or found; 2019-2023 values (0.82, 16.06, 5.25, 1.80, 0.63) look fitted to a series, 2024-2050 a straight line to 0.296" if int(r.Year) == 2019 else "")
    for col in ("Variation_km_Passenger", "Variation_km_Freight"):
        for _, r in px.iterrows():
            add(col + " (percent)", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", int(r.Year), r[col], None, "",
                "changes km per vehicle used for vehicle costs and capacity, not the demand", "")
    gr = pd.read_excel(os.path.join(MODEL, "_GDP_Ref.xlsx"), "GDP")
    prev = None
    for _, r in gr.iterrows():
        y = int(r.Year)
        g = (r.GDP / prev - 1) * 100 if prev else None
        prev = r.GDP
        add("GDP level (unit not recorded) and its growth (percent)", "_GDP_Ref.xlsx", "GDP", y, g, wbg.get(y) if g is not None else None,
            "WB-GDP", "B1 runner divides cost results by it (results per GDP); no demand reads it",
            f"level {r.GDP:.1f}; identical GDP sheet in the CR, DR and GUA energy folders" if y == 2018 else f"level {r.GDP:.1f}")
    for sheet in ("Elasticities", "Intensities"):
        d = pd.read_excel(os.path.join(MODEL, "_GDP_Ref.xlsx"), sheet)
        for _, r in d.iterrows():
            vals = ", ".join(f"{c} {r[c]}" for c in d.columns if c != "Year" and not pd.isna(r[c]))
            if vals:
                rows.append([f"_GDP_Ref {sheet}", "_GDP_Ref.xlsx", sheet, int(r.Year), vals, "", "", "",
                             "not read by any Honduras energy script", ""])
    gf = pd.read_excel(os.path.join(MODEL, "A1_Outputs", "A-O_Demand.xlsx"), "growth_formula", header=None)
    yrs = [int(v) for v in gf.iloc[0, 2:35]]
    gd = dict(zip(gf.iloc[:, 0], range(len(gf))))
    for i, y in enumerate(yrs):
        g = gf.iloc[gd["use_orig_gdp"], 2 + i] * 100
        add("growth_formula GDP change (percent)", "A1_Outputs/A-O_Demand.xlsx", "growth_formula", y, g if i else None,
            wbg.get(y) if i else None, "WB-GDP", "side sheet; the compiler drops it, no demand reads it",
            "row source note says Project database" if i == 0 else "")
        p = gf.iloc[gd["POP"], 2 + i]
        add("growth_formula population (persons)", "A1_Outputs/A-O_Demand.xlsx", "growth_formula", y, p, pop.get(y),
            "UN-WPP2022", "side sheet; not used", "")
    with open(os.path.join(JOB, "gdp_basis.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["item", "file", "sheet", "year", "model_value", "official_value", "source_id", "difference", "use_in_model", "note"])
        w.writerows(rows)

    # transport demand reproduced from the compiler rule
    dem = pd.read_excel(os.path.join(MODEL, "A1_Outputs", "A-O_Demand.xlsx"), "Demand_Projection")
    sad = pd.read_csv(os.path.join(MODEL, "B1_Output_Params", "BAU", "SpecifiedAnnualDemand.csv"))
    comp = {f: g.set_index("YEAR")["Value"].to_dict() for f, g in sad.groupby("FUEL")}
    out = []
    for _, r in dem[dem["Projection.Mode"].astype(str).str.contains("GDP")].iterrows():
        code = r["Fuel/Tech"]
        col = "e_Passenger" if "passenger" in str(r["Projection.Parameter"]) else "e_Freight"
        v = float(r[2018])
        for _, p in px.iterrows():
            v = v * (1 + p[col] * p.Variation_GDP / 100)
            y = int(p.Year)
            out.append([code, y, round(comp[code][y], 4), round(v, 4), round(comp[code][y] - v, 4)])
    with open(os.path.join(JOB, "work", "gdp_coupling_check.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["code", "year", "compiled", "rule", "difference"])
        w.writerows(out)
    print(len(rows), "gdp rows;", "max coupling diff", max(abs(o[4]) for o in out))


if __name__ == "__main__":
    main()
