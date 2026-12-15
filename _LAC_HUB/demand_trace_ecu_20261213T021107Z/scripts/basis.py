"""Steps 3 to 6 of the Ecuador demand trace: projection basis, grid losses, GDP table, hydrocarbon chain,
emissions by activity and recalculation candidates. No model file is changed.

Reads demand_inventory.csv, history_check.csv and ben_matrix.csv (written by inventory.py and ben_parse.py),
the compiled BAU parameters, the PLANMICC lead workbooks (only to say what is known) and the downloaded
official documents. Writes demand_basis.csv, loss_basis.csv, gdp_basis.csv, hydrocarbon_chain.csv,
emissions_by_activity.csv, recalculation_candidates.csv and lead_reproduction.csv.
Usage: python -I basis.py
"""
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trace_common import (BEN_MAP, JOB, MODEL, PJ_PER_KBEP, YEARS, ben, compiled_demand,  # noqa: E402
                          within)

BAU = MODEL / "B1_Output_Params" / "BAU"
A1 = MODEL / "A1_Outputs"
DL = JOB / "downloads"

# ----------------------------------------------------------------------------------------------
# official values read on their pages (value as printed; page numbers are PDF pages)
# ----------------------------------------------------------------------------------------------
# BCE Programacion Macroeconomica 2026-2030 (Sept 2026), Tabla 2, PDF p.32: crude exports, millions of barrels
BCE_CRUDE_EXPORT_PROJ = {2025: 119.2, 2026: 120.8, 2027: 114.3, 2028: 111.4, 2029: 113.0, 2030: 113.5}
# same document, Figura 31 (PDF p.46) and Tabla 8 (PDF p.47): real GDP, million USD chained 2018, growth percent
BCE_GDP = {2024: 113017, 2025: 117228, 2026: 120389, 2027: 123425, 2028: 126926, 2029: 129871, 2030: 132722}
BCE_GDP_GROWTH = {2025: 3.7, 2026: 2.7, 2027: 2.5, 2028: 2.8, 2029: 2.3, 2030: 2.2}
# BEN 2024 Tabla 6.1 (PDF p.119), total GDP, million USD chained 2018, national accounts of the BCE
BEN_GDP = {2018: 107479, 2019: 107657, 2020: 97704, 2021: 107297, 2022: 113934, 2023: 116618, 2024: 113123}
# BEN 2024 Factores de Conversion (PDF p.158): 1 kBBL of crude = 1.0015 kBEP
KBEP_PER_KBBL_CRUDE = 1.0015
# ARCONEL Estadistica 2024: Tabla Nro. 89 (PDF p.90) transmission losses percent of energy received;
# Tabla Nro. 136 (PDF p.132) distribution losses percent of energy available. 2019 is not printed in Tabla 89.
ARCONEL_TRANS = {2018: 3.22, 2019: None, 2020: 3.32, 2021: 3.43, 2022: 3.08, 2023: 3.28, 2024: 3.58}
ARCONEL_DIST = {2018: 11.39, 2019: 11.95, 2020: 12.78, 2021: 13.05, 2022: 13.25, 2023: 15.03, 2024: 15.58}
# PME 2023-2032, Tabla No. 1-14 (PDF p.52): distribution loss targets, percent
PME_DIST_TARGET = {2023: 14.72, 2024: 14.70, 2025: 13.22, 2026: 12.22, 2027: 11.22, 2028: 10.78, 2029: 10.33,
                   2030: 9.89, 2031: 9.44, 2032: 9.00}
# PME 2023-2032 mean annual growth of electricity consumption 2023-2032 by group (PDF p.114-116)
PME_ELEC_RATE = {"residential": 3.02, "commercial": 3.9, "industrial": 5.8, "others": 4.8}
# INEC Estimaciones y Proyecciones de Poblacion, revision 2024, table 1.1, row Total Nacional: persons
INEC_POP = {2024: 17966573, 2035: 19515303, 2050: 21141923}
# BEN 2024 Tabla 8.4 (PDF p.142): GHG emissions by activity, kt CO2 eq
BEN_EMIS = {
    "PRODUCCION": {2021: 183, 2022: 187, 2023: 185},
    "CENTRALES ELECTRICAS": {2021: 1505, 2022: 2557, 2023: 3785},
    "AUTOPRODUCTORES": {2021: 3161, 2022: 3281, 2023: 3225},
    "CENTRO DE GAS": {2021: 734, 2022: 601, 2023: 554},
    "CONSUMO PROPIO": {2021: 1664, 2022: 1675, 2023: 1622},
    "TRANSPORTE": {2021: 19338, 2022: 20381, 2023: 22319},
    "INDUSTRIA": {2021: 4978, 2022: 5102, 2023: 4552},
    "RESIDENCIAL": {2021: 3368, 2022: 3402, 2023: 3461},
    "COMERCIAL, SERV. PUB.": {2021: 518, 2022: 645, 2023: 529},
    "AGRO, PESCA, MINER.": {2021: 489, 2022: 471, 2023: 461},
    "OTROS SECTORES": {2021: 2793, 2022: 3452, 2023: 2551},
    "TOTAL": {2021: 38730, 2022: 41754, 2023: 43243},
}

