"""Searches every transcribed source value on its cited PDF page (as printed: thousands comma, two decimals),
and the spreadsheet and API values in their files. Writes work/value_check.csv and prints the failures."""
import json
import sys
from pathlib import Path

import fitz
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
DL = JOB / "downloads"
SRC = pd.read_csv(JOB / "sources.csv").set_index("source_id")


def forms(v, decimals=2):
    s = f"{v:,.{decimals}f}"
    return {s, s.replace(",", "")}


_cache = {}


def page_text(fname, page):
    key = (fname, page)
    if key not in _cache:
        _cache[key] = fitz.open(DL / fname)[page - 1].get_text().replace(" ", " ")
    return _cache[key]


def main():
    rows = []
    bal = pd.read_csv(JOB / "work" / "balance_values.csv")
    for r in bal.itertuples():
        f = SRC.loc[r.source_id, "download_file"]
        t = page_text(f, r.pdf_page)
        ok = r.value_kbep == 0 or any(x in t for x in forms(r.value_kbep))
        rows.append({"source_id": r.source_id, "pdf_page": r.pdf_page, "item": f"{r.activity} x {r.column}", "value": r.value_kbep, "found": ok})
    checks = [("BE2010", 8, "0.6196"),
              ("AMM2018", 2, "396.93"), ("AMM2018", 2, "2.97%"), ("AMM2018", 2, "13,348.12"),
              ("AMM2019", 2, "415.89"), ("AMM2019", 2, "3.11%"), ("AMM2020", 2, "377.47"), ("AMM2020", 2, "3.09%"),
              ("AMM2021", 2, "434.37"), ("AMM2021", 2, "3.30%"), ("AMM2022", 6, "477.6"), ("AMM2022", 6, "3.5%"),
              ("AMM2023", 6, "467.2"), ("AMM2023", 6, "3.3%"), ("AMM2024", 6, "457.6"), ("AMM2024", 6, "3.1%"),
              ("AMM2025", 6, "458.08"), ("AMM2025", 6, "2.91%"),
              ("CNEE2022", 18, "826"), ("CNEE2022", 18, "2,500"), ("CNEE2024", 12, "1,141"), ("CNEE2024", 12, "1,900"),
              ("CNEE2024", 12, "1,116"), ("CNEE2024", 12, "1,053"), ("CNEE2024", 12, "408.8"), ("CNEE2024", 12, "455.5"),
              ("PEG2022", 41, "7.5 %"), ("PEG2022", 114, "2.85%"), ("PEG2022", 114, "1.63%"),
              ("PEG2024", 82, "3.02%"), ("PEG2024", 82, "4.38%"), ("PEG2024", 82, "3.47%"),
              ("PEGT2020", 29, "3.8%"), ("PEGT2020", 29, "3.0%")]
    for sid, pg, val in checks:
        t = page_text(SRC.loc[sid, "download_file"], pg)
        rows.append({"source_id": sid, "pdf_page": pg, "item": "printed value", "value": val, "found": val in t})
    bg = [round(float(c), 6) for c in pd.read_excel(DL / SRC.loc["BANGUAT", "download_file"], header=None).values.ravel()
          if isinstance(c, (int, float)) and not pd.isna(c)]
    for val in ["4.017898", "-1.785552", "8.041704", "4.154925", "3.524303", "3.715586"]:
        rows.append({"source_id": "BANGUAT", "pdf_page": "", "item": "real GDP variation", "value": val, "found": float(val) in bg})
    pc = [round(float(c), 6) for c in pd.read_excel(DL / SRC.loc["BANGUATPC", "download_file"], header=None).values.ravel()
          if isinstance(c, (int, float)) and not pd.isna(c)]
    for item, val in [("population 2015, thousand", "15567.419"), ("GDP per capita 2015, US dollars", "3994.198612")]:
        rows.append({"source_id": "BANGUATPC", "pdf_page": "", "item": item, "value": val, "found": float(val) in pc})
    for item, val in [("real GDP 2015", "452683.52492"), ("real GDP 2018", "495443.854637"), ("real GDP 2019", "515350.283003"), ("real GDP 2020", "506148.435994")]:
        rows.append({"source_id": "BANGUAT", "pdf_page": "", "item": item, "value": val, "found": float(val) in bg})
    df = pd.DataFrame(rows)
    df.to_csv(JOB / "work" / "value_check.csv", index=False, lineterminator="\n")
    print(len(df), "values,", int(df.found.sum()), "found")
    print(df[~df.found].to_string())


if __name__ == "__main__":
    sys.exit(main())
