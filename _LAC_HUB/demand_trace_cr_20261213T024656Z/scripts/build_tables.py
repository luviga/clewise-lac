"""Build the tables of the Costa Rica demand trace from the clone and the job's sources.

usage: python -I build_tables.py

Writes in the job folder: demand_basis.csv, loss_basis.csv, gdp_basis.csv and work files
(work/inventory_values.csv, work/workbook_vs_compiled.csv, work/history_check_long.csv,
work/ele_rule_check.csv, work/gdp_rule_check.csv, work/road_fuel_check.csv, work/transport_sizing.csv).
The clone root is found from this file's place (job folder under _LAC_HUB).
"""
import csv
import math
import os
from collections import defaultdict

import openpyxl
import pandas as pd

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(JOB))
MODEL = os.path.join(ROOT, "areas", "CostaRica", "CR_ENERGY", "t1_confection")
BAU = os.path.join(MODEL, "B1_Output_Params", "BAU")
YEARS = list(range(2021, 2051))
PJ_PER_GWH = 0.0036  # 1 GWh = 3.6 TJ, exact physical conversion

# ---------------------------------------------------------------------------------------------
# History values as printed. BEN-2022: matrix PDF p.57 (TJ, row numbers of the matrix), sector
# tables PDF p.40-42 (TJ) and electricity text PDF p.39 (GWh). CENCE: Intercambio Regional tables.
# (code) -> list of (year, value_PJ, printed, source_id, locator)
H = defaultdict(list)


def tj(code, printed, loc, year=2022, src="CR-BEN2022"):
    v = sum(float(p.replace(",", "")) for p in printed.split(" + ")) / 1000.0
    H[code].append((year, v, printed + " TJ", src, loc))


M = "PDF p.57 matrix"
tj("E5AGRPURDSL", "1,162.64", M + " row 35 Agro, Pesca, Mineria, column Diesel")
tj("E5AGRPURGSL", "310.28", M + " row 35, column Gasolina Regular")
tj("E5AGRKJF", "171.12", M + " row 35, column Jet Fuel")
tj("E5AGRDSL", "0.00", M + " row 35 (no biodiesel blend in the balance)")
tj("E5AGRELE", "0.00", M + " row 35, column Electricidad")
tj("E5AGRLPG", "0.00", M + " row 35, column GLP")
tj("E5COMPURDSL", "406.33", M + " row 32 Comercio y Servicio (incl serv publicos), column Diesel")
tj("E5COMELE", "11,923.45", M + " row 32, column Electricidad (3 312.069 GWh on PDF p.39)")
tj("E5COMFOI", "154.16", M + " row 32, column Fuel Oil")
tj("E5COMPURGSL", "0.03 + 0.77", M + " row 32, columns Gasolina Regular and Gasolina Super")
tj("E5COMLPG", "1,756.54", M + " row 32, column GLP")
tj("E5COMFIR", "0.00", M + " row 32, column Lena")
tj("E5INDPURDSL", "2,333.76", M + " row 34 Industria, column Diesel")
tj("E5INDDSL", "0.00", M + " row 34 (no biodiesel blend in the balance)")
tj("E5INDELE", "11,195.23", M + " row 34, column Electricidad (3 109.786 GWh on PDF p.39)")
tj("E5INDFOI", "3,170.99", M + " row 34, column Fuel Oil")
tj("E5INDPURGSL", "0.25 + 0.86", M + " row 34, columns Gasolina Regular and Gasolina Super")
tj("E5INDGSL", "0.00", M + " row 34 (no ethanol blend sold to industry)")
tj("E5INDHYD", "0.00", M + " (no hydrogen column)")
tj("E5INDCOK", "3,713.16", M + " row 34, column Coque Petroleo")
tj("E5INDLPG", "3,409.75", M + " row 34, column GLP")
tj("E5INDSUG", "9,604.58", M + " row 34, column Bagazo de Cana")
tj("E5INDBMS", "339.44 + 2,832.82 + 817.80", M + " row 34, columns Cascarilla Cafe, Otros residuos vegetales, Residuos Industriales")
tj("E5INDCOA", "6.67", M + " row 34, column Carbon Mineral")
tj("E5INDIWA", "0.00", M + " row 34 (industrial waste counted in E5INDBMS)")
tj("E5RESELE", "15,221.21", M + " row 32 Residencial, column Electricidad (4 228.113 GWh on PDF p.39)")
tj("E5RESLPG", "3,719.73", M + " row 32 Residencial, column GLP")
tj("E5EXPFIR", "0.23", M + " row 3 Exportacion, column Lena")
tj("E5PUBELE", "0.00", M + " (public services are inside row 32 Comercio y Servicio)")
tj("E5TMADSL", "101.53", M + " row 33-d Acuatico, column Diesel")
tj("E5TAEJTF", "10,652.72", M + " row 33-b Aereo, column Jet Fuel")
tj("E5TAEAVG", "34.98", M + " row 33-b Aereo, column Av-Gas")
CENCE = {2021: ("1 641 154,91", "CR-CENCE2021", "PDF p.27 Intercambio Regional, TOTAL Exportacion"),
         2022: ("1 386 812,48", "CR-CENCE2022", "PDF p.28 Intercambio Regional, TOTAL Exportacion"),
         2023: ("433,626.92", "CR-CENCE2023", "PDF p.26 Intercambio Regional, TOTAL Exportacion"),
         2024: ("844.496,01", "CR-CENCE2024", "PDF p.24 Intercambio Regional, TOTAL Exportacion")}


