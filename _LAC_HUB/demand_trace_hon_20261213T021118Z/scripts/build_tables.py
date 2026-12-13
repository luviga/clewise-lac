"""Build the tables of the Honduras demand trace from the clone and the job's work files.

usage: python -I build_tables.py <clone root>

Writes in the job folder: demand_basis.csv, loss_basis.csv,
work/inventory_values.csv, work/workbook_vs_compiled.csv,
work/road_fuel_model.csv, work/ele_rule_check.csv, work/check_2025.csv. Reads work/history_check_long.csv
(scripts/history_check.py), work/ben_canon.csv and work/ben_overrides.csv.
"""
import csv
import json
import math
import os
import sys
from collections import defaultdict

import openpyxl
import pandas as pd

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = sys.argv[1]
MODEL = os.path.join(ROOT, "areas", "Honduras", "HON_ENERGY")
BAU = os.path.join(MODEL, "B1_Output_Params", "BAU")
YEARS = list(range(2018, 2051))
LAST_OBS = 2024
PJ_PER_KBEP = 0.0036 / 0.6196
EMDASH = chr(0x2014)

# ODS, Anexos del PIEG 2026-2035, Tabla C-2 (p. 37): growth of electricity demand, percent
C2 = {2025: 3.90, 2026: 3.65, 2027: 3.27, 2028: 3.68, 2029: 3.61, 2030: 3.25, 2031: 3.21, 2032: 3.48,
      2033: 3.27, 2034: 2.99, 2035: 3.15, 2036: 3.24, 2037: 2.98, 2038: 2.88, 2039: 3.06, 2040: 3.05}
# BEN loss percentages printed in the text (SIN, total technical and non technical)
BEN_LOSS = {2018: ("30.1", "HON-BEN2019", "PDF p.57"), 2019: ("29.5", "HON-BEN2019", "PDF p.57"),
            2020: ("38", "HON-BEN2020", "PDF p.51"), 2021: ("33.3", "HON-BEN2021", "PDF p.76"),
            2022: ("36", "HON-BEN2022", "PDF p.71"), 2023: ("38", "HON-BEN2023", "PDF p.72"),
            2024: ("36", "HON-BEN2024", "PDF p.84"), 2025: ("35", "HON-BEN2025", "PDF p.145")}
MATRIX_PAGES = {2018: "PDF p.74 (Cuadro 2)", 2019: "PDF p.90 (Cuadro 6, picture)", 2020: "PDF p.89-90 (Cuadros 8-9)",
                2021: "PDF p.121-122 (Cuadro 7)", 2022: "PDF p.122-123 (Cuadro 5)", 2023: "PDF p.115-116 (Cuadro 5)",
                2024: "PDF p.141-142 (Cuadro 7)", 2025: "PDF p.116-117 (Cuadro 8)"}

ELE_ROWS = ("E5INDELE", "E5RESELE", "E5COMELE")
SHARE_GROUP = {"Techs_Auto": "E6TDPASPRI", "Techs_Motos": "E6TDPASPRI", "Techs_SUV": "E6TDPASPRI",
               "Techs_Buses_Tur": "E6TDPASPRI", "Techs_Buses_Pub": "E6TDPASPUB", "Techs_Buses_Micro": "E6TDPASPUB",
               "Techs_Taxi": "E6TDPASPUB", "Techs_He_Freight": "E6TDFREHEA", "Techs_Li_Freight": "E6TDFRELIG"}