S_BEN24, S_BEN23, S_BEN23E, S_PLANMICC, S_PME, S_ARCONEL, S_BCE_IPM, S_BCE_SERIE, S_INEC = (
    "ECU-S01", "ECU-S02", "ECU-S03", "ECU-S04", "ECU-S05", "ECU-S06", "ECU-S07", "ECU-S08", "ECU-S09")

# ----------------------------------------------------------------------------------------------
# projection classes, by row (see GAPS for the judgement calls)
# ----------------------------------------------------------------------------------------------
PLAN_EXACT = ["E5AGRGSL", "E5AGRLPG", "E5COMDSL", "E5COMELE", "E5COMFOI", "E5COMLPG", "E5CONDSL", "E5CONELE",
              "E5CONGSL", "E5CONKER", "E5CONLPG", "E5INDDSL", "E5INDELE", "E5INDFIR", "E5INDFOI", "E5INDGSL",
              "E5INDLPG", "E5INDNGS", "E5RESFIR"]
IND_GROUP = ["E5INDCOK", "E5INDCOA", "E5INDRDF", "E5INDOID"]
TRANSPORT_GROUP = ["E5TCADSL", "E5TCAGSL", "E5TRODSL", "E5TROGSL", "E5TROLPG", "E5TROELE", "E5TAEGSL", "E5TAEJET",
                   "E5TMADSL", "E5TMAGSL", "E5ALLTRNJET"]
HELD_AT_2023 = ["E5CONOPE", "E5INDBIM", "E5COMGSL"]
DRIVER = {"RES": "population", "COM": "GDP of trade and services", "IND": "GDP of manufacturing",
          "AGR": "GDP of agriculture, forestry and fishing", "CON": "no driver named (construction and other sectors)"}


def plan_rows():
    p = pd.read_excel(A1 / "A-O_Demand_PLANMICC.xlsx", "Demand_Projection").set_index("Fuel/Tech")
    m = pd.read_excel(A1 / "PLANMICC_extension_mapping.xlsx").set_index("ext_code")
    return p, m


def lead_reproduction(comp):
    """How closely the model's year-on-year changes from 2024 follow the PLANMICC model table (a lead)."""
    p, m = plan_rows()
    ind = [i for i in p.index if str(i).startswith("E5_IND")]
    ind_sum = p.loc[ind, list(range(2023, 2051))].astype(float).sum()
    out = []
    for code in comp.index:
        v = comp.loc[code]
        st = m.loc[code, "source_type"] if code in m.index else ""
        sid = m.loc[code, "source_id"] if code in m.index else ""
        if st == "plan_code" and sid in p.index:
            s = p.loc[sid, list(range(2023, 2051))].astype(float)
        elif st == "proxy_group" and sid == "industrial":
            s = ind_sum
        else:
            s = None
        dev = np.nan
        if s is not None and v[2023] != 0 and (s != 0).all():
            dev = max(abs(v[y] / v[y - 1] - s[y] / s[y - 1]) for y in range(2024, 2051))
        out.append({"code": code, "lead_mapping_type": st, "lead_row": sid,
                    "max_abs_diff_of_yearly_growth_2024_2050": "" if np.isnan(dev) else f"{dev:.2e}"})
    df = pd.DataFrame(out)
    df.to_csv(JOB / "lead_reproduction.csv", index=False, lineterminator="\n")
    return df.set_index("code")


def bce_crude_exports_kbbl():
    """Annual crude exports, thousand barrels: sum of the twelve monthly values of BCE row
    'TOTAL EXPORTACIONES DE PETROLEO (miles de barriles)'."""
    wb = openpyxl.load_workbook(DL / "arch" / "BCE_SerieCifrasPetroleras.xlsx", read_only=True, data_only=True)
    ws = wb["Petróleo"]
    rows = list(ws.iter_rows(values_only=True))
    year_row = rows[1]
    years = {}
    cur = None
    for j, c in enumerate(year_row):
        if isinstance(c, int):
            cur = c
        if cur is not None:
            years.setdefault(cur, []).append(j)
    target = None
    for i, r in enumerate(rows):
        if isinstance(r[1], str) and r[1].strip().upper().startswith("TOTAL EXPORTACIONES DE PETR") and "barriles" in r[1]:
            target = (i + 1, r)
            break
    rownum, r = target
    out = {}
    for y, cols in years.items():
        vals = [r[j] for j in cols if j < len(r) and isinstance(r[j], (int, float))]
        if len(vals) == 12:
            out[y] = sum(vals)
    return rownum, out


