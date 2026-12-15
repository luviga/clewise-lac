"""Compare every demand row of the Jamaica workbooks with the compiled A2 and B1 BAU SpecifiedAnnualDemand.

Writes work/compare_<model>.csv: fuel, year, workbook (A-O_Demand.xlsx), completed, country variant, A2 BAU, B1 BAU.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
JOB = Path(__file__).resolve().parents[1]
OUT = JOB / "work"
VARIANTS = {"JAM_ENERGY": ["A-O_Demand.xlsx", "A-O_Demand_COMPLETED.xlsx", "A-O_Demand_JAMAICA.xlsx"],
            "JAM_TRANSPORT": ["A-O_Demand.xlsx", "A-O_Demand_COMPLETED.xlsx"]}


def wb_long(p):
    df = pd.read_excel(p, sheet_name=0)
    yrs = [c for c in df.columns if isinstance(c, (int, float)) or str(c).isdigit()]
    rows = []
    for _, r in df.iterrows():
        for y in yrs:
            rows.append((str(r["Fuel/Tech"]), int(y), r[y]))
    return pd.DataFrame(rows, columns=["fuel", "year", "v"]).set_index(["fuel", "year"])["v"]


for model, files in VARIANTS.items():
    mdir = ROOT / "areas" / "Jamaica" / model
    cols = {}
    for f in files:
        cols[f] = wb_long(mdir / "A1_Outputs" / f)
    for st in ["A2_Output_Params", "B1_Output_Params"]:
        d = pd.read_csv(mdir / st / "BAU" / "SpecifiedAnnualDemand.csv")
        cols[st] = d.set_index(["FUEL", "YEAR"])["Value"].rename_axis(["fuel", "year"])
    df = pd.DataFrame(cols)
    df.to_csv(OUT / ("compare_%s.csv" % model), lineterminator="\n")
    dem = df[df["B1_Output_Params"].notna()]
    print("==", model, "compiled fuels", dem.index.get_level_values(0).nunique())
    for c in df.columns:
        if c == "B1_Output_Params":
            continue
        diff = (pd.to_numeric(dem[c], errors="coerce") - dem["B1_Output_Params"]).abs()
        bad = dem[(diff > 1e-6) | diff.isna()]
        print("  %s vs B1: %d of %d row-years differ; fuels: %s" % (c, len(bad), len(dem), sorted(set(bad.index.get_level_values(0)))[:40]))