def w(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def r4(x):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else round(x, 4)


def main():
    wb = pd.read_excel(os.path.join(MODEL, "A1_Outputs", "A-O_Demand.xlsx"), sheet_name="Demand_Projection")
    sad = pd.read_csv(os.path.join(BAU, "SpecifiedAnnualDemand.csv"))
    comp = {f: g.set_index("YEAR")["Value"].to_dict() for f, g in sad.groupby("FUEL")}

    # ---- workbook versus compiled, and the two variants
    variants = {}
    for name in ("A-O_Demand_COMPLETED.xlsx", "A-O_Demand_Honduras.xlsx"):
        p = os.path.join(MODEL, "A1_Outputs", name)
        if os.path.exists(p):
            variants[name] = pd.read_excel(p, sheet_name=0)
    inv_rows, same_rows = [], []
    for _, r in wb.iterrows():
        code = r["Fuel/Tech"]
        if r["Demand/Share"] != "Demand":
            continue
        for y in YEARS:
            wv = r[y]
            cv = comp.get(code, {}).get(y)
            inv_rows.append([code, y, r4(cv), "" if pd.isna(wv) else r4(float(wv))])
        if r["Projection.Mode"] == "User defined":
            d = max(abs(float(r[y]) - comp[code][y]) for y in YEARS)
            vs = []
            for name, v in variants.items():
                m = v[v["Fuel/Tech"] == code]
                vs.append(f"{name}: max diff {max(abs(float(m.iloc[0][y]) - float(r[y])) for y in YEARS):.2e}" if len(m) else f"{name}: row missing")
            same_rows.append([code, f"{d:.2e}"] + vs)
    w(os.path.join(JOB, "work", "inventory_values.csv"), ["code", "year", "compiled_bau", "workbook_cell"], inv_rows)
    w(os.path.join(JOB, "work", "workbook_vs_compiled.csv"), ["code", "max_abs_diff_workbook_vs_compiled"] + [f"variant_{i+1}" for i in range(len(variants))], same_rows)

    # ---- emission factors of the model (Mt CO2e per PJ, label CO2e_DE on T5 and CO2e on T4)
    ear = pd.read_csv(os.path.join(BAU, "EmissionActivityRatio.csv"))
    oar = pd.read_csv(os.path.join(BAU, "OutputActivityRatio.csv"))
    iar = pd.read_csv(os.path.join(BAU, "InputActivityRatio.csv"))
    t5 = oar[oar.TECHNOLOGY.str.startswith("T5") & oar.FUEL.str.startswith("E5")][["TECHNOLOGY", "FUEL"]].drop_duplicates()
    tech_of = dict(zip(t5.FUEL, t5.TECHNOLOGY))
    ef = defaultdict(dict)
    for _, e in ear[ear.EMISSION.isin(["CO2e_DE", "CO2e"])].iterrows():
        ef[e.TECHNOLOGY][int(e.YEAR)] = float(e.Value)
    in_fuel = {t: g.FUEL.iloc[0] for t, g in iar.groupby("TECHNOLOGY")}

    # ---- transport: fuel at the vehicle activity floors, by E6 demand
    ll = pd.read_csv(os.path.join(BAU, "TotalTechnologyAnnualActivityLowerLimit.csv"))
    ll = ll[ll.TECHNOLOGY.str.startswith("TR")]
    vkm_fuel = dict(oar[oar.TECHNOLOGY.str.startswith("TR")][["TECHNOLOGY", "FUEL"]].drop_duplicates().values)
    share_in = dict(iar[iar.TECHNOLOGY.str.startswith("Techs_")][["FUEL", "TECHNOLOGY"]].drop_duplicates().values)  # E5TRxxx -> Techs
    t4_of = {f: t for t, f in oar[oar.TECHNOLOGY.str.startswith("T4")][["TECHNOLOGY", "FUEL"]].drop_duplicates().values}
    tr_fuel_pj = defaultdict(float)
    tr_kt = defaultdict(float)
    road_by_fuel = defaultdict(float)
    for _, a in ll.iterrows():
        y = int(a.YEAR)
        grp = SHARE_GROUP.get(share_in.get(vkm_fuel.get(a.TECHNOLOGY)))
        ins = iar[(iar.TECHNOLOGY == a.TECHNOLOGY) & (iar.YEAR == y)]
        for _, i in ins.iterrows():
            pj = float(a.Value) * float(i.Value)
            if pj == 0:
                continue
            t4 = t4_of.get(i.FUEL)
            k = ef.get(t4, {}).get(y, 0.0) * pj * 1000
            if grp:
                tr_fuel_pj[(grp, y)] += pj
                tr_kt[(grp, y)] += k
            road_by_fuel[(i.FUEL[2:5], y)] += pj
    w(os.path.join(JOB, "work", "road_fuel_model.csv"), ["fuel", "year", "model_pj_at_floors", "model_kbep"],
      [[f, y, r4(v), round(v / PJ_PER_KBEP, 1)] for (f, y), v in sorted(road_by_fuel.items()) if y <= 2025])

    # ---- history check summary
    hist = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(JOB, "work", "history_check_long.csv"), encoding="utf-8")):
        hist[r["code"]].append(r)

    # ---- ELE rule check
    ele_rows = []
    ele_ok = {}
    for code in ELE_ROWS:
        v = comp[code][LAST_OBS]
        worst = 0.0
        for y in range(LAST_OBS + 1, 2051):
            v = v * (1 + C2.get(y, C2[2040]) / 100)
            m = comp[code][y]
            tol = max(0.02 * abs(v), 0.05)
            worst = max(worst, abs(m - v))
            ele_rows.append([code, y, r4(m), r4(v), r4(m - v), "match" if abs(m - v) <= tol else "no match"])
        ele_ok[code] = worst
    w(os.path.join(JOB, "work", "ele_rule_check.csv"), ["code", "year", "model_pj", "rule_pj", "difference_pj", "result"], ele_rows)

    # ---- sources for the history of each row
    def hist_summary(code):
        rows = hist.get(code, [])
        if not rows:
            return "", ""
        bad = [r for r in rows if r["result"] == "no match"]
        srcs = ";".join(sorted({r["source_id"] for r in rows}))
        if not bad:
            return f"match all {len(rows)} years 2018-2024", srcs
        txt = "; ".join(f"{r['year']} model {float(r['model_pj']):.3f} PJ vs balance {float(r['balance_pj']):.3f} PJ (diff {float(r['difference_pj']):+.3f})" for r in bad)
        return f"match {len(rows) - len(bad)} of {len(rows)} years; no match: {txt}", srcs

    # ---- build demand_basis
    out = []
    for _, r in wb.iterrows():
        code, name, mode = r["Fuel/Tech"], r["Name"], r["Projection.Mode"]
        unit = r["Introduced.Unit"] if not pd.isna(r["Introduced.Unit"]) else ""
        is_demand = r["Demand/Share"] == "Demand"
        vals = comp.get(code) if is_demand else None
        rates = {}
        const, rate_txt, avg35, avg50, last = "", "", "", "", ""
        if vals:
            last = LAST_OBS if code.startswith("E5") else 2018
            for y in range(last + 1, 2051):
                a, b = vals[y - 1], vals[y]
                rates[y] = (b / a - 1) * 100 if a else None
            rr = [x for x in rates.values() if x is not None]
            if rr and all(abs(x - rr[0]) < 0.005 for x in rr):
                const, rate_txt = "yes", f"{rr[0]:.2f}"
            elif rr:
                const, rate_txt = "no", f"{rr[0]:.2f} first projection year, {min(rr):.2f} to {max(rr):.2f}"
            else:
                const, rate_txt = "zero", "0 in every projection year"
            if vals[last] > 0 and vals[2035] > 0:
                avg35 = round(((vals[2035] / vals[last]) ** (1 / (2035 - last)) - 1) * 100, 3)
                avg50 = round(((vals[2050] / vals[last]) ** (1 / (2050 - last)) - 1) * 100, 3)
        hres, hsrc = hist_summary(code) if code.startswith("E5") else ("", "")
        cls, rule, psrc, note = "", "", "", ""
        pj = {y: None for y in (2024, 2035, 2050)}
        kt = {y: None for y in (2024, 2035, 2050)}
        val = {y: (vals[y] if vals else (r[2018] if not pd.isna(r[2018]) else None)) for y in (2024, 2035, 2050)}
        if code.startswith("E5"):
            t = tech_of.get(code)
            for y in pj:
                pj[y] = vals[y]
                kt[y] = vals[y] * ef.get(t, {}).get(y, 0.0) * 1000
            fut = [vals[y] for y in range(2025, 2051)]
            if code in ELE_ROWS:
                cls = "method recoverable"
                rule = ("2024 balance value grown at the operator's electricity demand growth rates of Table C-2 "
                        "for 2025 to 2040 and at the 2040 rate (3.05 percent) from 2041 to 2050")
                psrc = "HON-BEN2024;HON-ODS-PIEG2026-ANX"
                note = (f"rule reproduces every year 2025-2050 (largest difference {ele_ok[code]:.4f} PJ); "
                        "Table C-2 covers 2025-2040 only, the rate after 2040 is held by the rule; "
                        "Table C-2 is total system demand including electromobility and self-generation, applied here to one sector")
            elif all(x == 0 for x in fut):
                cls = "method recoverable"
                rule = "zero in 2024 and held at zero; the balance prints no consumption for this cell in 2024"
                psrc = "HON-BEN2024"
                if code == "E5INDCOK":
                    note = ("balances 2020 to 2024 put all petroleum coke under autoproducers (cement kilns and own generation), "
                            "none as industrial final use; 2018 and 2019 hold industrial coke")
            elif code == "E5EXPLPG":
                cls = "method recoverable"
                rule = ("held from 2025 at 11.4114 PJ, the mean of the 2018-2024 balance values; set in B1_Scenario_Config.xlsx "
                        "sheet Efficiency, BAU row, method Exact, which replaces the workbook's 4.1 percent growth")
                psrc = "HON-BEN2018;HON-BEN2019;HON-BEN2020;HON-BEN2021;HON-BEN2022;HON-BEN2023;HON-BEN2024"
                note = ("the workbook row (4.1 percent a year, 39.25 PJ in 2050) does not reach the compiled file; "
                        "the B1 row is labelled Demand Commecial Electricity although its set is E5EXPLPG")
            elif code == "E5EXPELE":
                cls = "unexplained"
                rule = "held flat at 0.0233 PJ from 2025"
                note = ("0.0233 PJ equals the mean of the model's own 2018-2024 values, of which 2019 and 2020 differ from the "
                        "balance; no document holds an electricity export projection")
            else:
                cls = "unexplained"
                rule = f"one constant rate of {rate_txt} percent a year from 2025, applied to the 2024 value"
                near = {"4.10": ("no official rate of 4.1 percent found; the central bank prints 4.1 percent real GDP growth for 2022 only, "
                                 "and manufacturing value added grew 0.22 percent a year 2019-2025 (HON-BCH-BE2025)"),
                        "3.50": ("equals the flat 3.5 percent GDP growth of the model's transport coupling table and the midpoint of the central "
                                 "bank's 3.0 to 4.0 percent projection for 2026 and 2027 (HON-BCH-PM2026); real GDP growth 2023 to 2025: "
                                 "3.58, 3.63, 3.75 (HON-BCH-BE2025)"),
                        "3.40": ("no official rate of 3.4 percent found; commerce value added grew 3.06 percent a year 2019-2025 and 3.49 "
                                 "percent 2021-2025 (HON-BCH-BE2025)"),
                        "3.00": ("no official rate of 3.0 percent found; agriculture value added grew 0.00 percent a year 2019-2025 and 1.79 "
                                 "percent 2021-2025 (HON-BCH-BE2025)"),
                        "1.60": ("close to the population growth projected by the statistics institute: 1.57 percent in 2021, 1.49 in 2025, "
                                 "1.35 in 2030, 0.87 a year 2045-2050 (HON-INE-PROY2013-2050)")}
                note = near.get(rate_txt, "")
        elif code.startswith("E6") and "GDP" in str(mode):
            cls = "unexplained"
            rule = ("2018 base (vehicles x occupancy x km of the share rows) grown each year by elasticity x GDP growth "
                    "of A-Xtra_Projections.xlsx")
            note = ("GDP growth used (3.87, -1.52, then 3.5 percent) is not Honduras (central bank: 2.6, -8.97, 12.57, 4.14, 3.58, 3.63; HON-BCH-BE2025); "
                    "elasticities (16.06 in 2020, 5.25 in 2021, falling to 0.30 in 2050) have no source; "
                    "model road fuel at the vehicle activity floors is 18 percent (diesel) and 27 percent (gasoline) below the 2024 balance; "
                    f"values in {unit}; fuel and kt sized at the 2024 fuel and emissions per unit of demand of the vehicle activity floors")
            psrc = ""
            hres = "no balance row in Gpkm or Gtkm; see road fuel check in REPORT (2021-2024 road fuel does not match)"
            hsrc = "HON-BEN2018;HON-BEN2019;HON-BEN2020;HON-BEN2021;HON-BEN2022;HON-BEN2023;HON-BEN2024"
            f24, k24 = tr_fuel_pj.get((code, 2024)), tr_kt.get((code, 2024))
            for y in pj:
                pj[y] = f24 * vals[y] / vals[2024]
                kt[y] = k24 * vals[y] / vals[2024]
        elif code == "E6TRNOMOT":
            cls = "method recoverable"
            rule = "zero in every year (no non-motorised reduction in the reference case)"
            note = "placeholder row; nothing to source"
        else:
            cls = "unexplained"
            rule = "held at the 2018 share computed from the fleet, occupancy and km of this row"
            note = (f"fleet {r['Ref.Cap.BY']}, occupancy {r['Ref.OAR.BY']}, km {r['Ref.km.BY']}; share {round(float(r[2018]), 4)} of {SHARE_GROUP[code]}; "
                    "the statistics institute prints a 2018 total fleet of 1,899,232 vehicles and no 2018 split by type; "
                    "the model's nine rows add to 2,009,188 (heavy and light trucks both 71,800); occupancy and km have no source")
            psrc = ""
            hres = "base fleet not matched (total 2,009,188 against 1,899,232 printed for 2018)"
            hsrc = "HON-INE-PV2017-2021"
        out.append(["HON_ENERGY", code, name, unit, mode, last if vals else 2018, rate_txt, const, avg35, avg50,
                    hres, hsrc, cls, rule, psrc,
                    r4(val[2024]) if vals else "", r4(val[2035]) if vals else "", r4(val[2050]) if vals else "",
                    r4(pj[2024]), r4(pj[2035]), r4(pj[2050]), r4(kt[2024]), r4(kt[2035]), r4(kt[2050]), note])
    hdr = ["model", "code", "name", "unit", "mode", "last_observed_year", "implied_rate_pct", "constant_rate",
           "avg_rate_to_2035_pct", "avg_rate_to_2050_pct", "history_check", "history_source_ids", "projection_class",
           "rule_or_method", "projection_source_ids", "value_2024", "value_2035", "value_2050",
           "fuel_pj_2024", "fuel_pj_2035", "fuel_pj_2050", "kt_co2e_2024", "kt_co2e_2035", "kt_co2e_2050", "note"]
    for row in out:
        for i, x in enumerate(row):
            if isinstance(x, str):
                row[i] = x.replace(EMDASH, "-")
    w(os.path.join(JOB, "demand_basis.csv"), hdr, out)

    # ---- loss basis
    canon = defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(JOB, "work", "ben_canon.csv"), encoding="utf-8")):
        canon[int(r["year"])].setdefault((r["row_key"], r["fuel_key"]), float(r["kbep"]))
    for r in csv.DictReader(open(os.path.join(JOB, "work", "ben_overrides.csv"), encoding="utf-8")):
        canon[int(r["year"])][(r["row_key"], r["fuel_key"])] = float(r["kbep"])
    lr = {}
    for t in ("ELE_TRANS", "ELE_TRANS2", "ELE_DIST"):
        g = iar[(iar.TECHNOLOGY == t)]
        lr[t] = dict(zip(g.YEAR.astype(int), g.Value.astype(float)))
    loss_rows = []
    for y in YEARS:
        rt, rd = lr["ELE_TRANS"][y], lr["ELE_DIST"][y]
        model_pct = (1 - 1 / (rt * rd)) * 100
        b = canon.get(y, {})
        fin = sum(b.get((k, "ELE"), 0.0) for k in ("IND", "RES", "COM", "AGR", "TRA")) if y <= 2025 else None
        loss = b.get(("LOSS", "ELE")) if y <= 2025 else None
        own = b.get(("OWN", "ELE"), 0.0) if y <= 2025 else None
        mat_pct = loss / (fin + own + loss) * 100 if (loss and y <= LAST_OBS) else None
        txt = BEN_LOSS.get(y)
        note = ""
        if y > LAST_OBS:
            note = "after the last observed year; 2025 is 1.457 and 2026-2050 hold the 2024 ratio 1.4446; no document holds either"
        loss_rows.append([y, rt, lr["ELE_TRANS2"][y], rd, round(model_pct, 2),
                          txt[0] if txt else "", r4(mat_pct) if mat_pct else "",
                          round(model_pct - float(txt[0]), 2) if txt else "",
                          round(model_pct - mat_pct, 2) if mat_pct else "",
                          f"{txt[1]} {txt[2]}" if txt else "",
                          f"HON-BEN{y} {MATRIX_PAGES[y]}" if mat_pct else "",
                          "not published in the documents read; the operator states transmission losses are kept at or below 3 percent (HON-ODS-PIEG2026-ANX PDF p.33)",
                          note])
    w(os.path.join(JOB, "loss_basis.csv"),
      ["year", "ele_trans_ratio", "ele_trans2_ratio", "ele_dist_ratio", "model_loss_pct_of_input",
       "published_loss_pct_sin_text", "balance_matrix_loss_pct_of_available", "diff_vs_text_pts", "diff_vs_matrix_pts",
       "text_source", "matrix_source", "transmission_distribution_split", "note"], loss_rows)

    # ---- 2025 projection against the 2025 balance (information)
    chk = []
    for r in csv.DictReader(open(os.path.join(JOB, "work", "history_check_long.csv"), encoding="utf-8")):
        pass
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import history_check as hc
    cells = hc.load_ben()
    for code in sorted(comp):
        if not code.startswith("E5"):
            continue
        b, how = hc.ben_value(cells, code, 2025)
        if b is None or code.startswith(("E5COM", "E5AGR")):
            continue
        chk.append([code, r4(comp[code][2025]), round(b, 2), r4(b * PJ_PER_KBEP), r4(comp[code][2025] - b * PJ_PER_KBEP), how])
    w(os.path.join(JOB, "work", "check_2025.csv"), ["code", "model_2025_pj", "balance_2025_kbep", "balance_2025_pj", "difference_pj", "balance_cell"], chk)
    print("demand_basis rows", len(out))


if __name__ == "__main__":
    main()