def classify(inv, hist, lead, comp, b):
    rows = []
    hc = hist[hist.role == "history check"]
    rownum, exp = bce_crude_exports_kbbl()
    for _, r in inv.iterrows():
        code = r["code"]
        v = np.array([float(r[str(y)]) for y in YEARS])
        h = hc[hc.code == code]
        if h.empty:
            hres, hids = "not an energy flow of the balance", ""
        elif (h.match == "").all():
            hres, hids = "no balance cell (the balance has no such category)", ""
        elif (h.match == "yes").all():
            hres, hids = "match 2021-2023", f"{S_BEN23}"
        else:
            bad = h[h.match == "no"]
            hres = "no match: " + "; ".join(f"{int(x.year)} model {x.model_pj:.3f} vs balance {x.balance_pj:.3f} PJ ({x.diff_pj:+.3f})" for _, x in bad.iterrows())
            hids = f"{S_BEN23}"
        last_obs = "2023" if hres.startswith("match") else "none"
        cls, rule, sids, note = "", "", "", ""
        sector = code[2:5]
        if np.allclose(v, 0):
            cls = "method recoverable"
            if code.startswith("E5ALLTRN"):
                rule = "Zero in every year; transport fuel use is carried by the split transport rows."
            elif code in ("E6TRNOMOT",):
                rule = "Zero in every year (no non-motorised transport demand is set)."
            else:
                rule = "Zero in every year; the balance shows no such consumption in 2021 to 2023."
            sids = S_BEN23 if code in BEN_MAP and BEN_MAP[code] else ""
        elif code == "Techs_Rail":
            cls = "method recoverable"
            rule = "Flat share 1 (mode Flat): all floating freight demand goes to the one rail technology set."
        elif code in HELD_AT_2023:
            cls = "method recoverable"
            rule = "Held at the 2023 balance value in every later year."
            sids = S_BEN23
            last_obs = "2023"
        elif code == "E5EXPCRU":
            cls = "method recoverable"
            vol = {y: exp[y] for y in range(2021, 2026)}
            for y, mb in BCE_CRUDE_EXPORT_PROJ.items():
                if y > 2025:
                    vol[y] = mb * 1000
            for y in range(2031, 2051):
                vol[y] = BCE_CRUDE_EXPORT_PROJ[2030] * 1000
            rule_pj = {y: vol[y] * KBEP_PER_KBBL_CRUDE * PJ_PER_KBEP for y in YEARS}
            devs = {y: (v[y - 2021] - rule_pj[y]) / rule_pj[y] for y in YEARS}
            worst = max(devs.items(), key=lambda kv: abs(kv[1]))
            ok = all(within(v[y - 2021], rule_pj[y]) for y in YEARS)
            rule = ("Crude exports in barrels of the central bank (2021-2025 observed, sum of the monthly values; "
                    "2026-2030 its projection; the 2030 value held to 2050) times 1.0015 kBEP per kBBL; "
                    f"reproduces every year within the tolerance: {ok}; largest difference {100 * worst[1]:+.2f} percent in {worst[0]}.")
            sids = f"{S_BCE_SERIE}; {S_BCE_IPM}; {S_BEN24}"
            last_obs = "2025"
            note = ("The model's own factor is 5.7787 GJ per barrel (0.69 percent below the balance factor), so every year sits 0.69 percent "
                    "below the rule; the volumes themselves are the central bank's exactly. "
                    "The balance's crude exports are 2.8 and 2.3 percent below the central bank volumes in 2021 and 2022.")
            if not ok:
                cls = "unexplained"
        else:
            cls = "unexplained"
            known = []
            ld = lead.loc[code] if code in lead.index else None
            if code in PLAN_EXACT:
                known.append("From 2024 the 2023 balance value grows with the year-on-year changes of the matching row of the "
                             f"PLANMICC model's demand table ({ld.lead_row}; largest growth difference {ld.max_abs_diff_of_yearly_growth_2024_2050}).")
                known.append(f"PLANMICC 2024 (PDF p.99, Tabla 13) names the driver of this sector ({DRIVER.get(sector, 'sectoral GDP')}) "
                             "and the central bank as GDP source, but prints neither the projected values nor the rates or elasticities.")
                sids = S_PLANMICC
            elif code in IND_GROUP:
                known.append("From 2024 the row grows with the year-on-year change of the sum of the industrial rows of the "
                             f"PLANMICC model's demand table (largest growth difference {ld.max_abs_diff_of_yearly_growth_2024_2050}).")
                known.append("PLANMICC 2024 Tabla 13 names GDP of manufacturing as the driver; no values or rates are printed.")
                sids = S_PLANMICC
            elif code in TRANSPORT_GROUP:
                g = [v[i] / v[i - 1] - 1 for i in range(3, 9)]
                known.append("From 2025 all transport rows share one alternating yearly change ("
                             + ", ".join(f"{100 * x:+.1f}" for x in g[1:]) + " percent ...), "
                             "close to the year-on-year change of the freight diesel line of the PLANMICC data workbook; "
                             "an alternating rate has no economic reading.")
                if code in ("E5TRODSL", "E5TROELE", "E5TROGSL"):
                    known.append(f"2024 change {100 * g[0]:+.1f} percent differs from the common rate.")
                known.append("PLANMICC 2024 Tabla 13 names transport GDP and population as drivers; no values or rates are printed.")
                sids = S_PLANMICC
            elif code in ("E5RESELE", "E5RESLPG"):
                known.append("From 2024 the row follows the PLANMICC model row except a one-year step in 2026 "
                             f"({100 * (v[5] / v[4] - 1):+.2f} percent); PLANMICC 2024 Tabla 13 names population as the driver.")
                sids = S_PLANMICC
            elif code == "E5RESNGS":
                known.append("Held at 0.0395 PJ to 2025, then a 50 percent step to 0.0593 PJ held to 2050.")
            elif code == "E5AGRDSL":
                known.append("Held at 0.4358 PJ (2023) to 2049, then 0.534 PJ in 2050 (a 22.5 percent step in the last year).")
            elif code == "E5EXPDSL":
                known.append("1.0 PJ in every year to 2049 and 0.313 PJ in 2050; the balance shows diesel exports of 3.94 PJ in 2021 and none in 2022 or 2023.")
            elif code == "E5EXPFOI":
                g = [100 * (v[i] / v[i - 1] - 1) for i in range(3, 8)]
                known.append("2021-2023 equal the balance; from 2024 an irregular path (" + ", ".join(f"{x:+.1f}" for x in g)
                             + " percent ...) that follows neither the PLANMICC row nor the central bank's derivative export projection; "
                             "the balance gives 37.44 PJ for 2024 against the model's 60.51 PJ.")
            elif code == "E5VEGWAS":
                known.append("0.022 PJ in every year; the balance has no vegetal waste use in industry (other biomass is zero).")
            elif code == "E5TROBGS":
                known.append("0.789 PJ in 2021 and 0.925 PJ from 2022 to 2049, 1.149 PJ in 2050; the balance shows no biofuel use in transport "
                             "(ethanol is blended into gasoline and counted there).")
            elif code == "E6TDFREHEA":
                known.append("A floating freight service demand of 1.11 Gtkm in 2021 rising 0.01 Gtkm a year to 1.40 in 2050, "
                             "carried by the rail set; no energy balance counterpart.")
            rule = " ".join(known)
        rows.append({
            "model": "ECU_Energy", "code": code, "name": r["name"], "unit": r["unit"], "mode": r["mode"],
            "last_observed_year": last_obs,
            "constant_rate": r["constant_rate"],
            "avg_rate_2023_2035_pct": r["avg_rate_to_2035_pct"], "avg_rate_2023_2050_pct": r["avg_rate_to_2050_pct"],
            "first_growth_rates_2024_on_pct": r["growth_first_years_pct"],
            "history_check": hres, "history_source_ids": hids,
            "projection_class": cls, "rule_or_what_is_known": rule, "projection_source_ids": sids,
            "pj_2024": r["pj_2024"], "pj_2035": r["pj_2035"], "pj_2050": r["pj_2050"],
            "kt_co2e_2024": r["kt_co2e_2024"], "kt_co2e_2035": r["kt_co2e_2035"], "kt_co2e_2050": r["kt_co2e_2050"],
            "note": note,
        })
    return pd.DataFrame(rows), rownum, exp