def cence_mwh(s, y):
    s = s.replace(" ", "")
    if y == 2023:
        s = s.replace(",", "")
    else:
        s = s.replace(".", "").replace(",", ".")
    return float(s)


for y, (p, s, loc) in CENCE.items():
    H["E5EXPELE"].append((y, cence_mwh(p, y) / 1000.0 * PJ_PER_GWH, p + " MWh", s, loc))

# electricity sales of the operator (PEG 2024-2040 Table 6.2, PDF p.77, Ventas SEN, GWh, 2016-2023 historical)
PEG_SALES = {2018: 9893, 2019: 10063, 2020: 9762, 2021: 10239, 2022: 10644, 2023: 11131, 2024: 11598,
             2030: 13695, 2035: 15196, 2040: 16327}
PEG_TRANS = {2018: 10778, 2019: 11177, 2020: 10867, 2021: 11349, 2022: 11672, 2023: 11996, 2024: 12500,
             2030: 14760, 2035: 16377, 2040: 17597}
PEG_GEN = {2018: 11115, 2019: 11334, 2020: 11020, 2021: 11523, 2022: 11869, 2023: 12291, 2024: 12807,
           2030: 15123, 2035: 16780, 2040: 18029}
# PEG 2024-2040 Table 6.3 (PDF p.78), medium scenario, energy growth, percent: sales and generation columns
PEG_G_SALES = {2023: 4.6, 2024: 4.2, 2025: 3.4, 2026: 3.0, 2027: 2.6, 2028: 2.8, 2029: 2.6, 2030: 2.5, 2031: 2.3,
               2032: 2.2, 2033: 2.1, 2034: 2.0, 2035: 1.9, 2036: 1.7, 2037: 1.6, 2038: 1.4, 2039: 1.3, 2040: 1.2}
PEG_G_GEN_2023 = 3.6
PEG_LONG = 2.3  # Table 6.3 row 2023-2040, medium energy

# GDP: real growth as printed by the central bank (BCCR) in its annual reports (Memoria Anual), latest edition that prints each year
# year: (percent, source_id, PDF page, printed text)
GDP_HIST = {
    2019: (2.1, "CR-BCCR-MA2019", 35, "creció 2,1%"),
    2020: (-4.1, "CR-BCCR-MA2021", 16, "contracción de 4,1% en el 2020"),
    2022: (4.6, "CR-BCCR-MA2023", 21, "superior al 4,6% registrado"),
    2023: (5.1, "CR-BCCR-MA2024", 34, "inferior al 5,1% registrado"),
    2024: (4.1, "CR-BCCR-MA2025", 17, "(4,1%)"),
    2025: (4.6, "CR-BCCR-MA2025", 34, "Bruto (PIB) creció 4,6%"),
}
GDP_2024_EARLIER = (4.3, "CR-BCCR-MA2024", 34, "En el 2024 el PIB creció 4,3%")  # earlier print of 2024
GDP_AVG_2020_2024 = (3.7, "CR-BCCR-MA2025", 17, "promedio del quinquenio previo (3,7%)")
GH = {y: v[0] for y, v in GDP_HIST.items()}
BCCR = {2026: 3.2, 2027: 3.3, 2028: 3.6}  # BCCR IPM October 2026 press release, p.1

ELE_ROWS = ("E5COMELE", "E5INDELE", "E5RESELE")
ZERO_NOTE = "zero in every year; the 2022 balance holds no such use"
SHARE_GROUP = {"TRNMIC": "DEMTRNPASPUB", "TRNBUS": "DEMTRNPASPUB", "TRNTAX": "DEMTRNPASPUB",
               "TRNPASRAI": "DEMTRNPASPUB", "TRNMOT": "DEMTRNPASPRI", "TRNSED": "DEMTRNPASPRI",
               "TRNSUV": "DEMTRNPASPRI", "TRNFREHEA": "DEMTRNFREHEA", "TRNFRERAI": "DEMTRNFREHEA",
               "TRNFRELIG": "DEMTRNFRELIG"}


