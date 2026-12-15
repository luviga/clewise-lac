"""Ratio of each JAM_ENERGY compiled demand (PJ) to its candidate balance cell (kBOE), 2021-2024, to find the mapping."""
from pathlib import Path
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
SECT = {"RES": ["3.3"], "COM": ["3.4"], "CON": ["3.5"], "INDCEM": ["3.2.1"], "INDBAX": ["3.2.2"], "INDSUM": ["3.2.3"],
        "INDOTM": ["3.2.4"], "TMA": ["3.1.2"], "TAE": ["3.1.3"], "TRO": ["3.1.1"], "EXP": ["1.3"]}
FUEL = {"DSL": "Diesel Oil", "GSL": "Gasoline", "LPG": "LPG", "ELE": "Electricity", "FIR": "Firewood", "CHA": "Charcoal",
        "NGS": "Natural Gas", "KER": "Jet Kerosene", "JET": "Jet Kerosene", "FOI": "Fuel Oil", "COA": "Coal", "BIM": "Bagasse",
        "COK": "Petcoke", "OPE": "Other Non-Energy", "BGS": "Biogas", "PV": "Solar"}
bal = pd.concat([pd.read_csv(JOB / "work" / ("balance_%d.csv" % y)) for y in range(2020, 2025)])
bal["code"] = bal["row_label"].str.extract(r"^(\d\.\d(?:\.\d)?)")[0]
dem = pd.read_csv(ROOT / "areas/Jamaica/JAM_ENERGY/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv")
out = []
for fuel in sorted(dem["FUEL"].unique()):
    s = fuel[2:]
    sec = next((k for k in sorted(SECT, key=len, reverse=True) if s.startswith(k)), None)
    f = s[len(sec):] if sec else None
    col = FUEL.get(f)
    line = [fuel, sec, col]
    for y in range(2020, 2025):
        m = dem[(dem.FUEL == fuel) & (dem.YEAR == y)]["Value"]
        mv = float(m.iloc[0]) if len(m) else float("nan")
        b = bal[(bal.year == y) & (bal.code.isin(SECT.get(sec, []))) & (bal.column == col)]["value"]
        bv = abs(float(b.sum())) if len(b) else 0.0
        line += [round(mv, 4), bv, round(mv / bv, 6) if bv else ""]
    out.append(line)
cols = ["fuel", "sector", "column"] + [f"{k}{y}" for y in range(2020, 2025) for k in ("m", "b", "r")]
df = pd.DataFrame(out, columns=cols)
pd.set_option("display.width", 300)
pd.set_option("display.max_rows", 200)
print(df.drop(columns=["m2020", "b2020", "r2020"]).to_string())
df.to_csv(JOB / "work" / "ratios.csv", index=False, lineterminator="\n")