def losses():
    i = pd.read_csv(BAU / "InputActivityRatio.csv")
    out = []
    for tech, pub, pubname in (("ELE_TRANS", ARCONEL_TRANS, "transmission losses, percent of energy received (ARCONEL Tabla 89)"),
                               ("ELE_DIST", ARCONEL_DIST, "distribution losses, percent of energy available (ARCONEL Tabla 136)")):
        x = i[i.TECHNOLOGY == tech].set_index("YEAR").Value
        for y in range(2018, 2051):
            ratio = float(x.get(y, np.nan))
            implied = 100 * (1 - 1 / ratio) if not np.isnan(ratio) else np.nan
            p = pub.get(y)
            target = PME_DIST_TARGET.get(y) if tech == "ELE_DIST" else None
            if y < 2021 and p is None:
                continue
            if y > 2032 and tech == "ELE_TRANS" and y not in (2035, 2040, 2045, 2050):
                continue
            if y > 2032 and tech == "ELE_DIST" and y not in (2035, 2040, 2045, 2050):
                continue
            out.append({
                "step": tech, "year": y,
                "model_input_per_output": "" if np.isnan(ratio) else ratio,
                "model_loss_pct_of_input": "" if np.isnan(implied) else round(implied, 3),
                "published_loss_pct": "" if p is None else p,
                "published_measure": pubname if p is not None else ("not printed" if y <= 2024 else ""),
                "difference_pct_points": "" if (p is None or np.isnan(implied)) else round(implied - p, 2),
                "pme_distribution_target_pct": "" if target is None else target,
                "source_ids": S_ARCONEL + ("; " + S_PME if target is not None else ""),
            })
    return pd.DataFrame(out)


def gdp():
    g = pd.read_excel(MODEL / "_GDP_Ref.xlsx", "GDP")
    el = pd.read_excel(MODEL / "_GDP_Ref.xlsx", "Elasticities")
    it = pd.read_excel(MODEL / "_GDP_Ref.xlsx", "Intensities")
    out = []
    for _, r in g.iterrows():
        y = int(r.Year)
        off = BEN_GDP.get(y) or BCE_GDP.get(y)
        src = S_BEN24 if y in BEN_GDP else (S_BCE_IPM if y in BCE_GDP else "")
        offg = BCE_GDP_GROWTH.get(y)
        if offg is None and y in BEN_GDP and y - 1 in BEN_GDP:
            offg = round(100 * (BEN_GDP[y] / BEN_GDP[y - 1] - 1), 2)
        out.append({"sheet": "GDP", "year": y, "model_value": round(float(r.GDP), 3),
                    "model_growth_pct": "" if pd.isna(r.GDP_Growth) else float(r.GDP_Growth),
                    "official_value": "" if off is None else off,
                    "official_unit": "" if off is None else "million USD chained 2018",
                    "official_growth_pct": "" if offg is None else offg,
                    "level_difference_pct": "" if off is None else round(100 * (float(r.GDP) / off - 1), 2),
                    "source_ids": src,
                    "use_in_model": "denominator of result ratios per GDP in the B1 results writer; drives no demand"})
    for sheet, df in (("Elasticities", el), ("Intensities", it)):
        for _, r in df.dropna(how="all", subset=df.columns[1:]).iterrows():
            for c in df.columns[1:]:
                out.append({"sheet": sheet, "year": int(r.Year), "model_value": r[c], "model_growth_pct": "",
                            "official_value": "", "official_unit": "", "official_growth_pct": "",
                            "level_difference_pct": "", "source_ids": "",
                            "use_in_model": f"{c}: read by no Ecuador demand (no GDP-coupled row); source not recorded"})
    return pd.DataFrame(out)


