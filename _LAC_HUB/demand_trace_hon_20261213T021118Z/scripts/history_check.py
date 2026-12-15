"""History check of the Honduras energy model demand rows against the national
energy balances (BEN) of each year.

usage: python -I history_check.py <clone root>

Reads the compiled BAU SpecifiedAnnualDemand of HON_ENERGY, work/ben_canon.csv
(cells read from the balances) and work/ben_overrides.csv (cells checked by eye
on the rendered page, which replace or add to the read cells). Writes
work/history_check_long.csv (one line per demand row and year) and prints a
summary.

Mapping (model row -> balance row and column):
  E5EXP<f>  -> EXPORTACION, fuel f (absolute value)
  E5TACKER  -> TRANSPORTE, kerosene and jet fuel (aviation plus the small unspecified transport cell)
  E5TACGSL  -> TRANSPORTE AEREO NACIONAL, gasoline (0 where the year has no sub-rows)
  E5IND<f>  -> INDUSTRIAL, fuel f; where CONSTRUCCION is printed as its own sector row
               (2018, 2019, 2023) it is added; BIM is bagasse, COK petroleum coke, FIR firewood
  E5RES<f>  -> RESIDENCIAL; BIM is charcoal (carbon vegetal)
  E5COM<f>  -> COMERCIAL Y SERVICIOS (PUBLICOS)
  E5AGR<f>  -> AGRO / AGROPECUARIO (agriculture, forestry and fishing)
  E5TOT<f>, E5INDHYD, E5INDBGS, E5AGRBGS, E5AGRFIR, E5AGRELE: no balance cell (none printed)
Conversion: 1 GWh = 0.6196 kBEP (BEN 2025, citing OLADE), so 1 kBEP = 0.0036/0.6196 PJ.
Tolerance: match when |model - balance| <= max(2 percent of balance, 0.05 PJ).
"""
import csv
import os
import sys
from collections import defaultdict

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PJ_PER_KBEP = 0.0036 / 0.6196
YEARS = list(range(2018, 2025))
FUEL = {"ELE": "ELE", "LPG": "LPG", "GSL": "GSL", "KER": "KER", "DSL": "DSL", "FOI": "FOI", "COK": "COK", "FIR": "FIR"}
SEPARATE_CON = {2018, 2019, 2023}
SOURCE = {y: f"HON-BEN{y}" for y in range(2018, 2026)}


def load_ben():
    cells = {}
    for r in csv.DictReader(open(os.path.join(JOB, "work", "ben_canon.csv"), encoding="utf-8")):
        key = (int(r["year"]), r["row_key"], r["fuel_key"])
        if key in cells:
            # keep the larger absolute value; misread duplicates are fixed in the overrides file
            if abs(float(r["kbep"])) <= abs(cells[key]):
                continue
        cells[key] = float(r["kbep"])
    ov = os.path.join(JOB, "work", "ben_overrides.csv")
    if os.path.exists(ov):
        for r in csv.DictReader(open(ov, encoding="utf-8")):
            cells[(int(r["year"]), r["row_key"], r["fuel_key"])] = float(r["kbep"])
    return cells


def ben_value(cells, code, year):
    sector, fuel = code[2:5], code[5:]
    g = lambda rk, fk: cells.get((year, rk, fk))
    if sector == "EXP":
        v = g("EXP", fuel)
        return (abs(v) if v is not None else 0.0), "EXPORTACION"
    if sector == "TAC":
        if fuel == "KER":
            return (g("TRA", "KER") or 0.0), "TRANSPORTE, kerosene and jet fuel (aviation plus unspecified transport)"
        has_sub = any(k[0] == year and k[1] == "AIR" for k in cells)
        if has_sub:
            return (g("AIR", fuel) or 0.0), "TRANSPORTE AEREO NACIONAL"
        return 0.0, "no cell (no transport sub-rows printed this year)"
    if sector in ("IND", "RES", "COM", "AGR"):
        f = fuel
        if fuel == "BIM":
            f = "BAG" if sector == "IND" else ("CHA" if sector == "RES" else None)
        if f is None or fuel in ("HYD", "BGS") or (sector == "AGR" and fuel in ("FIR", "ELE")):
            return 0.0, "no cell printed"
        if sector == "IND":
            v = g("IND", f) or 0.0
            if year in SEPARATE_CON:
                v += g("CON", f) or 0.0
                return v, "INDUSTRIA + CONSTRUCCION (separate rows)"
            return v, "INDUSTRIAL (total incl. mines and construction)"
        rk = {"RES": "RESIDENCIAL", "COM": "COMERCIAL Y SERVICIOS", "AGR": "AGRO / AGROPECUARIO"}[sector]
        return (g(sector, f) or 0.0), rk
    return None, "no balance row"


def main():
    root = sys.argv[1]
    dem = defaultdict(dict)
    f = os.path.join(root, "areas", "Honduras", "HON_ENERGY", "B1_Output_Params", "BAU", "SpecifiedAnnualDemand.csv")
    for r in csv.DictReader(open(f, encoding="utf-8")):
        dem[r["FUEL"]][int(r["YEAR"])] = float(r["Value"])
    cells = load_ben()
    out = []
    for code in dem:
        if not code.startswith("E5"):
            continue
        for y in YEARS:
            b, how = ben_value(cells, code, y)
            m = dem[code][y]
            if b is None:
                out.append([code, y, m, "", "", "", "", how, ""])
                continue
            bpj = b * PJ_PER_KBEP
            diff = m - bpj
            tol = max(0.02 * abs(bpj), 0.05)
            out.append([code, y, round(m, 6), round(b, 2), round(bpj, 6), round(diff, 6),
                        "match" if abs(diff) <= tol + 1e-12 else "no match", how, SOURCE[y]])
    with open(os.path.join(JOB, "work", "history_check_long.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["code", "year", "model_pj", "balance_kbep", "balance_pj", "difference_pj", "result", "balance_cell", "source_id"])
        w.writerows(out)
    bad = [r for r in out if r[6] == "no match"]
    print(len(out), "lines;", len(bad), "no match")
    for r in bad:
        print(r[:8])


if __name__ == "__main__":
    main()