def w(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def r4(x):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else round(x, 4)


def tol(v):
    return max(0.02 * abs(v), 0.05)


def main():
    wb = pd.read_excel(os.path.join(MODEL, "A1_Outputs", "A-O_Demand.xlsx"), sheet_name="Demand_Projection")
    sad = pd.read_csv(os.path.join(BAU, "SpecifiedAnnualDemand.csv"))
    comp = {f: g.set_index("YEAR")["Value"].to_dict() for f, g in sad.groupby("FUEL")}
    a2 = pd.read_csv(os.path.join(MODEL, "A2_Output_Params", "BAU", "SpecifiedAnnualDemand.csv"))
    a2c = {f: g.set_index("YEAR")["Value"].to_dict() for f, g in a2.groupby("FUEL")}
    eff = pd.read_excel(os.path.join(MODEL, "B1_Scenario_Config.xlsx"), sheet_name="Efficiency")
    eff = eff[(eff.Scenario == "BAU") & (eff.Parameter == "SpecifiedAnnualDemand")].set_index("Set")

    # ---- workbook, variants, A2, B1 Efficiency and compiled
    variants = {}
    for name in ("A-O_Demand_COMPLETED.xlsx", "A-O_Demand_CostaRica.xlsx"):
        x = pd.read_excel(os.path.join(MODEL, "A1_Outputs", name), sheet_name=0)
        variants[name] = x.set_index("Fuel/Tech")
    inv_rows, same_rows = [], []
    for _, r in wb.iterrows():
        code = r["Fuel/Tech"]
        if r["Demand/Share"] != "Demand":
            continue
        for y in YEARS:
            wv = r[y]
            inv_rows.append([code, y, r4(comp[code][y]), r4(a2c[code][y]), "" if pd.isna(wv) else r4(float(wv))])
        yrs = [y for y in YEARS if not pd.isna(r[y])]
        d_wb = max(abs(float(r[y]) - comp[code][y]) for y in yrs)
        d_a2 = max(abs(a2c[code][y] - comp[code][y]) for y in YEARS)
        d_eff = ""
        if code in eff.index:
            d_eff = r4(max(abs(float(eff.loc[code, y]) - float(r[y])) for y in YEARS))
        vs = []
        for name, v in variants.items():
            vv = [abs(float(v.loc[code, y]) - float(r[y])) for y in yrs if not pd.isna(v.loc[code, y])]
            vs.append(r4(max(vv)) if vv else "")
        same_rows.append([code, len(yrs), r4(d_wb), r4(d_a2), d_eff] + vs)
    w(os.path.join(JOB, "work", "inventory_values.csv"), ["code", "year", "compiled_b1_bau", "a2_bau", "workbook_cell"], inv_rows)
    w(os.path.join(JOB, "work", "workbook_vs_compiled.csv"),
      ["code", "workbook_years_with_values", "max_abs_workbook_vs_b1", "max_abs_a2_vs_b1", "max_abs_b1_efficiency_exact_vs_workbook",
       "max_abs_variant_COMPLETED_vs_workbook", "max_abs_variant_CostaRica_vs_workbook"], same_rows)

    # ---- emission factors (Mt CO2e per PJ): CO2e_DE on T5, CO2e_TRN on T5 transport and T4 transport fuels
    ear = pd.read_csv(os.path.join(BAU, "EmissionActivityRatio.csv"))
    oar = pd.read_csv(os.path.join(BAU, "OutputActivityRatio.csv"))
    iar = pd.read_csv(os.path.join(BAU, "InputActivityRatio.csv"))
    t5 = oar[oar.TECHNOLOGY.str.startswith("T5") & oar.FUEL.str.startswith("E5")][["TECHNOLOGY", "FUEL"]].drop_duplicates()
    tech_of = dict(zip(t5.FUEL, t5.TECHNOLOGY))
    ef = defaultdict(dict)
    for _, e in ear[ear.EMISSION.isin(["CO2e_DE", "CO2e_TRN"])].iterrows():
        ef[e.TECHNOLOGY][int(e.YEAR)] = float(e.Value)

    # ---- transport: fuel at the vehicle activity floors (lower limits), by demand
    ll = pd.read_csv(os.path.join(BAU, "TotalTechnologyAnnualActivityLowerLimit.csv"))
    veh = oar[oar.FUEL.str.startswith("E5TRN")][["TECHNOLOGY", "FUEL"]].drop_duplicates()
    veh_share = {t: f[2:] for t, f in veh.values}  # vehicle -> share row (TRNxxx)
    ll = ll[ll.TECHNOLOGY.isin(veh_share)]
    t4_of = {f: t for t, f in oar[oar.TECHNOLOGY.str.startswith("T4")][["TECHNOLOGY", "FUEL"]].drop_duplicates().values}
    tr_pj, tr_kt, road = defaultdict(float), defaultdict(float), defaultdict(float)
    for _, a in ll.iterrows():
        y = int(a.YEAR)
        grp = SHARE_GROUP[veh_share[a.TECHNOLOGY]]
        ins = iar[(iar.TECHNOLOGY == a.TECHNOLOGY) & (iar.YEAR == y)]
        for _, i in ins.iterrows():
            pj = float(a.Value) * float(i.Value)
            if pj == 0:
                continue
            k = ef.get(t4_of.get(i.FUEL), {}).get(y, 0.0) * pj * 1000
            tr_pj[(grp, y)] += pj
            tr_kt[(grp, y)] += k
            mode = "rail" if "RAI" in a.TECHNOLOGY else "road"
            road[(mode, i.FUEL.split("_")[0][2:], y)] += pj
    w(os.path.join(JOB, "work", "transport_sizing.csv"), ["demand", "year", "fuel_pj_at_floors", "kt_co2e_at_floors"],
      [[g, y, r4(v), r4(tr_kt[(g, y)])] for (g, y), v in sorted(tr_pj.items()) if y in (2021, 2022, 2024, 2035, 2050)])
    # road fuel check against BEN-2022 matrix row 33-a Terrestre and 33-c Ferroviario (TJ)
    ben_road = {("road", "DSL"): ("34,439.70", "row 33-a Terrestre, column Diesel"),
                ("road", "GSL"): ("21,305.96 + 22,192.76", "row 33-a, columns Gasolina Regular and Gasolina Super"),
                ("road", "LPG"): ("1,446.56", "row 33-a, column GLP"),
                ("rail", "DSL"): ("43.77", "row 33-c Ferroviario, column Diesel")}
    road_rows = []
    for (mode, fu), (printed, loc) in ben_road.items():
        b = sum(float(p.replace(",", "")) for p in printed.split(" + ")) / 1000.0
        m = road.get((mode, fu, 2022), 0.0)
        road_rows.append([mode, fu, 2022, r4(m), r4(b), printed + " TJ", "CR-BEN2022", "PDF p.57 matrix " + loc,
                          r4(m - b), f"{(m / b - 1) * 100:.1f}" if b else ""])
    for fu in ("ELE", "HYD", "NGS"):
        road_rows.append(["road", fu, 2022, r4(road.get(("road", fu, 2022), 0.0)), "", "", "", "no column or zero in the balance", "", ""])
    w(os.path.join(JOB, "work", "road_fuel_check.csv"),
      ["mode", "fuel", "year", "model_pj_at_vehicle_floors", "balance_pj", "printed", "source_id", "locator", "difference_pj", "difference_pct"], road_rows)

    # ---- history check long table
    hist_rows = []
    hist = defaultdict(list)
    for code, lst in H.items():
        for (y, bv, printed, src, loc) in lst:
            mv = comp[code][y]
            ok = abs(mv - bv) <= tol(bv)
            row = [code, y, r4(mv), round(bv, 6), printed, src, loc, r4(mv - bv), "match" if ok else "no match"]
            hist_rows.append(row)
            hist[code].append(row)
    # 2021 electricity: sum of the three rows against the operator's sales (no 2021 balance read)
    for y in (2021, 2022):
        mv = sum(comp[c][y] for c in ELE_ROWS)
        bv = PEG_SALES[y] * PJ_PER_GWH
        ok = abs(mv - bv) <= tol(bv)
        hist_rows.append(["E5COMELE+E5INDELE+E5RESELE", y, r4(mv), round(bv, 6), f"{PEG_SALES[y]:,} GWh".replace(",", " "),
                          "CR-ICE-PEG2024", "PDF p.77 Table 6.2 Ventas SEN, Energia GWh, Media", r4(mv - bv),
                          "match" if ok else "no match"])
    w(os.path.join(JOB, "work", "history_check_long.csv"),
      ["code", "year", "model_pj", "official_pj", "printed", "source_id", "locator", "difference_pj", "result"], hist_rows)

    # ---- electricity projection rule
    def ele_rule(code, first_rate):
        v = comp[code][2022]
        out = {}
        for y in range(2023, 2051):
            g = first_rate if y == 2023 else PEG_G_SALES.get(y, PEG_LONG)
            v = v * (1 + g / 100)
            out[y] = v
        return out
    ele_rows, ele_worst = [], {}
    for code in ELE_ROWS:
        ra, rb = ele_rule(code, PEG_G_SALES[2023]), ele_rule(code, PEG_G_GEN_2023)
        wa = wb_ = 0.0
        for y in range(2023, 2051):
            m = comp[code][y]
            wa = max(wa, abs(m - ra[y]) / tol(ra[y]))
            wb_ = max(wb_, abs(m - rb[y]) / tol(rb[y]))
            ele_rows.append([code, y, r4(m), r4(ra[y]), r4(m - ra[y]), "match" if abs(m - ra[y]) <= tol(ra[y]) else "no match",
                             r4(rb[y]), r4(m - rb[y]), "match" if abs(m - rb[y]) <= tol(rb[y]) else "no match"])
        ele_worst[code] = (wa, wb_, max(abs(comp[code][y] - rb[y]) for y in range(2023, 2051)))
    w(os.path.join(JOB, "work", "ele_rule_check.csv"),
      ["code", "year", "model_pj", "rule_sales_2023_pj", "diff_a", "result_a", "rule_generation_2023_pj", "diff_b", "result_b"], ele_rows)

    # ---- GDP coupling rule check (compiler formula with the projections workbook)
    pj = pd.read_excel(os.path.join(MODEL, "A2_Extra_Inputs", "A-Xtra_Projections.xlsx"), sheet_name=0)
    pj = pj.dropna(subset=["Year"]).set_index("Year")
    for c in ("e_Passenger", "e_Freight", "e_Public"):
        pj[c] = pj[c].astype(float).interpolate(limit_direction="forward")
    el = {"DEMTRNPASPUB": "e_Public", "DEMTRNPASPRI": "e_Passenger", "DEMTRNFREHEA": "e_Freight", "DEMTRNFRELIG": "e_Freight"}
    gdp_rule_rows, gdp_worst = [], {}
    for code, col in el.items():
        v = comp[code][2021]
        worst = 0.0
        for y in range(2022, 2051):
            v = v * (1 + pj.loc[y, col] * pj.loc[y, "Variation_GDP"] / 100)
            worst = max(worst, abs(v - comp[code][y]))
            gdp_rule_rows.append([code, y, r4(comp[code][y]), r4(v), r4(comp[code][y] - v), pj.loc[y, "Variation_GDP"], round(pj.loc[y, col], 6)])
        gdp_worst[code] = worst
    w(os.path.join(JOB, "work", "gdp_rule_check.csv"),
      ["code", "year", "model_value", "rule_value", "difference", "gdp_growth_pct", "elasticity"], gdp_rule_rows)

    # ---- demand_basis
    def hsum(code):
        rows = hist.get(code, [])
        if not rows:
            return "", ""
        bad = [r for r in rows if r[8] == "no match"]
        srcs = ";".join(sorted({r[5] for r in rows}))
        yrs = ", ".join(str(r[1]) for r in rows)
        if not bad:
            return f"match ({yrs})", srcs
        txt = "; ".join(f"{r[1]} model {r[2]} PJ vs official {r[3]:.4f} PJ (diff {r[7]:+})" for r in bad)
        return f"no match: {txt}", srcs

    out = []
    counts = defaultdict(int)
    for _, r in wb.iterrows():
        code, name, mode, unit = r["Fuel/Tech"], r["Name"], r["Projection.Mode"], r["Unit"]
        is_dem = r["Demand/Share"] == "Demand"
        vals = comp.get(code) if is_dem else None
        last, rate_txt, const, a35, a50 = "", "", "", "", ""
        if vals:
            if code == "E5EXPELE":
                last = 2024
            elif code.startswith("E5"):
                last = 2022
            else:
                last = 2021
            rr = [(vals[y] / vals[y - 1] - 1) * 100 for y in range(last + 1, 2051) if vals[y - 1]]
            if not rr:
                const, rate_txt = "zero", "0 in every year"
            elif all(abs(x - rr[0]) < 0.005 for x in rr):
                const, rate_txt = "yes", f"{rr[0]:.2f}"
            else:
                const, rate_txt = "no", f"{rr[0]:.2f} first projection year, {min(rr):.2f} to {max(rr):.2f}"
            if vals[last] > 0:
                a35 = round(((vals[2035] / vals[last]) ** (1 / (2035 - last)) - 1) * 100, 3)
                a50 = round(((vals[2050] / vals[last]) ** (1 / (2050 - last)) - 1) * 100, 3)
        hres, hsrc = hsum(code)
        cls, rule, psrc, note = "", "", "", ""
        fp = {y: None for y in (2024, 2035, 2050)}
        kt = {y: None for y in (2024, 2035, 2050)}
        val = {y: (vals[y] if vals else None) for y in (2024, 2035, 2050)}
        if code.startswith("E5"):
            t = tech_of[code]
            for y in fp:
                fp[y] = vals[y]
                kt[y] = vals[y] * ef.get(t, {}).get(y, 0.0) * 1000
            fut = [vals[y] for y in range(2023, 2051)]
            if code in ELE_ROWS:
                cls = "method recoverable"
                rule = ("2022 balance value grown at the operator's medium electricity demand growth of PEG 2024-2040 Table 6.3: "
                        "3.6 percent in 2023 (generation column), the sales column for 2024 to 2040, and the 2023-2040 average "
                        "of 2.3 percent from 2041")
                psrc = "CR-BEN2022;CR-ICE-PEG2024"
                wa, wb_, dmax = ele_worst[code]
                note = (f"rule within tolerance in every year 2023-2050 (largest difference {dmax:.4f} PJ); the model's rate is 0.1 point "
                        "above the table in 2025, 2028, 2032, 2033 and 2034; with the sales column also for 2023 (4.6) the rule stays "
                        f"within tolerance ({'yes' if wa <= 1 else 'no'}); the table is total national sales, applied here to each sector")
            elif code == "E5EXPELE":
                cls = "method recoverable"
                rule = "held from 2025 at 3.8755 PJ, the mean of the operator's 2021-2024 total physical exports at the interconnections"
                psrc = "CR-CENCE2021;CR-CENCE2022;CR-CENCE2023;CR-CENCE2024"
                mean = sum(h[1] for h in H["E5EXPELE"]) / 4
                note = (f"mean of the four years {mean:.4f} PJ against the compiled {vals[2025]:.4f}; the physical flows include transit "
                        "of the regional market; ICE's own sales were 1,009, 774, 108 and 132 GWh (same reports); the 2022 balance "
                        "prints 2,786.35 TJ of electricity exports (PDF p.57, row 3)")
            elif all(x == 0 for x in fut) and all(vals[y] == 0 for y in (2021, 2022)):
                cls = "method recoverable"
                rule = "held at zero"
                psrc = "CR-BEN2022"
                note = ZERO_NOTE
                if code == "E5INDIWA":
                    note = "zero in every year; the balance's industrial waste (817.80 TJ in 2022) is counted in E5INDBMS"
                if code == "E5PUBELE":
                    note = "zero in every year; the balance counts public services inside the commercial row (E5COMELE)"
                if code == "E5INDHYD":
                    note = "zero in every year; no hydrogen use in the balance"
                if code == "E5EXPFIR":
                    note = "zero in every year; the balance prints 0.23 TJ of firewood exports in 2022"
            else:
                cls = "unexplained"
                grp = code[2:5]
                rule = f"2022 value grown from 2023 by the {grp} sector's year path of rates (falling over time), no rule recorded"
                note = ("the 2023-2050 rates are shared by every row of the sector; " +
                        {"AGR": "agriculture path 3.68, 2.01, 1.84 percent in 2023-2025, falling to -0.57 in 2050",
                         "COM": "commercial path 3.54, 3.94, 3.80 percent in 2023-2025, falling to 0.13 from 2044",
                         "IND": "industry path 8.40, 5.46, 4.22 percent in 2023-2025, falling to 0.19 from 2044",
                         "RES": "residential LPG path 1.99, 1.61, 2.15 percent in 2023-2025, falling to 0.11 from 2044",
                         "TMA": "transport path 5.09, 7.76, 7.59 percent in 2023-2025, falling to 0.18 from 2044",
                         "TAE": "transport path 5.09, 7.76, 7.59 percent in 2023-2025, falling to 0.18 from 2044",
                         "TOT": "transport path 5.09, 7.76, 7.59 percent in 2023-2025, then its own path falling to -3.07 in 2050",
                         }.get(grp, "") + "; no official document read prints these rates")
                if code in ("E5INDSUG", "E5INDBMS", "E5INDCOA"):
                    note += "; the 2021 value equals the 2022 balance value (copied back one year)"
                if code in ("E5TAEJTF", "E5TAEAVG"):
                    note += ("; the balance's aviation row (10,652.72 TJ jet fuel, 34.98 TJ Av-Gas in 2022) has no domestic and "
                             "international split, the model row is about 8 percent of it")
                if code == "E5TOTGSL":
                    note += "; the balance has no transport gasoline outside road vehicles"
            if code in ("E5TOTGSL",):
                hres, hsrc = "no balance row for this use", ""
            if not hres:
                hres = "no balance row read"
            if code.startswith("E5") and code not in ("E5EXPELE",) and hres.startswith(("match", "no match")):
                hres += "; 2021 not checked (2021 balance not obtained)"
                if code in ELE_ROWS:
                    hres += "; 2021 sum of the three electricity rows does not match the operator's 2021 sales (see REPORT)"
        elif code.startswith("DEMTRN") and is_dem:
            if code == "DEMTRNNOMOT":
                cls = "method recoverable"
                rule = "held at zero"
                note = "non-motorized passenger demand, no energy use; zero in every year"
                hres = "no balance row (no energy use)"
                for y in fp:
                    fp[y], kt[y] = 0.0, 0.0
            else:
                cls = "unexplained"
                rule = ("2021 base grown each year by elasticity x GDP growth of A-Xtra_Projections.xlsx "
                        "(compiler rule, reproduced within " + f"{gdp_worst[code]:.4f}" + ")")
                psrc = ""
                ecol = el[code]
                note = (f"GDP growth used 4.551, 5.112, 4.321 percent (2022-2024) then 3.443 to 3.5; the central bank printed "
                        f"4.6, 5.1 and 4.3 for 2022-2024 in its 2023 and 2024 annual reports (the model's 2022-2024 values round to these), "
                        f"now prints {GH[2024]:.1f} for 2024 and {GH[2025]:.1f} for 2025, and projects 3.2, 3.3, 3.6 for 2026-2028; elasticity {ecol} has no source "
                        + {"e_Public": "(0.01 in 2022 and 2023, 0.0726 from 2024: one tenth of the passenger elasticity)",
                           "e_Passenger": "(1.272 in 2022, 0.01 in 2023, 0.7264 from 2024)",
                           "e_Freight": "(1.782 in 2022, 0.01 in 2023, 0.6504 from 2024)"}[ecol]
                        + f"; base 2021 {vals[2021]:.4f} in {unit} has no source; fuel and kt sized at the 2024 fuel and emissions per unit of demand of the vehicle activity floors (in 2024 the floors give the solved transport emissions)")
                hres = "no balance row in passenger-km or tonne-km; see road fuel check in REPORT"
                f24, k24 = tr_pj[(code, 2024)], tr_kt[(code, 2024)]
                for y in fp:
                    fp[y] = f24 * vals[y] / vals[2024]
                    kt[y] = k24 * vals[y] / vals[2024]
        else:  # share rows
            cls = "unexplained"
            rule = "held at the 2021 share"
            share = r[2021]
            note = f"share {share:.6f} of {SHARE_GROUP.get(code, '')}; no official source for the modal split was read"
            hres = "no official modal split read"
            val = {y: None for y in (2024, 2035, 2050)}
        counts[cls] += 1
        out.append(["CR_ENERGY", code, name, unit, mode, last, rate_txt, const, a35, a50, hres, hsrc, cls, rule, psrc,
                    r4(val[2024]), r4(val[2035]), r4(val[2050]), r4(fp[2024]), r4(fp[2035]), r4(fp[2050]),
                    r4(kt[2024]), r4(kt[2035]), r4(kt[2050]), note])
    w(os.path.join(JOB, "demand_basis.csv"),
      ["model", "code", "name", "unit", "mode", "last_observed_year", "implied_rate_pct", "constant_rate", "avg_rate_to_2035_pct",
       "avg_rate_to_2050_pct", "history_check", "history_source_ids", "projection_class", "rule_or_method", "projection_source_ids",
       "value_2024", "value_2035", "value_2050", "fuel_pj_2024", "fuel_pj_2035", "fuel_pj_2050", "kt_co2e_2024", "kt_co2e_2035",
       "kt_co2e_2050", "note"], out)
    print("rows", len(out), dict(counts))

    # ---- loss_basis
    loss_rows = []
    for y in sorted(set(YEARS) | set(PEG_SALES)):
        if y < YEARS[0]:
            pt = (PEG_GEN[y] - PEG_TRANS[y]) / PEG_GEN[y] * 100
            pd_ = (PEG_TRANS[y] - PEG_SALES[y]) / PEG_TRANS[y] * 100
            ptot = (PEG_GEN[y] - PEG_SALES[y]) / PEG_GEN[y] * 100
            loss_rows.append([y, "", "", "", "", "", round(pt, 3), round(pd_, 3), round(ptot, 3), "", "", "", "",
                              f"CR-ICE-PEG2024 PDF p.77 Table 6.2 (historical): sales {PEG_SALES[y]}, transmission {PEG_TRANS[y]}, generation {PEG_GEN[y]} GWh",
                              "before the model's first year"])
            continue
        t = iar[(iar.TECHNOLOGY == "ELE_TRN") & (iar.YEAR == y)].Value.iloc[0]
        d = iar[(iar.TECHNOLOGY == "ELE_DTR") & (iar.YEAR == y)].Value.iloc[0]
        mt, md = (1 - 1 / t) * 100, (1 - 1 / d) * 100
        tot = (1 - 1 / (t * d)) * 100
        if y in PEG_SALES:
            pt = (PEG_GEN[y] - PEG_TRANS[y]) / PEG_GEN[y] * 100
            pd_ = (PEG_TRANS[y] - PEG_SALES[y]) / PEG_TRANS[y] * 100
            ptot = (PEG_GEN[y] - PEG_SALES[y]) / PEG_GEN[y] * 100
            kind = "historical" if y <= 2023 else "projection (medium)"
            src = f"CR-ICE-PEG2024 PDF p.77 Table 6.2 ({kind}): sales {PEG_SALES[y]}, transmission {PEG_TRANS[y]}, generation {PEG_GEN[y]} GWh"
            ben = ""
            if y == 2022:
                ben = f"{4210.55 / (38339.88 + 4210.55) * 100:.2f}"
            loss_rows.append([y, t, d, round(mt, 3), round(md, 3), round(tot, 3), round(pt, 3), round(pd_, 3), round(ptot, 3),
                              round(mt - pt, 3), round(md - pd_, 3), round(tot - ptot, 3), ben, src,
                              "ratio held at the same value in every year; the operator's factors are published separately"])
        else:
            loss_rows.append([y, t, d, round(mt, 3), round(md, 3), round(tot, 3), "", "", "", "", "", "", "", "",
                              "ratio held; no operator value for this year read" if y > 2040 else "ratio held; operator table not read for this year"])
    w(os.path.join(JOB, "loss_basis.csv"),
      ["year", "ele_trn_ratio", "ele_dtr_ratio", "model_transmission_loss_pct_of_input", "model_distribution_loss_pct_of_input",
       "model_total_loss_pct_of_generation", "operator_transmission_loss_pct_of_generation", "operator_distribution_loss_pct_of_transmission",
       "operator_total_loss_pct_of_generation", "diff_transmission_pts", "diff_distribution_pts", "diff_total_pts",
       "balance_2022_loss_pct_of_final_plus_losses", "source", "note"], loss_rows)

    # ---- gdp_basis
    GDP_NOTE = {
        2022: "BCCR Memoria Anual 2023 (March 2024 estimate); the 2025 annual report's 2020-2024 average of 3.7 percent implies a later revision; the revised value is in the BCCR national accounts database, not opened (manual_downloads.csv)",
        2023: "BCCR Memoria Anual 2024 (March 2025 estimate, also 5.1 in the 2023 report); later revision implied as for 2022; revised value not opened (manual_downloads.csv)",
        2024: f"BCCR Memoria Anual 2025 (July 2026); the 2024 report printed {GDP_2024_EARLIER[0]} percent, to which the model value rounds",
        2025: "BCCR Memoria Anual 2025 (July 2026); the October 2026 monetary policy report prints the same 4.6",
    }
    g = []
    for y in range(2022, 2051):
        mv = float(pj.loc[y, "Variation_GDP"])
        if y in GDP_HIST:
            ov, sid = GDP_HIST[y][0], GDP_HIST[y][1]
        elif y in BCCR:
            ov, sid = BCCR[y], "CR-BCCR-IPM2026-10"
        else:
            ov, sid = None, ""
        g.append(["GDP growth (percent)", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", y, mv,
                  "" if ov is None else round(ov, 3), sid, "" if ov is None else f"diff {mv - ov:+.3f}",
                  "drives the four transport demands (compiler: demand(y) = demand(y-1) x (1 + elasticity x GDP growth / 100))",
                  GDP_NOTE.get(y, "no official projection read beyond 2028" if ov is None else "")])
    xl = openpyxl.load_workbook(os.path.join(MODEL, "A2_Extra_Inputs", "A-Xtra_Projections.xlsx"))
    ws = xl.worksheets[0]
    hdr = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=False):
        y = row[0].value
        if y is None:
            continue
        for col in ("e_Passenger", "e_Freight", "e_Public"):
            cell = row[hdr.index(col)]
            g.append([f"elasticity {col}", "A2_Extra_Inputs/A-Xtra_Projections.xlsx", "Projections", y, round(float(pj.loc[y, col]), 6),
                      "", "", "", "multiplies GDP growth for the transport demands",
                      ("cell formula " + str(cell.value) if isinstance(cell.value, str) else "typed value") + "; no source"])
    gr = openpyxl.load_workbook(os.path.join(MODEL, "_GDP_Ref.xlsx"), data_only=True)
    for s in gr.worksheets:
        hh = [c.value for c in s[1]]
        for row in s.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            for j, hname in enumerate(hh[1:], start=1):
                if hname is None or row[j] is None:
                    continue
                g.append([f"_GDP_Ref {s.title} {hname}", "_GDP_Ref.xlsx", s.title, row[0], row[j], "",
                          "CR-BCCR-MA2019;CR-BCCR-MA2021" if s.title == "GDP" else "", "",
                          "read by the B1 runner only to divide results by GDP (GDP sheet); not used for demand" if s.title == "GDP"
                          else "not read by the compiler or the B1 runner",
                          "not Costa Rica data (2019 +3.87 and 2020 -1.52 percent; Costa Rica: central bank "
                          f"{GH[2019]:.1f} and {GH[2020]:.1f}); the same table sits in other countries' folders" if s.title == "GDP" else "no source"])
    w(os.path.join(JOB, "gdp_basis.csv"),
      ["item", "file", "sheet", "year", "model_value", "official_value", "source_id", "difference", "use_in_model", "note"], g)


if __name__ == "__main__":
    main()