def hydrocarbon_chain(b, comp):
    lo = pd.read_csv(BAU / "TotalTechnologyAnnualActivityLowerLimit.csv")
    up = pd.read_csv(BAU / "TotalTechnologyAnnualActivityUpperLimit.csv")
    iar = pd.read_csv(BAU / "InputActivityRatio.csv")
    dem = comp

    def lim(df, t, y):
        x = df[(df.TECHNOLOGY == t) & (df.YEAR == y)]
        return float(x.Value.iloc[0]) if not x.empty else np.nan

    def bv(y, row, col):
        x = b[(b.edition == "BEN 2024") & (b.year == y) & (b.row == row) & (b.column == col)]
        return float(x.kbep.iloc[0]) * PJ_PER_KBEP if not x.empty else np.nan

    prod_cols = {"DSL": "DIESEL OIL", "GSL": "GASOLINA", "LPG": "GAS LICUADO DE PETROLEO", "JET": "KEROSENE/JETFUEL",
                 "FOI": "FUEL OIL"}
    e1 = {"DSL": "E1DSL", "GSL": "E1GSL", "LPG": "E1LPG", "JET": "E1JET", "FOI": "E1FO1"}
    exp_dem = {"DSL": "E5EXPDSL", "JET": "E5EXPJET", "FOI": "E5EXPFOI"}
    # fixed final demand on each E1 product: demand rows whose T5 technology takes that fuel
    oar = pd.read_csv(BAU / "OutputActivityRatio.csv")
    t5_fuel = {}
    for f in dem.index:
        techs = oar[oar.FUEL == f].TECHNOLOGY.unique()
        if len(techs) == 1:
            ins = iar[(iar.TECHNOLOGY == techs[0]) & (iar.YEAR == 2021)].FUEL.unique()
            if len(ins) == 1:
                t5_fuel[f] = ins[0]
    out = []
    for y in range(2018, 2051):
        if y > 2024 and y not in (2025, 2030, 2035, 2040, 2050):
            continue
        has_bal = y <= 2024
        has_mod = y >= 2021

        def add(item, product, bal, mlo=np.nan, mup=np.nan, note=""):
            agree = ""
            if has_bal and has_mod and item != "imports" and not np.isnan(bal) and not (np.isnan(mlo) and np.isnan(mup)):
                lo_ = mlo if not np.isnan(mlo) else mup
                up_ = mup if not np.isnan(mup) else mlo
                tol = max(0.05, 0.02 * abs(bal))
                agree = "yes" if (lo_ - tol) <= bal <= (up_ + tol) else "no"
            out.append({"year": y, "item": item, "product": product,
                        "balance_pj": "" if (not has_bal or np.isnan(bal)) else round(bal, 3),
                        "model_lower_pj": "" if (not has_mod or np.isnan(mlo)) else round(mlo, 3),
                        "model_upper_pj": "" if (not has_mod or np.isnan(mup)) else round(mup, 3),
                        "agree": agree, "note": note})

        add("crude produced", "crude", bv(y, "PRODUCCION", "PETROLEO") if has_bal else np.nan,
            lim(lo, "EXTT_CRU", y), lim(up, "EXTT_CRU", y), "model EXTT_CRU")
        add("crude exported", "crude", bv(y, "EXPORTACION", "PETROLEO") if has_bal else np.nan,
            dem.loc["E5EXPCRU", y] if has_mod else np.nan, dem.loc["E5EXPCRU", y] if has_mod else np.nan,
            "model demand E5EXPCRU (fixed)")
        ref_total_lo = sum(lim(lo, f"REF_{p}", y) for p in prod_cols) if has_mod else np.nan
        ref_total_up = sum(lim(up, f"REF_{p}", y) for p in prod_cols) if has_mod else np.nan
        add("crude refined (refinery input)", "crude", -bv(y, "REFINERIAS", "PETROLEO") if has_bal else np.nan,
            ref_total_lo, ref_total_up, "model: sum of REF_* output (one unit of crude per unit of product, no refinery loss)")
        add("crude own use", "crude", bv(y, "CONSUMO PROPIO", "PETROLEO") if has_bal else np.nan, np.nan, np.nan,
            "model holds no crude own use")
        add("crude to autoproducers", "crude", -bv(y, "AUTOPRODUCTORES", "PETROLEO") if has_bal else np.nan, np.nan, np.nan,
            "model: PPCRU burns E1CRU (activity endogenous)")
        for p, col in prod_cols.items():
            add("refinery output", p, bv(y, "REFINERIAS", col) if has_bal else np.nan,
                lim(lo, f"REF_{p}", y) if has_mod else np.nan, lim(up, f"REF_{p}", y) if has_mod else np.nan,
                f"model REF_{p}" + (" (output fuel E1FOI, used by no technology)" if p == "FOI" else ""))
            add("imports", p, bv(y, "IMPORTACION", col) if has_bal else np.nan, 0.0 if has_mod else np.nan,
                lim(up, f"DIST_{p}", y) if has_mod else np.nan, f"model DIST_{p}: no lower limit, upper {lim(up, f'DIST_{p}', 2021) if has_mod else ''}")
            ed = exp_dem.get(p)
            add("exports", p, bv(y, "EXPORTACION", col) if has_bal else np.nan,
                dem.loc[ed, y] if (has_mod and ed) else (0.0 if has_mod else np.nan),
                dem.loc[ed, y] if (has_mod and ed) else (0.0 if has_mod else np.nan),
                f"model demand {ed}" if ed else "model has no export demand for this product")
            add("own use", p, bv(y, "CONSUMO PROPIO", col) if has_bal else np.nan, np.nan, np.nan,
                "model: PROCRU takes E0 fuels per unit of refined crude, supplied only by DIST_* imports")
            if p in ("DSL", "FOI", "GSL"):
                add("marine bunkers", p, bv(y, "BUNKERS / BUNKERS MARINOS", col) if has_bal else np.nan, np.nan, np.nan,
                    "model has no marine bunker demand")
            if p == "JET":
                add("aviation bunkers", p, bv(y, "BUNKERS / BUNKERS AEREOS", col) if has_bal else np.nan,
                    dem.loc["E5ALLTRNJET", y] if has_mod else np.nan, dem.loc["E5ALLTRNJET", y] if has_mod else np.nan,
                    "model demand E5ALLTRNJET")
            if has_mod:
                fixed = sum(dem.loc[f, y] for f, fu in t5_fuel.items() if fu == e1[p])
                forced = lim(lo, f"REF_{p}", y)
                if p == "FOI":
                    excess = forced
                    note = ("forced refinery output lands on E1FOI, which no technology takes: all of it is discarded; "
                            f"fixed final demand on E1FO1 (domestic plus exports) is {fixed:.2f} PJ, met by imports")
                else:
                    excess = max(0.0, forced - fixed)
                    note = (f"forced output {forced:.2f} PJ against fixed final demand {fixed:.2f} PJ on {e1[p]} "
                            "(power plants and own use can add use)")
                out.append({"year": y, "item": "forced refinery output above fixed final demand", "product": p,
                            "balance_pj": "", "model_lower_pj": round(excess, 3), "model_upper_pj": "",
                            "agree": "", "note": note})
                if p == "FOI":
                    out.append({"year": y, "item": "forced refinery output above fixed final demand, if REF_FOI fed E1FO1",
                                "product": p, "balance_pj": "", "model_lower_pj": round(max(0.0, forced - fixed), 3),
                                "model_upper_pj": "", "agree": "",
                                "note": "the model has no marine bunker demand and no fuel oil own use outside PROCRU"})
        if has_bal:
            add("refinery output, other petroleum products (reduced crude, residues)", "OTHER",
                bv(y, "REFINERIAS", "OTROS PRODUCTOS DE PETROLEO Y GAS"), np.nan, np.nan, "not in the model")
            add("exports, other petroleum products", "OTHER", bv(y, "EXPORTACION", "OTROS PRODUCTOS DE PETROLEO Y GAS"),
                np.nan, np.nan, "not in the model")
            add("refinery output, refinery gas", "GRE", bv(y, "REFINERIAS", "GAS DE REFINERIA"), np.nan, np.nan,
                "model: E0GRE taken by PROCRU, supplied by no refinery")
    return pd.DataFrame(out)


