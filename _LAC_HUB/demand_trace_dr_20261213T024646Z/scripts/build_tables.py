"""Build the tables of the Dominican Republic demand trace.

usage: python -I build_tables.py

Reads the clone (RD_ENERGY workbook and BAU compiled files), work/inventory_values.csv (scripts/inventory.py),
work/cne_balance_long.csv and work/cne_sector_long.csv (scripts/read_cne.py, the national balance of the CNE) and
work/unsd_dr_long.csv (scripts/read_unsd.py, kept only where the CNE does not publish the value). Writes in the job
folder demand_basis.csv, history_check.csv, loss_basis.csv, hydrocarbon_chain.csv, recalculation_candidates.csv, and in
work/ road_fuel_model.csv, rule_check.csv, cne_sector_vs_series.csv.
"""
import csv
import math
import os
from collections import defaultdict

import pandas as pd

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cne_values import CNE, CNE_MAP, CNE_ROW_LABEL, CNE_SERIES_ID, ROAD_FUELS  # noqa: E402

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(JOB))
MODEL = os.path.join(ROOT, "areas", "DominicanRepublic", "RD_ENERGY")
BAU = os.path.join(MODEL, "B1_Output_Params", "BAU")
WORK = os.path.join(JOB, "work")
YEARS = list(range(2018, 2051))
LAST_OBS = 2022
PJ_PER_KTEP = 0.041868  # 1 tep = 10^7 kcal = 41.868 GJ
TOL_REL, TOL_ABS = 0.02, 0.05

# ---------------------------------------------------------------- PEN 2022-2036 (CNE), tendential scenario, ktep
# code: (table, PEN line, values 2018, 2024, 2030, 2036); a list means the model row equals the sum of the lines
PEN = {
    "E5RESELE": ("Tabla 77", "Electricidad", (440.58, 497.16, 598.54, 707.06)),
    "E5RESKER": ("Tabla 77", "Querosene", (8.2, 8.42, 9.30, 10.02)),
    "E5RESFIR": ("Tabla 77", "Leña", (292.16, 294.33, 321.33, 345.11)),
    "E5RESBIM": ("Tabla 77", "Carbón Vegetal", (68.89, 74.92, 87.78, 100.90)),
    "E5RESLPG": ("Tabla 77", "GLP", (527.91, 603.71, 737.92, 882.62)),
    "E5COMELE": ("Tabla 83", "Electricidad", (384.83, 433.06, 523.57, 619.55)),
    "E5COMDSL": ("Tabla 83", "Gasoil", (2.73, 2.93, 3.24, 3.51)),
    "E5COMFIR": ("Tabla 83", "Leña", (0.59, 0.80, 1.12, 1.42)),
    "E5COMBIM": ("Tabla 83", "Carbón Vegetal", (0.80, 0.80, 1.02, 1.15)),
    "E5COMNGS": ("Tabla 83", "Gas Natural", (2.27, 2.89, 3.57, 4.33)),
    "E5COMLPG": ("Tabla 83", "GLP", (50.07, 54.22, 63.60, 71.72)),
    "E5COMGSL": ("Tabla 83", "Gasolinas", (0.77, 0.88, 1.05, 1.23)),
    "E5INDELE": ("Tabla 117", "Electricidad", (605.69, 754.26, 948.69, 1184.64)),
    "E5INDDSL": ("Tabla 117", "Gasoil", (117.58, 144.18, 176.96, 217.10)),
    "E5INDCOK": ("Tabla 117", "Coque de Petróleo", (190.30, 224.17, 263.71, 309.74)),
    "E5INDCOA": ("Tabla 117", "Carbón Mineral", (96.79, 121.59, 152.75, 191.81)),
    "E5INDBIM": ("Tabla 117", "Leña plus Bagazo", (32.53 + 117.38, 37.91 + 140.15, 47.48 + 175.95, 56.95 + 209.80)),
    "E5INDNGS": ("Tabla 117", "Gas Natural", (91.55, 119.95, 157.30, 204.94)),
    "E5INDLPG": ("Tabla 117", "GLP", (22.77, 27.71, 34.05, 41.58)),
    "E5INDGSL": ("Tabla 117", "Gasolinas", (0.02, 0.02, 0.02, 0.02)),
    "E5INDFOI": ("Tabla 117", "Fuel Oíl", (169.79, 205.27, 249.68, 301.88)),
    "E5CONLPG": ("Tabla 161", "GLP (resto de los sectores)", (14.53, 17.12, 22.00, 26.95)),
    "E5CONGSL": ("Tabla 161", "Gasolinas (resto de los sectores)", (26.66, 31.23, 39.88, 48.56)),
}
PEN_ROAD = (2579.67, 2869.90, 3194.13, 3474.85)  # Tabla 159, Carretero
PEN_AVTUR = (584.98, 669.69, 834.98, 991.63)  # Tabla 157, AvTur (domestic and international aviation)
PEN_ELE_TOTAL_RATE = 3.41  # PEN text under Tabla 76: electricity demand grows 3.41 percent a year 2018-2036