def emissions_by_activity(inv):
    groups = {
        "TRANSPORTE": ["E5TCADSL", "E5TCAGSL", "E5TRODSL", "E5TROGSL", "E5TROLPG", "E5TROELE", "E5TROBGS", "E5TRONGS",
                       "E5TROFOI", "E5TRNFOI", "E5TAEGSL", "E5TAEJET", "E5TMADSL", "E5TMAGSL", "E5TMAFOI"],
        "INDUSTRIA": ["E5INDCOK", "E5INDDSL", "E5INDELE", "E5INDFOI", "E5INDLPG", "E5INDNGS", "E5INDGSL", "E5INDFIR",
                      "E5INDBIM", "E5VEGWAS", "E5INDCOA", "E5INDRDF", "E5INDOID", "E5INDHYD"],
        "RESIDENCIAL": ["E5RESELE", "E5RESLPG", "E5RESNGS", "E5RESKER", "E5RESFIR"],
        "COMERCIAL, SERV. PUB.": ["E5COMDSL", "E5COMELE", "E5COMFOI", "E5COMLPG", "E5COMGSL"],
        "AGRO, PESCA, MINER.": ["E5AGRDSL", "E5AGRLPG", "E5AGRGSL", "E5AGROTP"],
        "OTROS SECTORES": ["E5CONDSL", "E5CONELE", "E5CONLPG", "E5CONGSL", "E5CONKER", "E5CONOPE", "E5CONFOI"],
    }
    ef = pd.read_csv(BAU / "EmissionActivityRatio.csv")
    oar = pd.read_csv(BAU / "OutputActivityRatio.csv")
    inv = inv.set_index("code")
    out = []
    for y in (2021, 2022, 2023):
        tot = 0.0
        for g, codes in groups.items():
            kt = 0.0
            for c in codes:
                t = oar[oar.FUEL == c].TECHNOLOGY.unique()[0]
                x = ef[(ef.TECHNOLOGY == t) & (ef.YEAR == y) & (ef.EMISSION == "CO2e_DE")]
                f = float(x.Value.iloc[0]) if not x.empty else 0.0
                kt += float(inv.loc[c, str(y)]) * f * 1000
            tot += kt
            out.append({"year": y, "activity": g, "balance_kt_co2e": BEN_EMIS[g][y], "model_demand_side_kt_co2e": round(kt, 1),
                        "difference_kt": round(kt - BEN_EMIS[g][y], 1),
                        "note": "model: demand rows times the CO2e_DE factor of the supplying technology",
                        "source_ids": S_BEN24})
        for g in ("PRODUCCION", "CENTRALES ELECTRICAS", "AUTOPRODUCTORES", "CENTRO DE GAS", "CONSUMO PROPIO"):
            note = {"PRODUCCION": "model: EXTT_CRU fugitive label CO2e_FUG (activity endogenous)",
                    "CENTRALES ELECTRICAS": "model: power plants, label CO2e_PP (activity endogenous)",
                    "AUTOPRODUCTORES": "model: oil-field and industrial own generation only through PPCRU, PPRDSL, PPRNGS, PPILPG, PPIBIM (label CO2e_PP)",
                    "CENTRO DE GAS": "model holds no gas processing centre",
                    "CONSUMO PROPIO": "model: PROCRU label CO2e_REF on refined crude only; no crude, field or pipeline own use"}[g]
            out.append({"year": y, "activity": g, "balance_kt_co2e": BEN_EMIS[g][y], "model_demand_side_kt_co2e": "",
                        "difference_kt": "", "note": note, "source_ids": S_BEN24})
        out.append({"year": y, "activity": "SUM OF FINAL CONSUMPTION ACTIVITIES", "balance_kt_co2e": sum(BEN_EMIS[g][y] for g in groups),
                    "model_demand_side_kt_co2e": round(tot, 1),
                    "difference_kt": round(tot - sum(BEN_EMIS[g][y] for g in groups), 1), "note": "", "source_ids": S_BEN24})
        out.append({"year": y, "activity": "TOTAL", "balance_kt_co2e": BEN_EMIS["TOTAL"][y], "model_demand_side_kt_co2e": "",
                    "difference_kt": "", "note": "", "source_ids": S_BEN24})
    return pd.DataFrame(out)


def gdp_factor():
    """Cumulative growth factor from 2024: BCE real GDP growth 2025-2030, 2030 growth held after 2030."""
    f = {2024: 1.0}
    for y in range(2025, 2051):
        g = BCE_GDP_GROWTH.get(y, BCE_GDP_GROWTH[2030])
        f[y] = f[y - 1] * (1 + g / 100)
    return f


def candidates(basis, inv, b):
    """Unexplained rows ranked by 2050 emissions at the model factor, with a plain official method."""
    cands = basis[basis.projection_class == "unexplained"].copy()
    inv = inv.set_index("code")
    rows = []
    pme_group = {"RES": "residential", "COM": "commercial", "IND": "industrial", "CON": "others"}
    for _, r in cands.iterrows():
        code = r["code"]
        pairs = BEN_MAP.get(code) or []
        v24 = None
        if pairs:
            v24 = sum(float(b[(b.edition == "BEN 2024") & (b.year == 2024) & (b.row == a) & (b.column == c)].kbep.iloc[0]) for a, c in pairs) * PJ_PER_KBEP
        method, v35, v50, sids = "", "", "", ""
        if code.endswith("ELE") and code[2:5] in pme_group and v24:
            rate = PME_ELEC_RATE[pme_group[code[2:5]]] / 100
            late = BCE_GDP_GROWTH[2030] / 100
            v35 = v24 * (1 + rate) ** 8 * (1 + late) ** 3
            v50 = v24 * (1 + rate) ** 8 * (1 + late) ** 18
            method = (f"2024 balance value ({v24:.3f} PJ) grown at the PME 2023-2032 mean growth of {pme_group[code[2:5]]} "
                      f"electricity consumption ({100 * rate:.2f} percent a year) to 2032, then at the central bank's 2030 GDP growth "
                      "(2.2 percent a year).")
            sids = f"{S_BEN24}; {S_PME}; {S_BCE_IPM}"
        elif code == "E5EXPFOI":
            method = ("2024 balance value (37.44 PJ); after 2024 the central bank projects derivative exports of all products only "
                      "(Tabla 2, 14.3 to 12.4 Mbbl from 2025 to 2030), not fuel oil alone; no official fuel oil export path to 2050.")
            sids = f"{S_BEN24}; {S_BCE_IPM}"
        elif pairs and v24 is not None and v24 > 0 and code[2:5] == "RES":
            v35 = v24 * INEC_POP[2035] / INEC_POP[2024]
            v50 = v24 * INEC_POP[2050] / INEC_POP[2024]
            method = (f"2024 balance value ({v24:.3f} PJ) held per person and grown with the INEC national population projection "
                      "(17.97 million in 2024, 19.52 in 2035, 21.14 in 2050), the driver PLANMICC names for residential use.")
            sids = f"{S_BEN24}; {S_INEC}; {S_PLANMICC}"
        elif pairs and v24 is not None and v24 > 0:
            f = gdp_factor()
            v35 = v24 * f[2035]
            v50 = v24 * f[2050]
            method = (f"2024 balance value ({v24:.3f} PJ) grown one for one with the central bank's real GDP growth "
                      "(3.7, 2.7, 2.5, 2.8, 2.3, 2.2 percent for 2025-2030) and 2.2 percent a year after 2030.")
            sids = f"{S_BEN24}; {S_BCE_IPM}"
        elif pairs and v24 is not None:
            method = "The 2024 balance value is zero; hold at zero."
            v35 = 0.0
            v50 = 0.0
            sids = S_BEN24
        else:
            method = "No official source holds this row; the balance has no such category."
        v23 = float(inv.loc[code, "2023"])
        if v24 is not None and v23 > 0 and abs(v24 / v23 - 1) > 0.5:
            method += (f" The 2024 balance value differs from the 2023 value ({v23:.3f} PJ) by {100 * (v24 / v23 - 1):+.0f} percent"
                       "; check the 2024 cell before using it as the base.")
        if code == "E5RESFIR":
            method += " Firewood use per person has fallen in the balance since 2014; holding it per person is an upper path."
        rows.append({
            "code": code, "name": r["name"],
            "kt_co2e_2050_model": r["kt_co2e_2050"], "pj_2023": inv.loc[code, "2023"], "pj_2030": inv.loc[code, "2030"],
            "pj_2035": r["pj_2035"], "pj_2050": r["pj_2050"],
            "what_is_known": r["rule_or_what_is_known"],
            "official_method": method,
            "method_pj_2035": "" if v35 == "" else round(v35, 3), "method_pj_2050": "" if v50 == "" else round(v50, 3),
            "source_ids": sids,
        })
    df = pd.DataFrame(rows)
    df["kt_co2e_2050_model"] = pd.to_numeric(df["kt_co2e_2050_model"], errors="coerce").fillna(0.0)
    df = df.sort_values(["kt_co2e_2050_model", "pj_2050"], ascending=[False, False]).reset_index(drop=True)
    df.insert(0, "rank", range(1, len(df) + 1))
    return df