# ---------------------------------------------------------------- UNSD Energy Balances groups (TJ)
UNSD_ED = {2018: 2019, 2019: 2020, 2020: 2021, 2021: 2022, 2022: 2022}
MAN = "Manufacturing, const., mining"
UNSD_GROUPS = {
    "households electricity": ([("Households", "Electricity")], ["E5RESELE"]),
    "households oil products": ([("Households", "Oil Products")], ["E5RESLPG", "E5RESKER"]),
    "households biofuels and waste": ([("Households", "Biofuels and waste")], ["E5RESFIR", "E5RESBIM"]),
    "commerce electricity": ([("Commerce, public services", "Electricity")], ["E5COMELE"]),
    "commerce oil products": ([("Commerce, public services", "Oil Products")], ["E5COMDSL", "E5COMGSL", "E5COMLPG"]),
    "commerce natural gas": ([("Commerce, public services", "Natural Gas")], ["E5COMNGS"]),
    "commerce biofuels and waste": ([("Commerce, public services", "Biofuels and waste")], ["E5COMFIR", "E5COMBIM"]),
    "industry electricity": ([(MAN, "Electricity")], ["E5INDELE"]),
    "industry oil products (manufacturing, const., mining less construction)": (
        [(MAN, "Oil Products"), ("-Construction", "Oil Products")],
        ["E5INDDSL", "E5INDGSL", "E5INDLPG", "E5INDFOI", "E5INDCOK"]),
    "industry coal": ([(MAN, "Primary coal and peat"), (MAN, "Coal and peat products")], ["E5INDCOA"]),
    "industry natural gas": ([(MAN, "Natural Gas")], ["E5INDNGS"]),
    "industry biofuels and waste": ([(MAN, "Biofuels and waste")], ["E5INDBIM"]),
    "construction oil products": ([("Construction", "Oil Products")], ["E5CONGSL", "E5CONLPG"]),
    "domestic aviation oil products": ([("Domestic aviation", "Oil Products")], ["E5TACKER", "E5TACGSL"]),
    "agriculture oil products": ([("Agriculture, forestry, fishing", "Oil Products")], ["E5AGRDSL", "E5AGRLPG"]),
    "agriculture electricity": ([("Agriculture, forestry, fishing", "Electricity")], ["E5AGRELE"]),
    "exports natural gas": ([("Exports", "Natural Gas")], ["E5EXPNGS"]),
    "exports oil products": ([("Exports", "Oil Products")], ["E5EXPKER"]),
    "exports biofuels and waste": ([("Exports", "Biofuels and waste")], ["E5EXPBIM"]),
    "other consumers": ([("Other consumers", "Total energy")], ["E5TOTDSL", "E5TOTGSL", "E5TOTELE"]),
}
UNSD_PAGE = {2019: "bcf.pdf p.98-99", 2020: "bcf.pdf p.98-99", 2021: "bcf.pdf p.98-99", 2022: "bcf.pdf p.98-99"}
# UNSD stays only where the CNE balance does not publish the value: the CNE books all jet fuel and aviation gasoline
# under air transport and leaves its bunker row empty, so it has no domestic aviation line
UNSD_FALLBACK = {"domestic aviation oil products"}

E4_GROUP = {"PRI": "E6TDPASPRI", "PUB": "E6TDPASPUB", "TUR": "E6TDPASTUR", "HEA": "E6TDFREHEA", "LIG": "E6TDFRELIG"}
# Operator (OC) Memoria Anual 2024, Tabla 38: transmission losses, percent of injections
OC_TRANS = {2018: 1.82, 2019: 1.90, 2020: 1.75, 2021: 1.82, 2022: 1.60, 2023: 1.71, 2024: 1.73}
# PEN Tabla 59: energy billed by the distributors, percent of energy bought (average of the three EDE)
PEN_BILLED = {2018: 68, 2019: 69, 2020: 67}
# BCRD real GDP and transport and storage value added growth, percent (pib_origen_2018.xlsx, PIBK_Trim_Acum)
BCRD_GDP = {2019: 4.90, 2020: -7.64, 2021: 13.66, 2022: 5.27, 2023: 2.16, 2024: 4.77, 2025: 2.35}
BCRD_TRANSPORT = {2019: 6.05, 2020: -12.34, 2021: 8.38, 2022: 6.41, 2023: 1.27, 2024: 4.96, 2025: 4.46}
# PEN 2018 refinery yield of REFIDOMSA (Grafico 47), percent of crude
PEN_YIELD = {"LPG": 6, "GSL": 21, "JET": 16, "DSL": 24, "FOI": 27, "NAPHTHA": 2, "OWN USE AND LOSSES": 4}


def w(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def r4(x):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 4)


def ok(m, b):
    return abs(m - b) <= max(TOL_REL * abs(b), TOL_ABS)


def cagr(a, b, n):
    return ((b / a) ** (1 / n) - 1) * 100 if a and b and a > 0 and b > 0 else None


def main():
    inv = pd.read_csv(os.path.join(WORK, "inventory_values.csv"))
    wb = pd.read_excel(os.path.join(MODEL, "A1_Outputs", "A-O_Demand.xlsx"), sheet_name="Demand_Projection")
    comp = {c: g.set_index("year")["b1"].to_dict() for c, g in inv[inv.kind == "Demand"].groupby("code")}
    a2 = {c: g.set_index("year")["a2"].to_dict() for c, g in inv[inv.kind == "Demand"].groupby("code")}

    iar = pd.read_csv(os.path.join(BAU, "InputActivityRatio.csv"))
    oar = pd.read_csv(os.path.join(BAU, "OutputActivityRatio.csv"))
    ear = pd.read_csv(os.path.join(BAU, "EmissionActivityRatio.csv"))
    low = pd.read_csv(os.path.join(BAU, "TotalTechnologyAnnualActivityLowerLimit.csv"))
    upp = pd.read_csv(os.path.join(BAU, "TotalTechnologyAnnualActivityUpperLimit.csv"))

    ef = defaultdict(dict)
    for _, e in ear[ear.EMISSION.isin(["CO2e_DE", "CO2e_TRN"])].iterrows():
        ef[e.TECHNOLOGY][int(e.YEAR)] = float(e.Value)
    t5 = oar[oar.TECHNOLOGY.str.startswith("T5") & oar.FUEL.str.startswith("E5")][["TECHNOLOGY", "FUEL"]].drop_duplicates()
    tech_of = dict(zip(t5.FUEL, t5.TECHNOLOGY))

    # ---------------- UNSD values
    un = pd.read_csv(os.path.join(WORK, "unsd_dr_long.csv"))
    un_v = {}
    for _, r in un.iterrows():
        un_v[(int(r.edition), int(r.year), r.row, r.column)] = (r.printed, r.tj)

    def unsd(year, row, col):
        ed = UNSD_ED[year]
        sign = 1
        if row.startswith("-"):
            sign, row = -1, row[1:]
        p, v = un_v.get((ed, year, row, col), ("..", ""))
        v = 0.0 if v == "" or (isinstance(v, float) and math.isnan(v)) else float(v)
        return sign * abs(v) / 1000.0, f"{row}/{col} {p}"

    cne = CNE(WORK)

    # ---------------- transport fuel at the vehicle activity floors
    tr = low[low.TECHNOLOGY.str.startswith("TR")]
    road = defaultdict(float)
    grp_pj = defaultdict(float)
    grp_kt = defaultdict(float)
    for _, a in tr.iterrows():
        y = int(a.YEAR)
        ins = iar[(iar.TECHNOLOGY == a.TECHNOLOGY) & (iar.YEAR == y)]
        for _, i in ins.iterrows():
            pj = float(a.Value) * float(i.Value)
            if not pj:
                continue
            fuel, grp = i.FUEL.split("_") if "_" in i.FUEL else (i.FUEL, "")
            t4 = f"T4{fuel[2:]}_{grp}"
            kt = ef.get(t4, {}).get(y, 0.0) * pj * 1000
            road[(fuel[2:], "rail" if a.TECHNOLOGY.startswith("TRX") else "road", y)] += pj
            if grp in E4_GROUP:
                grp_pj[(E4_GROUP[grp], y)] += pj
                grp_kt[(E4_GROUP[grp], y)] += kt
    w(os.path.join(WORK, "road_fuel_model.csv"), ["fuel", "mode", "year", "model_pj_at_vehicle_floors"],
      [[f, m, y, r4(v)] for (f, m, y), v in sorted(road.items()) if y <= 2024])

    # ---------------- history check, long table
    hist = []
    for code, (tab, line, vals) in PEN.items():
        m = comp[code][2018]
        b = vals[0] * PJ_PER_KTEP
        hist.append([code, 2018, "PEN 2018 base year", f"{tab}, {line}", r4(m), r4(b), r4(m - b),
                     "match" if ok(m, b) else "no match", "DR-PEN2022", f"{vals[0]} ktep x 0.041868 PJ/ktep"])
    for code, spec in CNE_MAP.items():
        for y in range(2018, 2025):
            m = comp[code][y]
            kind = "CNE balance" if y <= 2022 else "CNE balance, model projection year"
            if spec is None:
                hist.append([code, y, kind, "no such line in the CNE balance (nothing booked)", r4(m), 0.0, r4(m),
                             "match" if ok(m, 0.0) else "no match", CNE_SERIES_ID if y <= 2022 else "", "none"])
                continue
            row, cols = spec
            v, txt, sid, conv = cne.value(y, row, cols)
            if v is None:
                hist.append([code, y, kind, txt, r4(m), "", "", "not published", sid, ""])
                continue
            b = v / 1000.0
            hist.append([code, y, kind, txt, r4(m), r4(b), r4(m - b), "match" if ok(m, b) else "no match", sid, conv])
    for gname, (cells, codes) in UNSD_GROUPS.items():
        if gname not in UNSD_FALLBACK:
            continue
        for y in range(2018, 2023):
            m = sum(comp[c][y] for c in codes)
            b, txt = 0.0, []
            for row, col in cells:
                v, t = unsd(y, row, col)
                b += v
                txt.append(t)
            hist.append(["+".join(codes), y, f"UNSD sum (international fallback): {gname}", "; ".join(txt), r4(m), r4(b),
                         r4(m - b), "match" if ok(m, b) else "no match", f"UNSD-EB{UNSD_ED[y]}", "TJ / 1000"])
    # road fuel (E6 rows): oil products and natural gas at the vehicle floors against the CNE road transport row
    for y in range(2018, 2025):
        m = sum(v for (f, mo, yy), v in road.items() if yy == y and mo == "road" and f in ROAD_FUELS)
        v, txt, sid, conv = cne.value(y, "transporte carretero", list(ROAD_FUELS.values()))
        hist.append(["E6 road rows", y, "CNE balance: road transport, diesel, gasoline, LPG and natural gas", txt, r4(m),
                     r4(v / 1000), r4(m - v / 1000), "match" if ok(m, v / 1000) else "no match", sid,
                     "model fuel at the vehicle activity lower limits; CNE " + conv])
    m18 = sum(v for (f, mo, yy), v in road.items() if yy == 2018 and mo == "road" and f in ROAD_FUELS)
    b = PEN_ROAD[0] * PJ_PER_KTEP
    hist.append(["E6 road rows", 2018, "PEN 2018 base year", "Tabla 159, Carretero", r4(m18), r4(b), r4(m18 - b),
                 "match" if ok(m18, b) else "no match", "DR-PEN2022", f"{PEN_ROAD[0]} ktep x 0.041868"])
    w(os.path.join(JOB, "history_check.csv"),
      ["rows", "year", "check", "balance_cell", "model_pj", "balance_pj", "difference_pj", "result", "source_id", "conversion"], hist)

    def hist_summary(code):
        parts, srcs = [], set()
        mine = [h for h in hist if h[0] == code and h[2].startswith("CNE")]
        if mine:
            obs = [h for h in mine if h[1] <= 2022]
            good = [h for h in obs if h[7] == "match"]
            spec = CNE_MAP[code]
            cell = (f"{CNE_ROW_LABEL[spec[0]]} / {' + '.join(spec[1])}" if spec else "no such line, nothing booked")
            bad = "; ".join(f"{h[1]} {h[4]} vs {h[5]}" for h in obs if h[7] != "match")
            parts.append(f"2018-2022 vs CNE balance ({cell}): {len(good)} of {len(obs)} years match"
                         + (f"; no match (model vs CNE PJ): {bad}" if bad else ""))
            pro = [h for h in mine if h[1] > 2022]
            txt = []
            for h in pro:
                txt.append(f"{h[1]} {h[4]} vs not published" if h[7] == "not published" else f"{h[1]} {h[4]} vs {h[5]} ({h[7]})")
            parts.append("2023-2024 model projection vs CNE observed: " + "; ".join(txt))
            srcs.update(x for h in mine for x in h[8].split(";") if x)
        for h in hist:
            if h[2] == "PEN 2018 base year" and h[0] == code:
                parts.append(f"2018 vs PEN {h[3]}: {h[7]} (model {h[4]} PJ, PEN {h[5]} PJ)")
                srcs.add(h[8])
        fb = [h for h in hist if h[2].startswith("UNSD") and code in h[0].split("+")]
        if fb:
            good = [h for h in fb if h[7] == "match"]
            bad = "; ".join(f"{h[1]} {h[4]} vs {h[5]}" for h in fb if h[7] != "match")
            parts.append(f"no CNE line (the CNE books all aviation fuel under air transport, bunker row empty); 2018-2022 vs UNSD "
                         f"domestic aviation (sum of {fb[0][0].replace('+', ', ')}): {len(good)} of {len(fb)} years match"
                         + (f"; no match (model vs UNSD PJ): {bad}" if bad else ""))
            srcs.update(h[8] for h in fb)
        if code.startswith("E6") and code != "E6TRNOMOT":
            road_h = [h for h in hist if h[0] == "E6 road rows" and h[2].startswith("CNE")]
            good = [h for h in road_h if h[7] == "match"]
            parts.append(f"road fuel at the vehicle floors (all road rows together) vs CNE road transport: {len(good)} of "
                         f"{len(road_h)} years match; " + "; ".join(f"{h[1]} {h[4]} vs {h[5]}" for h in road_h))
            srcs.update(x for h in road_h for x in h[8].split(";") if x)
        return " | ".join(parts) if parts else "no balance line", ";".join(sorted(srcs))

    # ---------------- transport path and sector factors
    def rate(code, y):
        a, b = comp[code][y - 1], comp[code][y]
        return (b / a - 1) * 100 if a else None

    path = {y: rate("E6TDPASPUB", y) for y in range(2019, 2051)}

    def factor(code):
        fs = [rate(code, y) / path[y] for y in range(2024, 2051) if rate(code, y) is not None and path[y]]
        return sum(fs) / len(fs) if fs else None

    # rule checks
    rule_rows = []
    rule_ok = {}

    def check_rule(code, fn, label):
        worst = 0.0
        good = True
        for y in range(LAST_OBS + 1, 2051):
            v = fn(y)
            m = comp[code][y]
            worst = max(worst, abs(m - v))
            res = ok(m, v)
            good &= res
            rule_rows.append([code, label, y, r4(m), r4(v), r4(m - v), "match" if res else "no match"])
        rule_ok[(code, label)] = (good, worst)
        return good, worst

    # ---------------- demand_basis
    out = []
    cand = []
    for _, r in wb.iterrows():
        code, name, mode = r["Fuel/Tech"], r["Name"], r["Projection.Mode"]
        is_dem = r["Demand/Share"] == "Demand"
        unit = "PJ" if code.startswith("E5") else ("Gpkm" if code.startswith("E6TDPAS") or code == "E6TRNOMOT" else ("Gtkm" if code.startswith("E6TDFRE") else "share row (vehicle group)"))
        vals = comp.get(code) if is_dem else None
        last, rate_txt, const, avg35, avg50 = "", "", "", "", ""
        if vals:
            last = LAST_OBS if (code.startswith("E5") and mode == "User defined") else 2018
            rr = [rate(code, y) for y in range(last + 1, 2051)]
            rr2 = [x for x in rr if x is not None]
            if not rr2 or all(abs(x) < 1e-9 for x in rr2):
                const, rate_txt = "zero", "0 in every projection year"
            elif all(abs(x - rr2[0]) < 0.005 for x in rr2):
                const, rate_txt = "yes", f"{rr2[0]:.2f}"
            else:
                const, rate_txt = "no", f"{rr2[0]:.2f} first projection year, {min(rr2):.2f} to {max(rr2):.2f}"
            if vals[last] > 0 and vals[2035] > 0:
                avg35 = round(cagr(vals[last], vals[2035], 2035 - last), 3)
                avg50 = round(cagr(vals[last], vals[2050], 2050 - last), 3)
        hres, hsrc = hist_summary(code) if is_dem else ("not a demand (vehicle group share row); no balance line", "")
        pj = {y: None for y in (2024, 2035, 2050)}
        kt = {y: None for y in (2024, 2035, 2050)}
        val = {y: (vals[y] if vals else None) for y in (2024, 2035, 2050)}
        if vals and code.startswith("E5"):
            t = tech_of.get(code)
            for y in pj:
                pj[y] = vals[y]
                kt[y] = vals[y] * ef.get(t, {}).get(y, 0.0) * 1000
        elif vals and code in E4_GROUP.values():
            d24 = vals[2024]
            for y in pj:
                pj[y] = grp_pj[(code, 2024)] / d24 * vals[y] if d24 else 0.0
                kt[y] = grp_kt[(code, 2024)] / d24 * vals[y] if d24 else 0.0
        elif vals:
            for y in pj:
                pj[y], kt[y] = 0.0, 0.0
        cls, rule, psrc, note = "", "", "", ""
        if not is_dem:
            cls = "unexplained"
            rule = "Flat mode: the 2018 cell is held in every year"
            note = ("vehicle group share row (fleet, occupancy and distance of the base year); the base values were not traced "
                    "in this job; no energy demand of its own")
        elif code == "E5EXPBIM":
            cls = "method recoverable"
            rule = "Flat mode: the A2 compiler holds the 2018 cell (0.1033 PJ) in every year"
            note = ("the workbook row grows (0.2256 PJ in 2050) but does not reach the compiled file: the A2 compiler step "
                    "for mode Flat replaces every year by the 2018 cell")
        elif code == "E6TRNOMOT":
            cls = "method recoverable"
            rule = "Flat mode: zero in every year"
        elif code.startswith("E6"):
            cls = "unexplained"
            e_p = "e_Passenger" if "PAS" in code else "e_Freight"
            rule = (f"demand(y) = demand(y-1) x (1 + {e_p}(y) x Variation_GDP(y) / 100) from the 2018 cell, "
                    "A2_Extra_Inputs/A-Xtra_Projections.xlsx")
            note = ("product of the two columns is 5.29, -7.55, 12.90, 6.39, 1.48, 3.22 (2019-2024), 3.12 in 2025, 2.62 in 2030, "
                    "1.83 in 2040, 1.09 in 2050; Variation_GDP (3.87, -1.52, then 3.5) is not the Dominican Republic "
                    "(BCRD real GDP 4.90, -7.64, 13.66, 5.27, 2.16, 4.77, 2.35 for 2019-2025); the elasticities have no source; "
                    "the 2018 base (fleet x distance x occupancy) was not traced to a published pkm or tkm figure")
            if code == "E6TDPASPRI":
                note += ("; compiled values are 0.18 percent below A2: the B1 runner (block 5) rewrites the private demand "
                         "as the sum of private vehicle-group capacity x occupancy")
            psrc = "DR-BCRD-PIB"
        else:
            fut = [vals[y] for y in range(LAST_OBS + 1, 2051)]
            if all(abs(x) < 1e-12 for x in fut) and all(abs(vals[y]) < 1e-12 for y in range(2018, LAST_OBS + 1)):
                cls = "method recoverable"
                rule = "zero in every year"
                if code.startswith("E5AGR"):
                    note = ("matches the CNE balance, which books no agriculture and fishing use (row Agro y pesca empty 2018-2022, "
                            "no such sector in the 2023-2024 exports); the UN balances show some, the CNE is the source used")
            elif code in ("E5RESELE", "E5COMELE", "E5INDELE"):
                v0 = vals[LAST_OBS]
                good, worst = check_rule(code, lambda y: v0 * (1 + PEN_ELE_TOTAL_RATE / 100) ** (y - LAST_OBS), "PEN 3.41")
                cls = "method recoverable" if good else "unexplained"
                rule = ("2022 balance value grown at 3.41 percent a year, the PEN tendential growth of national electricity "
                        "demand 2018-2036; the model applies 3.42")
                psrc = "DR-PEN2022"
                tab = PEN[code]
                pr = cagr(tab[2][0], tab[2][3], 18)
                note = (f"rule reproduces every year 2023-2050 within tolerance (largest difference {worst:.4f} PJ); "
                        f"PEN applies 3.41 to the national total, its own {tab[0]} line for this sector grows {pr:.2f} percent a year 2018-2036; "
                        "the rate is held to 2050 although the PEN ends in 2036")
            elif all(abs(vals[y] - vals[LAST_OBS]) < 1e-9 for y in range(LAST_OBS, 2051)):
                cls = "method recoverable"
                rule = "held at the 2022 balance value in every projection year"
                if code in PEN:
                    tab = PEN[code]
                    note = (f"no official document states that this use stays constant; PEN {tab[0]} {tab[1]} grows "
                            f"{cagr(tab[2][0], tab[2][3], 18):.2f} percent a year 2018-2036 (tendential)")
            else:
                cls = "unexplained"
                f = factor(code)
                r23 = rate(code, 2023)
                rule = (f"2023 rate {r23:.2f} percent; from 2024 the transport growth path (3.22 in 2024, 3.12 in 2025, 2.62 in 2030, "
                        f"1.83 in 2040, 1.09 in 2050) times {f:.4f}")
                note = ("the transport path equals the sector growth listed in the model documentation (5.29 in 2019, 3.12 in 2025, "
                        "2.62 in 2030, 1.83 in 2040, 1.09 in 2050, attributed to BCRD and ONE without a table); no BCRD series "
                        "holds it (transport and storage value added 6.05, -12.34, 8.38, 6.41, 1.27 for 2019-2023); "
                        "the factor per sector has no source")
                if code in PEN:
                    tab = PEN[code]
                    pr = cagr(tab[2][1], tab[2][3], 12)
                    mr = cagr(vals[2024], vals[2036], 12)
                    note += f"; PEN {tab[0]} {tab[1]} grows {pr:.2f} percent a year 2024-2036, the model {mr:.2f}"
                psrc = "DR-BCRD-PIB"
        if hres == "no balance line" and code in ("E5INDHYD", "E5EXPKER"):
            hres = "zero in the model; no balance line holds hydrogen use or kerosene exports in PEN or the CNE balance"
        row = ["RD_ENERGY", code, name, unit, mode, last, rate_txt, const, avg35, avg50, hres, hsrc, cls, rule, psrc,
               r4(val[2024]), r4(val[2035]), r4(val[2050]), r4(pj[2024]), r4(pj[2035]), r4(pj[2050]),
               r4(kt[2024]), r4(kt[2035]), r4(kt[2050]), note]
        out.append(row)
        if cls == "unexplained":
            cand.append((code, vals, kt, row))

    header = ["model", "code", "name", "unit", "mode", "last_observed_year", "implied_rate_pct", "constant_rate",
              "avg_rate_to_2035_pct", "avg_rate_to_2050_pct", "history_check", "history_source_ids", "projection_class",
              "rule_or_method", "projection_source_ids", "value_2024", "value_2035", "value_2050", "fuel_pj_2024",
              "fuel_pj_2035", "fuel_pj_2050", "kt_co2e_2024", "kt_co2e_2035", "kt_co2e_2050", "note"]
    w(os.path.join(JOB, "demand_basis.csv"), header, out)
    w(os.path.join(WORK, "rule_check.csv"), ["code", "rule", "year", "model", "rule_value", "difference", "result"], rule_rows)

    # ---------------- losses
    lrows = []
    for y in range(2018, 2051):
        rt = float(iar[(iar.TECHNOLOGY == "ELE_TRANS") & (iar.YEAR == y)].Value.iloc[0])
        rd = float(iar[(iar.TECHNOLOGY == "ELE_DIST") & (iar.YEAR == y)].Value.iloc[0])
        lt, ld = (1 - 1 / rt) * 100, (1 - 1 / rd) * 100
        tot = (1 - 1 / (rt * rd)) * 100
        oc = OC_TRANS.get(y)
        pen = PEN_BILLED.get(y)
        cne_l, cne_gwh = "", ""
        if y in cne.loss_gwh:
            lo_tj = cne.loss_gwh[y] * cne.fac["electricidad"]
            fin = cne.elec_final_tj(y)
            cne_l = round(lo_tj / (lo_tj + fin) * 100, 2)
            cne_gwh = round(cne.loss_gwh[y], 1)
        lrows.append([y, rt, rd, round(lt, 2), round(ld, 2), round(tot, 2), oc if oc is not None else "",
                      round(lt - oc, 2) if oc is not None else "",
                      100 - pen if pen else ("27 (2019, text)" if y == 2019 else ""),
                      round(ld - (100 - pen), 2) if pen else "", cne_gwh, cne_l,
                      round(tot - cne_l, 2) if cne_l != "" else "",
                      "observed" if y <= 2024 else "held after the last observed year, no source",
                      "DR-OC2024;DR-CNE-SIEDO-LOSS;DR-CNE-SIEDO-ELE" + (";DR-CNE-SIEDO-SERIES" if y <= 2022 else "")
                      + (";DR-PEN2022" if pen else "") if y <= 2024 else ""])
    w(os.path.join(JOB, "loss_basis.csv"),
      ["year", "ele_trans_ratio", "ele_dist_ratio", "model_trans_loss_pct_of_input", "model_dist_loss_pct_of_input",
       "model_total_loss_pct_of_input", "oc_transmission_loss_pct_of_injections", "diff_trans_pts",
       "edes_unbilled_pct_of_energy_bought", "diff_dist_vs_unbilled_pts", "cne_technical_losses_gwh",
       "cne_technical_losses_pct_of_final_use_plus_losses", "diff_total_vs_cne_technical_pts",
       "status", "source_ids"], lrows)

    # ---------------- hydrocarbon chain
    hrows = []
    ref = {}
    for t in ("REF_DSL", "REF_GSL", "REF_LPG", "REF_FOI"):
        lo = low[low.TECHNOLOGY == t].set_index("YEAR").Value.to_dict()
        up = upp[upp.TECHNOLOGY == t].set_index("YEAR").Value.to_dict()
        ref[t] = (lo, up)
    crude_ratio = float(iar[(iar.TECHNOLOGY == "REF_DSL") & (iar.YEAR == 2021)].Value.iloc[0])
    for y in range(2018, 2025):
        tot_lo = sum(ref[t][0].get(y, 0) for t in ref)
        for t in ref:
            hrows.append([y, "model", f"{t} lower limit (PJ output)", r4(ref[t][0].get(y)), "", "B1 BAU TotalTechnologyAnnualActivityLowerLimit", ""])
            hrows.append([y, "model", f"{t} upper limit (PJ output)", r4(ref[t][1].get(y)), "", "B1 BAU TotalTechnologyAnnualActivityUpperLimit", ""])
        hrows.append([y, "model", "refinery output at lower limits, four products (PJ)", r4(tot_lo), "", "sum", ""])
        hrows.append([y, "model", "crude input at lower limits (PJ, 1.276 crude per unit of product)", r4(tot_lo * crude_ratio), "", "InputActivityRatio REF_*", ""])
        if y <= 2022:
            sv = cne.sv
            cr = abs(sv.get((y, "refineria", "petroleo crudo"), 0.0)) / 1000
            hrows.append([y, "CNE", "refinery crude input (PJ)", r4(cr), f"Refineria / Petroleo crudo {cr * 1000:.1f} TJ",
                          CNE_SERIES_ID, r4(tot_lo * crude_ratio - cr)])
            out_all = sum(v for (yy, rr, cc), v in sv.items() if yy == y and rr == "refineria" and cc not in
                          ("petroleo crudo", "energia primaria", "energia secundaria", "total") and v > 0) / 1000
            hrows.append([y, "CNE", "refinery output, all products incl. refinery gas (PJ)", r4(out_all),
                          "Refineria / sum of product columns", CNE_SERIES_ID, r4(tot_lo - out_all)])
            for t, col in (("REF_DSL", "diesel"), ("REF_GSL", "gasolinas"), ("REF_LPG", "gas licuado de petroleo"),
                           ("REF_FOI", "fuel oil"), ("no model process", "avtur"), ("no model process", "querosene"),
                           ("no model process", "gases de refineria")):
                v = sv.get((y, "refineria", col), 0.0) / 1000
                lo_t = ref[t][0].get(y) if t in ref else None
                hrows.append([y, "CNE", f"refinery output of {col} (PJ), model {t}", r4(v), f"Refineria / {col} {v * 1000:.1f} TJ",
                              CNE_SERIES_ID, r4(lo_t - v) if lo_t is not None else "the model has no refinery output of this product"])
            for lab, codes, col in (("exports natural gas", ["E5EXPNGS"], "gas natural"),
                                    ("exports of oil products (querosene, avtur, diesel, fuel oil, gasolinas, LPG)", ["E5EXPKER"], None)):
                if col:
                    b = sv.get((y, "exportacion", col), 0.0) / 1000
                    txt = f"Exportacion / {col} {b * 1000:.1f} TJ"
                else:
                    b = sum(sv.get((y, "exportacion", c), 0.0) for c in ("querosene", "avtur", "diesel", "fuel oil", "gasolinas",
                                                                       "gas licuado de petroleo")) / 1000
                    txt = "Exportacion / oil product columns: nothing booked" if not b else f"Exportacion / oil products {b * 1000:.1f} TJ"
                m = sum(comp[c][y] for c in codes)
                hrows.append([y, "CNE", f"{lab} (PJ)", r4(b), txt, CNE_SERIES_ID, r4(m - b)])
            av = sv.get((y, "transporte aereo", "avtur"), 0.0) / 1000
            hrows.append([y, "CNE", "air transport avtur, domestic and international together (PJ)", r4(av),
                          f"Transporte aereo / avtur {av * 1000:.1f} TJ; Bunker row empty", CNE_SERIES_ID,
                          "the CNE has no domestic or bunker split"])
            b, tb = unsd(y, "International aviation bunkers", "Oil Products")
            hrows.append([y, "UNSD (international fallback)", "international aviation bunkers (oil products, PJ)", r4(abs(b)), tb,
                          f"UNSD-EB{UNSD_ED[y]}", "no export or bunker demand in the model; the CNE has no bunker value"])
        else:
            v, txt, sid, conv = cne.value(y, "exportacion", ["gas natural"])
            hrows.append([y, "CNE", "exports natural gas (PJ)", r4(v / 1000), txt + f"; {conv}", sid,
                          r4(comp["E5EXPNGS"][y] - v / 1000)])
            hrows.append([y, "CNE", "refinery crude input and output (PJ)", "", "not in the exports read: the series export "
                          "ends in 2022 and the copy of the hydrocarbon centre balance found was edited after export",
                          "", "not checked"])
    # domestic use of each forced product, 2021 (final demand rows plus road and rail fuel at the vehicle floors)
    for prod, t in (("DSL", "REF_DSL"), ("GSL", "REF_GSL"), ("LPG", "REF_LPG"), ("FOI", "REF_FOI")):
        rows_ = [c for c in comp if c.startswith("E5") and c.endswith(prod)]
        fin = sum(comp[c][2021] for c in rows_)
        trn = sum(v for (f, mo, yy), v in road.items() if yy == 2021 and f == prod)
        forced = ref[t][0].get(2021, 0)
        hrows.append([2021, "model", f"{prod}: forced refinery output vs final demand rows plus vehicle fuel at floors (PJ)",
                      r4(forced), f"final rows {fin:.3f} + vehicles {trn:.3f} = {fin + trn:.3f}", "B1 BAU",
                      "no discard: forced output below domestic final use" if forced <= fin + trn else "forced output exceeds final use (power plants not counted)"])
    lo21 = {t: ref[t][0].get(2021, 0) for t in ref}
    s = sum(lo21.values()) * crude_ratio
    for prod, t in (("DSL", "REF_DSL"), ("GSL", "REF_GSL"), ("LPG", "REF_LPG"), ("FOI", "REF_FOI")):
        hrows.append([2021, "model vs PEN", f"{prod} share of crude input (percent)", r4(lo21[t] / s * 100),
                      f"PEN Grafico 47: {PEN_YIELD[prod]}", "DR-PEN2022", r4(lo21[t] / s * 100 - PEN_YIELD[prod])])
    hrows.append([2021, "model vs PEN", "jet fuel share of crude input (percent)", 0, f"PEN Grafico 47: {PEN_YIELD['JET']}",
                  "DR-PEN2022", "the model has no refinery jet output"])
    w(os.path.join(JOB, "hydrocarbon_chain.csv"), ["year", "side", "item", "value", "balance_or_reference", "source", "difference_or_note"], hrows)

    # ---------------- candidates
    crows = []

    def base_obs(code, vals):
        """last observed value: CNE 2024 where the sector exports publish it, else the 2022 balance value"""
        spec = CNE_MAP.get(code)
        if spec:
            v = cne.value(2024, spec[0], spec[1])[0]
            if v is not None:
                return v / 1000, 2024, "the CNE 2024 value"
        return vals[2022], 2022, "the 2022 balance value"

    for code, vals, kt, row in cand:
        k50 = kt[2050] or 0.0
        k35 = kt[2035] or 0.0
        if vals:
            cur = f"2022 {vals[2022]:.4f}, 2024 {vals[2024]:.4f}, 2030 {vals[2030]:.4f}, 2035 {vals[2035]:.4f}, 2050 {vals[2050]:.4f} ({row[3]})"
        else:
            cur = "share row, no demand values"
        method, p35, p50, srcs = "", "", "", ""
        if code in PEN and vals:
            tab = PEN[code]
            pr = cagr(tab[2][0], tab[2][3], 18)
            b0, y0, lab = base_obs(code, vals)
            method = (f"grow {lab} ({b0:.4f} PJ) at the PEN tendential rate of its own line ({tab[0]} {tab[1]}, {pr:.2f} percent a year "
                      "2018-2036), held after 2036")
            p35 = b0 * (1 + pr / 100) ** min(2035 - y0, 2036 - y0)
            p50 = b0 * (1 + pr / 100) ** (2036 - y0)
            srcs = "DR-PEN2022;" + ("DR-CNE-SIEDO-SERIES" if y0 == 2022 else row[11])
        elif code in ("E5TACKER", "E5TACGSL") and vals:
            pr = cagr(PEN_AVTUR[0], PEN_AVTUR[3], 18)
            method = (f"grow the 2022 model value (the CNE has no domestic aviation line) at the PEN tendential rate of AvTur "
                      f"({pr:.2f} percent a year 2018-2036, Tabla 157; the PEN line includes international aviation), held after 2036")
            p35 = vals[2022] * (1 + pr / 100) ** 13
            p50 = vals[2022] * (1 + pr / 100) ** 14
            srcs = "DR-PEN2022"
        elif code.startswith("E6") and vals:
            pr = cagr(PEN_ROAD[0], PEN_ROAD[3], 18)
            g = 1.0
            for y in range(2019, 2026):
                g *= 1 + BCRD_TRANSPORT[y] / 100
            v25 = vals[2018] * g
            p35 = v25 * (1 + pr / 100) ** 10
            p50 = v25 * (1 + pr / 100) ** 11
            method = ("grow the 2018 base with BCRD real transport and storage value added 2019-2025 (elasticity 1), then at the PEN "
                      f"tendential rate of road transport energy ({pr:.2f} percent a year 2018-2036, Tabla 159), held after 2036; "
                      "the 2018 base itself still needs a published pkm or tkm figure")
            srcs = "DR-BCRD-PIB;DR-PEN2022"
        elif code == "E5EXPNGS":
            b0, y0, lab = base_obs(code, vals)
            method = (f"no official projection of natural gas re-exports found; set 2023 and 2024 to the CNE values and hold {lab} "
                      f"({b0:.4f} PJ) until one is published")
            p35, p50 = b0, b0
            srcs = "DR-CNE-SIEDO-HCEXP"
        elif not vals:
            method = "check the base-year fleet, occupancy and distance against DGII vehicle statistics and the transport survey"
        crows.append([code, round(k50, 1) if vals else "", round(k35, 1) if vals else "", cur, row[24] or row[13], method, r4(p35) if p35 != "" else "",
                      r4(p50) if p50 != "" else "", srcs, row[13]])
    # rows whose observed years 2018-2022 differ from the CNE balance (whatever their projection class)
    CNE_EXTRA = {
        "E5INDCOA": ("; the CNE books 137.82 thousand t of coal in cement and ceramics in 2022 (143.26 in 2023, 154.72 in 2024) and "
                     "0.66 thousand t in sugar mills; the model's 2022 value equals the sugar mills alone"),
        "E5INDBIM": ("; the CNE 2022 value is firewood 89.64 thousand t plus bagasse 709.38 thousand bep (sugar mills); the model's "
                     "2022 value is 1.22 PJ higher"),
        "E5EXPBIM": "; the CNE books charcoal exports in 2018 only (the renewables export report ends in 2018 with 2.53 thousand t)",
    }
    done = {c[0] for c in crows}
    for code, spec in CNE_MAP.items():
        if not spec:
            continue
        bad = [h for h in hist if h[0] == code and h[2] == "CNE balance" and h[7] == "no match"]
        if not bad:
            continue
        if code in done:
            i = [c[0] for c in crows].index(code)
            r_ = crows[i]
            r_[4] = ("observed years differ from the CNE balance: " + "; ".join(f"{h[1]} model {h[4]} vs CNE {h[5]} PJ" for h in bad)
                     + (CNE_EXTRA.get(code, "")) + "; " + r_[4])
            r_[5] = "set " + ", ".join(str(h[1]) for h in bad) + " to the CNE values; " + r_[5]
            t = tech_of.get(code)
            e50 = ef.get(t, {}).get(2050, 0.0)
            if e50 and r_[7] != "":
                r_[9] = (f"at the model's emission factor the proposal gives {float(r_[7]) * e50 * 1000:.1f} kt CO2e in 2050 against "
                         f"{r_[1]} now; " + r_[9])
            continue
        vals = comp[code]
        t = tech_of.get(code)
        efy = {y: ef.get(t, {}).get(y, 0.0) for y in (2035, 2050)}
        obs = {y: cne.value(y, spec[0], spec[1])[0] for y in range(2018, 2025)}
        b24 = obs[2024] / 1000 if obs[2024] is not None else obs[2022] / 1000
        if code in PEN and b24 > 0:
            tab = PEN[code]
            pr = cagr(tab[2][0], tab[2][3], 18)
            p35, p50 = b24 * (1 + pr / 100) ** 11, b24 * (1 + pr / 100) ** 12
            meth = (f"set 2018-2024 to the CNE values ({', '.join(f'{y} {obs[y] / 1000:.4f}' for y in range(2018, 2025) if obs[y] is not None)} PJ), "
                    f"then grow the 2024 value at the PEN tendential rate of its own line ({tab[0]} {tab[1]}, {pr:.2f} percent a year "
                    "2018-2036), held after 2036")
            srcs = "DR-CNE-SIEDO-SERIES;" + ";".join(sorted({x for h in hist if h[0] == code and h[1] > 2022 for x in h[8].split(";") if x})) + ";DR-PEN2022"
        else:
            p35 = p50 = b24
            meth = (f"set 2018-2024 to the CNE values ({', '.join(f'{y} {obs[y] / 1000:.4f}' for y in range(2018, 2025) if obs[y] is not None)} PJ) "
                    "and hold the 2024 value until an official projection is published")
            srcs = "DR-CNE-SIEDO-SERIES;" + ";".join(sorted({x for h in hist if h[0] == code and h[1] > 2022 for x in h[8].split(";") if x}))
        k50 = vals[2050] * efy[2050] * 1000
        k35 = vals[2035] * efy[2035] * 1000
        cur = f"2022 {vals[2022]:.4f}, 2024 {vals[2024]:.4f}, 2030 {vals[2030]:.4f}, 2035 {vals[2035]:.4f}, 2050 {vals[2050]:.4f} (PJ)"
        known = "observed years differ from the CNE balance: " + "; ".join(f"{h[1]} model {h[4]} vs CNE {h[5]} PJ" for h in bad)
        known += CNE_EXTRA.get(code, "")
        note = (f"at the model's emission factor the proposal gives {p50 * efy[2050] * 1000:.1f} kt CO2e in 2050 against {k50:.1f} now"
                if efy[2050] else "no emission factor on this row in the model")
        crows.append([code, round(k50, 1), round(k35, 1), cur, known, meth, r4(p35), r4(p50), srcs, note])

    # loss steps
    crows.append(["ELE_DIST (distribution loss step)", "", "", "ratio 1.1483 in 2018, 1.1313 in 2019, 1.1337 in 2020, 1.1189 from 2021 to 2050 (10.6 percent of input from 2021)",
                  "the CNE balance books only technical losses of the SENI as losses and adds non-technical losses (unbilled energy) to residential, commercial and industrial consumption, so the step should hold technical losses only; "
                  "the model's transmission and distribution steps together lose " + ", ".join(f"{l[5]}" for l in lrows if l[0] <= 2024)
                  + " percent of grid input 2018-2024; the CNE technical losses are " + ", ".join(f"{l[11]}" for l in lrows if l[0] <= 2024)
                  + " percent of final use plus losses (2023 and 2024 drop to about 2,100 GWh from about 3,000 GWh in 2022); the distributors' total losses (27 percent in 2019) include non-technical losses; the held ratio after 2024 has no source",
                  "set the two steps so that their combined loss equals the CNE technical losses of each observed year 2018-2024 (sieDO Perdidas de electricidad), less the operator's transmission share, and hold the 2024 value",
                  "", "", "DR-SIEN-MET;DR-CNE-SIEDO-LOSS;DR-CNE-SIEDO-ELE;DR-CNE-SIEDO-SERIES;DR-OC2024;DR-PEN2022", "not sized in kt: the losses are met by generation, whose emissions sit in the power sector"])
    crows.append(["ELE_TRANS (transmission loss step)", "", "", "ratio 1.0165 in every year (1.62 percent of input)",
                  "operator (OC) Tabla 38: 1.82, 1.90, 1.75, 1.82, 1.60, 1.71, 1.73 percent of injections 2018-2024; the model sits 0.0 to 0.3 points below; the held ratio after 2024 has no source",
                  "set the ratio from the operator's 2018-2024 mean (1.76 percent, ratio 1.0179) and hold it",
                  "", "", "DR-OC2024", "not sized in kt"])

    def key(r):
        return -(r[1] if isinstance(r[1], (int, float)) else -1)
    crows.sort(key=key)
    w(os.path.join(JOB, "recalculation_candidates.csv"),
      ["rank", "row_or_step", "kt_co2e_2050_model_factor", "kt_co2e_2035_model_factor", "current_path", "what_is_known",
       "plain_method_from_official_sources", "proposed_2035", "proposed_2050", "source_ids", "note"],
      [[i + 1] + r[:8] + [";".join(dict.fromkeys(x for x in str(r[8]).split(";") if x))] + [("proposed values in the row's own unit; " + r[9]) if r[7] != "" else r[9]] for i, r in enumerate(crows)])

    print("rows", len(out), "classes", pd.Series([o[12] for o in out]).value_counts().to_dict(),
          "modes", pd.Series([o[4] for o in out]).value_counts().to_dict())
    print("history checks", len(hist), "match", sum(1 for h in hist if h[7] == "match"))
    print("candidates", len(crows))


if __name__ == "__main__":
    main()