def main():
    inv = pd.read_csv(JOB / "demand_inventory.csv")
    hist = pd.read_csv(JOB / "history_check.csv", keep_default_na=False)
    for c in ("balance_pj", "model_pj", "diff_pj"):
        hist[c] = pd.to_numeric(hist[c], errors="coerce")
    b = ben()
    comp = compiled_demand()
    lead = lead_reproduction(comp)
    basis, rownum, exp = classify(inv, hist, lead, comp, b)
    basis.to_csv(JOB / "demand_basis.csv", index=False, lineterminator="\n")
    print("BCE crude exports row", rownum, {k: round(v, 3) for k, v in exp.items() if 2018 <= k <= 2025})
    print(basis.projection_class.value_counts().to_string())
    print(pd.crosstab(basis["mode"], basis.projection_class).to_string())
    losses().to_csv(JOB / "loss_basis.csv", index=False, lineterminator="\n")
    gdp().to_csv(JOB / "gdp_basis.csv", index=False, lineterminator="\n")
    hc = hydrocarbon_chain(b, comp)
    hc.to_csv(JOB / "hydrocarbon_chain.csv", index=False, lineterminator="\n")
    em = emissions_by_activity(inv)
    em.to_csv(JOB / "emissions_by_activity.csv", index=False, lineterminator="\n")
    cands = candidates(basis, inv, b)
    # loss steps without a source join the candidates at the end (no own emission factor)
    loss_rows = [
        {"rank": len(cands) + 1, "code": "ELE_DIST", "name": "Distribution losses",
         "kt_co2e_2050_model": 0.0, "pj_2023": "", "pj_2030": "", "pj_2035": "", "pj_2050": "",
         "what_is_known": "Input per output 1.1393 in every year (12.23 percent of input); ARCONEL gives 13.05 to 15.58 percent for 2021-2024; no published value equals 12.23.",
         "official_method": "ARCONEL 2024 value 15.58 percent for 2024 (ratio 1.1846), then the PME 2023-2032 targets falling to 9.00 percent in 2032 (ratio 1.0989), held after 2032.",
         "method_pj_2035": "ratio 1.0989", "method_pj_2050": "ratio 1.0989", "source_ids": f"{S_ARCONEL}; {S_PME}"},
        {"rank": len(cands) + 2, "code": "ELE_TRANS", "name": "Transmission losses",
         "kt_co2e_2050_model": 0.0, "pj_2023": "", "pj_2030": "", "pj_2035": "", "pj_2050": "",
         "what_is_known": "Input per output 1.0484 in 2021 (4.62 percent) and 1.0398 from 2022 (3.83 percent); ARCONEL gives 3.08 to 3.58 percent for 2021-2024.",
         "official_method": "ARCONEL 2024 value 3.58 percent (ratio 1.0371), held after 2024 (no official transmission loss path).",
         "method_pj_2035": "ratio 1.0371", "method_pj_2050": "ratio 1.0371", "source_ids": S_ARCONEL},
    ]
    cands = pd.concat([cands, pd.DataFrame(loss_rows)], ignore_index=True)
    cands.to_csv(JOB / "recalculation_candidates.csv", index=False, lineterminator="\n")
    print("candidates:", len(cands))
    print(cands[["rank", "code", "kt_co2e_2050_model", "pj_2050", "method_pj_2050"]].head(15).to_string())
    print(em.to_string())


if __name__ == "__main__":
    main()
