"""Steps 2 to 6 of the Guatemala demand trace: history check, projection basis, grid losses,
GDP basis and recalculation candidates. Reads the step 1 inventory (work/), the balance values
transcribed from the national energy balance (work/balance_values.csv), the compiled BAU tables
of the model and the solved BAU fuel use in results/paper_indicators.csv. Writes the job tables.
No model file is written.
"""
import json
import sys
from pathlib import Path

import pandas as pd

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
WORK = JOB / "work"
MODEL = ROOT / "areas" / "Guatemala" / "GUA_ENERGY"
B1 = MODEL / "B1_Output_Params" / "BAU"
DL = JOB / "downloads"

# MEM conversion table (INFORME_BALANCE_ENERGETICO 2010, PDF p.8): 1 MWh of electricity = 0.6196 BEP.
BEP_PER_MWH = 0.6196
PJ_PER_KBEP_MEM = 1000.0 / BEP_PER_MWH * 3.6 / 1e6  # 1 kBEP = 1000 BEP; 1 MWh = 3.6 GJ
CHECK_YEARS = [2018, 2021, 2023]
PENDING_YEARS = [2019, 2020, 2022]


def write(df, name):
    df.to_csv(JOB / name, index=False, lineterminator="\n")


def pct(a, b):
    return None if b in (0, None) else (a / b - 1) * 100


# Model row -> list of (activity, column) cells of the balance that it represents.
MAP = {
    "E5COMGSL": [("Comercio y Servicios", "GAS")], "E5COMLPG": [("Comercio y Servicios", "GLP")],
    "E5COMELE": [("Comercio y Servicios", "ELEC")], "E5COMKER": [("Comercio y Servicios", "KER")],
    "E5COMFIR": [("Comercio y Servicios", "LENA")], "E5COMBIM": [],
    "E5INDDSL": [("Industria", "DOIL")], "E5INDGSL": [("Industria", "GAS")],
    "E5INDLPG": [("Industria", "GLP")], "E5INDELE": [("Industria", "ELEC")], "E5INDHYD": [],
    "E5INDCOK": [("Industria", "COQE")], "E5INDCEMCOK": [], "E5INDCEMELE": [],
    "E5INDKER": [("Industria", "KER")], "E5INDBIM": [("Industria", "BCAN")], "E5INDBGS": [("Industria", "BIOGAS")],
    "E5INDFOI": [("Industria", "FOIL")], "E5RESLPG": [("Residencial", "GLP")],
    "E5RESELE": [("Residencial", "ELEC")], "E5RESKER": [("Residencial", "KER")],
    "E5RESFIR": [("Residencial", "LENA")], "E5RESBIM": [],
    "E5EXPLPG": [("Exportacion", "GLP")], "E5EXPELE": [("Exportacion", "ELEC")], "E5EXPCRU": [("Exportacion", "PETR")],
}
MAP_NOTE = {
    "E5COMBIM": "no biomass column for commerce in the balance (bagasse goes only to power plants and self-producers); zero",
    "E5INDHYD": "no hydrogen in the balance; zero",
    "E5INDCEMCOK": "the balance does not separate cement; its petcoke sits in Industria COQE, which E5INDCOK alone equals (sum checked)",
    "E5INDCEMELE": "the balance does not separate cement; its electricity sits in Industria ELEC, which E5INDELE alone equals (sum checked)",
    "E5RESBIM": "no bagasse for households in the balance (bagasse goes only to power plants and self-producers); zero",
}

# Projection class, rule and sources per row (step 3). Rates are the model's own; sources by id.
BASIS = {
    "E5COMGSL": ("unexplained", "", "",
                 "grows 6.88 percent every year from 2024; equals the row's own 2022 to 2023 growth (6.89 percent), held 27 years; the 2022 value is not yet checked (balance 2022 pending); no plan gives a gasoline projection"),
    "E5COMLPG": ("unexplained", "", "",
                 "grows 6.88 percent every year from 2024, the rate of the gasoline rows; its own 2022 to 2023 growth was 3.66 percent; no plan gives an LPG projection"),
    "E5COMELE": ("unexplained", "", "PEG2024;PEG2022",
                 "grows 4.58 percent every year from 2024; the expansion plans give national electricity energy growth of 3.02 percent (medium case, PEG 2024-2054) and 2.85 percent (medium case, PEG 2022-2052), not by sector"),
    "E5COMKER": ("method recoverable", "zero from 2021, as in the balance of 2021, 2023 and 2024, held at the last observed value (zero)", "BE2021;BE2023;BE2024", ""),
    "E5COMFIR": ("unexplained", "", "BE2021;BE2023;BE2024",
                 "grows 3.34 percent every year from 2024; the balance itself grows commercial and household firewood about 3.01 percent a year (2021 to 2024), not 3.34"),
    "E5COMBIM": ("method recoverable", "flat at zero (mode Flat); no such use in the balance", "BE2018;BE2021;BE2023", ""),
    "E5INDDSL": ("unexplained", "", "", "grows 3.96 percent every year from 2024; no plan gives an industrial diesel projection"),
    "E5INDGSL": ("unexplained", "", "",
                 "grows 6.88 percent every year from 2024; equals the row's own 2022 to 2023 growth (6.88 percent), held 27 years; the 2022 value is not yet checked (balance 2022 pending)"),
    "E5INDLPG": ("unexplained", "", "", "grows 6.88 percent every year from 2024, the rate of the gasoline rows; its own 2022 to 2023 growth was 3.65 percent"),
    "E5INDELE": ("unexplained", "", "PEG2024;PEG2022",
                 "grows 3.91 percent every year from 2024; national electricity growth in the plans is 3.02 percent (PEG 2024-2054 medium) and 2.85 percent (PEG 2022-2052 medium)"),
    "E5INDHYD": ("method recoverable", "flat at zero (mode Flat); no hydrogen use in the balance", "BE2023", ""),
    "E5INDCOK": ("unexplained", "", "PEG2022",
                 "grows 7.50 percent every year from 2024 (28.34 PJ in 2024, 62.81 in 2035, 185.86 in 2050); 7.5 percent equals Banguat's preliminary real GDP growth of 2021 quoted in PEG 2022-2052 (p.41), a post-pandemic rebound year, but no document gives it as a petcoke projection; the 2024 balance (31.63 PJ at the model's conversion) is 11.6 percent above the model's 2024 value"),
    "E5INDCEMCOK": ("method recoverable", "zero in every year: cement petcoke is held in E5INDCOK, which equals the balance Industria COQE", "BE2018;BE2021;BE2023", ""),
    "E5INDCEMELE": ("method recoverable", "zero in every year: cement electricity is held in E5INDELE, which equals the balance Industria ELEC", "BE2018;BE2021;BE2023", ""),
    "E5INDKER": ("method recoverable", "zero from 2021, as in the balance of 2021, 2023 and 2024, held at the last observed value (zero)", "BE2021;BE2023;BE2024", ""),
    "E5INDBIM": ("method recoverable", "flat at zero (mode Flat); the balance shows no bagasse final use in industry", "BE2018;BE2021;BE2023", ""),
    "E5INDBGS": ("method recoverable", "flat at zero (mode Flat); the balance shows no biogas final use in industry", "BE2018;BE2021;BE2023", ""),
    "E5INDFOI": ("unexplained", "", "", "grows 0.98 percent every year from 2024; no plan gives an industrial fuel oil projection; the 2024 balance (7.64 PJ at the model's conversion) is 12 percent below the model's 2024 value"),
    "E5RESLPG": ("unexplained", "", "", "grows 6.88 percent every year from 2024, the rate of the gasoline rows (21.66 PJ in 2024, 45.02 in 2035, 122.16 in 2050); its own 2022 to 2023 growth was 3.65 percent"),
    "E5RESELE": ("unexplained", "", "PEG2024;PEG2022",
                 "grows 2.91 percent every year from 2024; close to, but not equal to, the 2.85 percent medium case of PEG 2022-2052, which is national, not residential; the 2024 balance (17.67 PJ at the model's conversion) is 4.7 percent above the model's 2024 value"),
    "E5RESKER": ("method recoverable", "zero from 2021, as in the balance of 2021, 2023 and 2024, held at the last observed value (zero)", "BE2021;BE2023;BE2024", ""),
    "E5RESFIR": ("unexplained", "", "BE2021;BE2023;BE2024",
                 "grows 3.34 percent every year from 2024; the balance itself grows household firewood about 3.01 percent a year (2021 to 2024)"),
    "E5RESBIM": ("method recoverable", "flat at zero (mode Flat); no such use in the balance", "BE2018;BE2021;BE2023", ""),
    "E5EXPLPG": ("unexplained", "", "BE2023;BE2024",
                 "held at the 2022 value (5.867 PJ) from 2022; the balance gives 876.79 kBEP in 2023 and 1,354.50 kBEP in 2024, so the held value is not observed"),
    "E5EXPELE": ("unexplained", "", "BE2018;BE2021;BE2023;BE2024",
                 "zero in every year; the balance shows electricity exports every year (1,549.24 kBEP in 2018, 635.94 in 2024); the model has an import technology but no export"),
    "E5EXPCRU": ("unexplained", "", "BE2023;BE2024",
                 "zero from 2023; the balance shows crude exports of 556.92 kBEP in 2023 and 1,119.66 kBEP in 2024"),
    "E6BRT": ("method recoverable", "flat at zero (mode Flat); no rail or bus rapid transit electricity use in the balance transport column", "BE2018", ""),
    "E6AERO": ("method recoverable", "flat at zero (mode Flat); no cable car electricity use in the balance transport column", "BE2018", ""),
    "E6TRNOMOT": ("method recoverable", "flat at zero (mode Flat); a placeholder for avoided motorised travel, zero by definition", "", ""),
}
TRANSPORT_NOTE = ("2018 value is the workbook's fleet times occupancy times annual distance of its share rows (reproduced exactly); "
                  "every later year, 2019 to 2024 included, is GDP coupled: previous year times (1 + elasticity times GDP growth) with GDP growth "
                  "3.2 percent for 2019 to 2023 and 3.8 percent from 2024 (A-Xtra_Projections.xlsx); fleet counts, occupancy, distances and "
                  "elasticities carry no source; 3.8 percent equals the high GDP case of PEGT 2020-2034 (p.28); 3.2 percent appears in no plan "
                  "and Banguat's observed growth 2019 to 2023 averages 3.54 percent with -1.79 in 2020 and 8.04 in 2021")
for c in ["E6TDPASPRI", "E6TDPASPUB"]:
    BASIS[c] = ("unexplained", "", "PEGT2020;BANGUAT", TRANSPORT_NOTE + "; passenger elasticity 2.4 in 2019 and 2025, 1.7 in 2020 to 2024, falling to 0.43 in 2050")
for c in ["E6TDFREHEA", "E6TDFRELIG"]:
    BASIS[c] = ("unexplained", "", "PEGT2020;BANGUAT", TRANSPORT_NOTE + "; freight elasticity 1.6 in 2019 to 2024, 1.8 in 2025, 0.6 in 2030, 0.12 in 2050 (linear between)")
for c in ["Techs_Auto", "Techs_Motos", "Techs_Buses_Pri", "Techs_Buses_Micro"]:
    BASIS[c] = ("unexplained", "", "",
                "2018 share equals the workbook's fleet times occupancy times distance of the mode over the private passenger total; shares move each year to 2024 and are held after; fleet counts (vehicle registry) not yet sourced, occupancy and distance carry no source")
for c, why in [("Techs_Buses_Pub", "the only mode of public passenger demand"), ("Techs_He_Freight", "the only mode of heavy freight"),
               ("Techs_Li_Freight", "the only mode of light freight")]:
    BASIS[c] = ("method recoverable", f"flat at 1 (mode Flat): {why}, so its share is 1 by definition", "", "")
for c in ["Techs_Telef", "Techs_Trains", "Techs_Trains_Freight"]:
    BASIS[c] = ("method recoverable", "flat at zero (mode Flat): the balance shows no electricity in transport in 2018, so no aerial tramway or rail service", "BE2018", "")


def main():
    inv = pd.read_csv(WORK / "inventory_demand.csv")
    bal = pd.read_csv(WORK / "balance_values.csv")
    ind = pd.read_csv(ROOT / "results" / "paper_indicators.csv")
    ind = ind[(ind.model == "GUA_ENERGY") & (ind.scenario == "BAU") & (ind.case.isna())]
    ffu = ind[ind.indicator.str.startswith("final_fuel_use:")].copy()
    ffu["fuel"] = ffu.indicator.str.split(":").str[1]
    ffu = ffu.pivot_table(index="year", columns="fuel", values="value", aggfunc="first").fillna(0.0)
    em_total = ind[ind.indicator == "energy_emissions_total"].set_index("year")["value"]

    def b(year, act, col):
        r = bal[(bal.year == year) & (bal.activity == act) & (bal.column == col)]
        return None if r.empty else float(r.value_kbep.iloc[0])

    # Model's implied conversion: compiled value / balance kBEP, over every non-zero mapped cell of the checked years.
    ratios = []
    for code, cells in MAP.items():
        row = inv[inv.code == code].iloc[0]
        for y in CHECK_YEARS:
            if len(cells) == 1:
                v = b(y, *cells[0])
                if v and v > 1 and row[f"v{y}"] > 0:
                    ratios.append(row[f"v{y}"] / v)
    model_factor = sorted(ratios)[len(ratios) // 2]  # median: export cells that differ do not move it

    # Emission factors kt per PJ (model, CO2e_sources, 2024) per input fuel, from the inventory.
    ef = {r.input_fuel: r.emission_factor_kt_per_pj for r in inv.itertuples() if isinstance(r.input_fuel, str)}
    efs = {"E1DSL": 74.2992, "E1GSL": 69.5572, "E1LPG": 63.1572, "E1COK": 97.7572, "E1FO1": 77.6572, "E1KER": 72.1572}
    ear = pd.read_csv(B1 / "EmissionActivityRatio.csv")
    ear = ear[(ear.EMISSION == "CO2e_sources") & (ear.YEAR == 2024)].set_index("TECHNOLOGY")["Value"] * 1000
    efs = {"E1DSL": ear["DIST_DSL"], "E1GSL": ear["DIST_GSL"], "E1LPG": ear["DIST_LPG"], "E1COK": ear["DIST_COK"],
           "E1FO1": ear["DIST_FOI"], "E1KER": ear["DIST_KER"]}
    # Model grid factor: BAU energy emissions not explained by fuel delivered to final users and exports, per PJ of E3ELE.
    grid = {}
    for y in ffu.index:
        nonpower = sum(ffu.loc[y, f] * efs[f] for f in efs if f in ffu.columns)
        grid[y] = (em_total.loc[y] - nonpower) / ffu.loc[y, "E3ELE"]

    # Step 2 and 3: demand basis
    out = []
    hist_rows = []
    for r in inv.itertuples():
        code = r.code
        cls, rule, src_proj, note = BASIS[code]
        cells = MAP.get(code)
        hist_src = sorted({f"BE{y}" for y in CHECK_YEARS}) if cells is not None else []
        result = ""
        diffs = []
        if r.kind == "Share":
            result = "not applicable (share of a transport demand; the balance has no transport activity in passenger or tonne km)"
            hist_src = []
        elif code.startswith("E6"):
            if code in ("E6BRT", "E6AERO", "E6TRNOMOT"):
                result = "match (zero; the balance transport column shows no electricity in 2018 and 2021, 1.99 kBEP in 2023)"
                hist_src = ["BE2018", "BE2021", "BE2023"]
            else:
                result = "no match (group check of the four road transport rows, history_check.csv): solved BAU transport gasoline is 9.6 to 12.3 percent above and transport diesel 40.1 to 46.9 percent below the balance transport column in 2018, 2021 and 2023 (at MEM's conversion); the row itself has no observed year"
                hist_src = ["BE2018", "BE2021", "BE2023"]
        else:
            for y in CHECK_YEARS:
                model_v = getattr(r, f"v{y}")
                if cells:
                    kb = sum(b(y, a, c) or 0.0 for a, c in cells)
                else:
                    kb = 0.0
                pj_mem = kb * PJ_PER_KBEP_MEM
                pj_mf = kb * model_factor
                d = model_v - pj_mem
                within = abs(d) <= max(0.02 * abs(pj_mem), 0.05)
                within_mf = abs(model_v - pj_mf) <= max(0.02 * abs(pj_mf), 0.05)
                hist_rows.append({"code": code, "year": y, "balance_cells": "; ".join(f"{a} x {c}" for a, c in cells) if cells else "none (zero)",
                                  "balance_kbep": kb, "balance_pj_mem_factor": round(pj_mem, 4), "model_pj": model_v,
                                  "difference_pj": round(d, 4), "difference_pct": None if pj_mem == 0 else round(d / pj_mem * 100, 2),
                                  "match_mem_factor": within, "balance_pj_model_factor": round(pj_mf, 4), "match_model_factor": within_mf,
                                  "source_id": f"BE{y}"})
                diffs.append((y, within, within_mf, d, pj_mem, model_v))
            if all(w for _, w, _, _, _, _ in diffs):
                result = "match in every checked year (2018, 2021, 2023)"
            elif all(wm for _, _, wm, _, _, _ in diffs):
                pcts = sorted({round(d / p * 100, 1) for _, _, _, d, p, _ in diffs if p})
                result = ("no match: model above the balance by " + " / ".join(f"{x:+.1f}" for x in pcts) +
                          " percent in 2018, 2021 and 2023; equal to the balance in kBEP converted at the model's 6.1178 GJ per BEP instead of MEM's 5.810 GJ per BEP")
            else:
                bad = [f"{y}: model {mv:.3f} PJ, balance {p:.3f} PJ" for y, w, wm, d, p, mv in diffs if not wm]
                result = "no match: " + "; ".join(bad) + " (balance at MEM's conversion); other checked years differ only by the conversion"
            if code in MAP_NOTE:
                result += "; " + MAP_NOTE[code]
        out.append({
            "model": "GUA_ENERGY", "code": code, "kind": r.kind, "name": r.name, "unit": r.unit, "mode": r.mode,
            "last_observed_year": "none (GDP coupled from 2018)" if str(r.mode).startswith("GDP") else (
                "2023" if r.kind == "Demand" else "2018"),
            "constant_rate_from_2024_pct": None if pd.isna(r.constant_rate_after) else round(r.constant_rate_after * 100, 3),
            "avg_rate_2023_2035_pct": None, "avg_rate_2023_2050_pct": None,
            "history_years_pending": "2019; 2020; 2022" if r.kind == "Demand" and not code.startswith("E6") else "",
            "history_check": result, "history_source_ids": ";".join(hist_src),
            "projection_class": cls, "rule_or_method": rule, "projection_source_ids": src_proj,
            "value_2024": r.v2024, "value_2035": r.v2035, "value_2050": r.v2050,
            "fuel_pj_2024": r.fuel_pj_2024, "fuel_pj_2035": r.fuel_pj_2035, "fuel_pj_2050": r.fuel_pj_2050,
            "kt_co2e_2024": r.kt_2024, "kt_co2e_2035": r.kt_2035, "kt_co2e_2050": r.kt_2050,
            "note": note,
        })
    basis = pd.DataFrame(out)
    # average rates from the last observed year 2023 (demand rows) or 2018 (GDP coupled)
    for i, r in basis.iterrows():
        iv = inv[inv.code == r.code].iloc[0]
        lo = 2018 if str(r["mode"]).startswith("GDP") else 2023
        a = iv[f"v{lo}"]
        if r.kind == "Demand" and a and a > 0:
            basis.at[i, "avg_rate_2023_2035_pct"] = round(((iv.v2035 / a) ** (1 / (2035 - lo)) - 1) * 100, 3)
            basis.at[i, "avg_rate_2023_2050_pct"] = round(((iv.v2050 / a) ** (1 / (2050 - lo)) - 1) * 100, 3)
    basis = basis.rename(columns={"avg_rate_2023_2035_pct": "avg_rate_last_observed_to_2035_pct",
                                  "avg_rate_2023_2050_pct": "avg_rate_last_observed_to_2050_pct"})
    # electricity rows: emissions at the model's own BAU grid factor (power plant emissions per PJ of final electricity)
    for i, r in basis.iterrows():
        if r.code in ("E5COMELE", "E5INDELE", "E5RESELE"):
            for y in (2024, 2035, 2050):
                basis.at[i, f"fuel_pj_{y}"] = r[f"value_{y}"]
                basis.at[i, f"kt_co2e_{y}"] = r[f"value_{y}"] * grid[y]
            basis.at[i, "note"] = (r.note + "; " if r.note else "") + "emissions at the model's own BAU grid factor (power plant emissions per PJ of final electricity: %.1f kt per PJ in 2024, %.1f in 2035, %.1f in 2050)" % (grid[2024], grid[2035], grid[2050])
        if r.code == "E5EXPLPG":
            basis.at[i, "note"] = r.note + "; the model counts emissions on exported LPG (its supply passes the LPG distribution step, which carries the combustion factor)"
    # transport rows: the solved BAU transport fuel use and emissions are reported as a group on the first row
    tr = {}
    for y in (2018, 2021, 2023, 2024, 2035, 2050):
        rows = inv.set_index("code")
        gsl = ffu.loc[y, "E1GSL"] - rows.loc["E5INDGSL", f"v{y}"] - rows.loc["E5COMGSL", f"v{y}"]
        dsl = ffu.loc[y, "E1DSL"] - rows.loc["E5INDDSL", f"v{y}"]
        lpg = ffu.loc[y, "E1LPG"] - sum(rows.loc[c, f"v{y}"] for c in ["E5RESLPG", "E5INDLPG", "E5COMLPG", "E5EXPLPG"])
        tr[y] = {"gsl": gsl, "dsl": dsl, "lpg": lpg, "kt": gsl * efs["E1GSL"] + dsl * efs["E1DSL"] + lpg * efs["E1LPG"]}
    for i, r in basis.iterrows():
        if r.code == "E6TDPASPRI":
            for y in (2024, 2035, 2050):
                basis.at[i, f"fuel_pj_{y}"] = tr[y]["gsl"] + tr[y]["dsl"] + tr[y]["lpg"]
                basis.at[i, f"kt_co2e_{y}"] = tr[y]["kt"]
            basis.at[i, "note"] = r.note + "; fuel and emission columns of this row hold the solved BAU fossil fuel use and emissions of all road transport (the four GDP coupled rows together)"
    for i, r in basis.iterrows():
        iv = inv[inv.code == r.code].iloc[0]
        if r["mode"] == "Flat" and r.kind == "Share":
            for y in (2024, 2035, 2050):
                basis.at[i, f"value_{y}"] = iv.v2018
        if r.code.startswith("E6") and r.code != "E6TDPASPRI" or r.kind == "Share":
            for y in (2024, 2035, 2050):
                basis.at[i, f"fuel_pj_{y}"] = None
                basis.at[i, f"kt_co2e_{y}"] = None
    write(basis, "demand_basis.csv")

    # Transport group history check
    for y in CHECK_YEARS:
        for fuel, col, key in [("gasoline", "GAS", "gsl"), ("diesel", "DOIL", "dsl"), ("LPG", "GLP", "lpg")]:
            kb = b(y, "Transporte", col)
            pj = kb * PJ_PER_KBEP_MEM
            hist_rows.append({"code": "transport (E6TDPASPRI, E6TDPASPUB, E6TDFREHEA, E6TDFRELIG)", "year": y,
                              "balance_cells": f"Transporte x {col}", "balance_kbep": kb, "balance_pj_mem_factor": round(pj, 4),
                              "model_pj": round(tr[y][key], 4), "difference_pj": round(tr[y][key] - pj, 4),
                              "difference_pct": round((tr[y][key] / pj - 1) * 100, 2) if pj else None,
                              "match_mem_factor": abs(tr[y][key] - pj) <= max(0.02 * pj, 0.05),
                              "balance_pj_model_factor": round(kb * model_factor, 4),
                              "match_model_factor": abs(tr[y][key] - kb * model_factor) <= max(0.02 * kb * model_factor, 0.05),
                              "source_id": f"BE{y}"})
        kb = b(y, "Transporte", "KER")
        hist_rows.append({"code": "aviation kerosene (no model row)", "year": y, "balance_cells": "Transporte x KER",
                          "balance_kbep": kb, "balance_pj_mem_factor": round(kb * PJ_PER_KBEP_MEM, 4), "model_pj": 0.0,
                          "difference_pj": round(-kb * PJ_PER_KBEP_MEM, 4), "difference_pct": -100.0, "match_mem_factor": False,
                          "balance_pj_model_factor": round(kb * model_factor, 4), "match_model_factor": False, "source_id": f"BE{y}"})
    # 2024 projection check (first projected year against the 2024 balance)
    for code, cells in MAP.items():
        if not cells:
            continue
        iv = inv[inv.code == code].iloc[0]
        kb = sum(b(2024, a, c) or 0.0 for a, c in cells)
        pj = kb * PJ_PER_KBEP_MEM
        hist_rows.append({"code": code, "year": 2024, "balance_cells": "; ".join(f"{a} x {c}" for a, c in cells) + " (projected year)",
                          "balance_kbep": kb, "balance_pj_mem_factor": round(pj, 4), "model_pj": iv.v2024,
                          "difference_pj": round(iv.v2024 - pj, 4), "difference_pct": None if pj == 0 else round((iv.v2024 / pj - 1) * 100, 2),
                          "match_mem_factor": abs(iv.v2024 - pj) <= max(0.02 * pj, 0.05),
                          "balance_pj_model_factor": round(kb * model_factor, 4),
                          "match_model_factor": abs(iv.v2024 - kb * model_factor) <= max(0.02 * kb * model_factor, 0.05), "source_id": "BE2024"})
    hist = pd.DataFrame(hist_rows)
    write(hist, "history_check.csv")

    # Step 4: losses
    loss = pd.read_csv(WORK / "inventory_losses.csv")
    tr_ratio = loss[loss.TECHNOLOGY == "ELE_TRANS"].set_index("YEAR")["Value"]
    di_ratio = loss[loss.TECHNOLOGY == "ELE_DIST"].set_index("YEAR")["Value"]
    amm = {2018: (396.93, 2.97, "AMM2018", "PDF p.2"), 2019: (415.89, 3.11, "AMM2019", "PDF p.2"), 2020: (377.47, 3.09, "AMM2020", "PDF p.2"),
           2021: (434.37, 3.30, "AMM2021", "PDF p.2"), 2022: (477.6, 3.5, "AMM2022", "PDF p.6"), 2023: (467.2, 3.3, "AMM2023", "PDF p.6"),
           2024: (457.6, 3.1, "AMM2024", "PDF p.6"), 2025: (458.08, 2.91, "AMM2025", "PDF p.6")}
    lrows = []
    for y in range(2018, 2051):
        r_t, r_d = float(tr_ratio.loc[y]), float(di_ratio.loc[y])
        row = {"year": y, "model_ele_trans_ratio": r_t, "model_trans_loss_pct_of_input": round((1 - 1 / r_t) * 100, 3),
               "model_ele_dist_ratio": r_d, "model_dist_loss_pct_of_input": round((1 - 1 / r_d) * 100, 3)}
        if y in amm:
            g, p, s, pg = amm[y]
            row.update({"published_transmission_loss_gwh": g, "published_transmission_loss_pct_of_production": p,
                        "transmission_difference_pct_points": round(row["model_trans_loss_pct_of_input"] - p, 3),
                        "transmission_source_id": s, "transmission_page": pg})
        if y in CHECK_YEARS + [2024]:
            lossk = b(y, "Perdidas", "ELEC")
            final = sum(b(y, a, "ELEC") or 0 for a in ["Residencial", "Industria", "Comercio y Servicios", "Transporte"])
            gwh_loss = lossk / BEP_PER_MWH
            tot_pct = lossk / (lossk + final) * 100
            dist_gwh = gwh_loss - amm[y][0]
            final_gwh = final / BEP_PER_MWH
            dist_pct = dist_gwh / (final_gwh + dist_gwh) * 100
            row.update({"balance_total_loss_kbep": lossk, "balance_total_loss_gwh_mem_factor": round(gwh_loss, 1),
                        "balance_total_loss_pct_of_final_plus_loss": round(tot_pct, 2),
                        "implied_distribution_loss_gwh": round(dist_gwh, 1),
                        "implied_distribution_loss_pct_of_distribution_input": round(dist_pct, 2),
                        "distribution_difference_pct_points": round(row["model_dist_loss_pct_of_input"] - dist_pct, 2),
                        "distribution_source_ids": f"BE{y};{amm[y][2]}"})
        row["held_after_last_observed_has_source"] = "" if y <= 2024 else (
            "ELE_TRANS: no (held at 1.033 to 2033 and 1.0314 from 2034; AMM 2025 gives 2.91 percent); ELE_DIST: no (1.0 in every year)")
        lrows.append(row)
    lossdf = pd.DataFrame(lrows)
    write(lossdf, "loss_basis.csv")

    # Step 3 GDP basis
    gref = pd.read_csv(WORK / "inventory_gdp_ref.csv")
    drv = pd.read_csv(WORK / "inventory_projection_drivers.csv")
    drv["e_Freight"] = drv["e_Freight"].interpolate(method="linear", limit_direction="forward")
    bg = pd.read_excel(DL / "banguat_1.1_PIB_Tasa_de_Variacion_AR2013.xlsx", header=None)
    bgr, bgv = {}, {}
    for _, x in bg.iterrows():
        yr = str(x[1]).split(" ")[0]
        if yr.isdigit() and not pd.isna(x[3]) and "py" not in str(x[1]):
            bgr[int(yr)] = float(x[3])
            bgv[int(yr)] = float(x[2])
    # constant 2015 US dollars from national tables only: Banguat 2015 GDP in dollars (population times GDP per capita in dollars, cuadro 5)
    # carried by Banguat real GDP volume (cuadro 1.1)
    pc = pd.read_excel(DL / "banguat_5_PIB_per_capita.xlsx", header=None)
    usd2015 = None
    for _, x in pc.iterrows():
        if str(x[1]).strip() == "2015":
            usd2015 = float(x[2]) * float(x[5]) / 1000.0
    nat = {y: usd2015 * v / bgv[2015] for y, v in bgv.items()}
    grows = []
    for _, g in gref.iterrows():
        y = int(g.Year)
        d = drv[drv.Year == y]
        row = {"year": y, "gdp_ref_value": g.GDP, "gdp_ref_growth_pct": round(g.GDP_growth_computed, 3) if not pd.isna(g.GDP_growth_computed) else None,
               "gdp_ref_growth_column": g.GDP_Growth, "banguat_gdp_const2015_musd": round(nat[y], 1) if y in nat else None,
               "gdp_ref_vs_banguat_pct": round((g.GDP / nat[y] - 1) * 100, 3) if y in nat else None,
               "banguat_real_growth_pct": round(bgr[y], 3) if y in bgr else None,
               "transport_driver_gdp_growth_pct": float(d.Variation_GDP.iloc[0]) if len(d) else None,
               "transport_driver_e_passenger": round(float(d.e_Passenger.iloc[0]), 4) if len(d) else None,
               "transport_driver_e_freight": round(float(d.e_Freight.iloc[0]), 4) if len(d) else None,
               "gdp_ref_e_passenger": g.e_Passenger, "gdp_ref_e_freight": g.e_Freight,
               "gdp_ref_i_nt_elec": g.i_NT_elec, "gdp_ref_i_nt_fossil": g.i_NT_fossil}
        grows.append(row)
    gdp = pd.DataFrame(grows)
    write(gdp, "gdp_basis_years.csv")

    # Candidates (step 6)
    def fut(base, rate, y0, y):
        return base * (1 + rate) ** (y - y0)

    cand = []
    bsel = basis.set_index("code")
    def add(code, current, known, method, v35, v50, kt50, src):
        cand.append({"candidate": code, "kt_co2e_2050_model_factor": round(kt50, 1) if kt50 is not None else None,
                     "current_path": current, "what_is_known": known, "proposed_method": method,
                     "proposed_2035": v35, "proposed_2050": v50, "method_source_ids": src})
    G = 0.038  # model's own GDP growth from 2024 (PEGT 2020-2034 high case)
    for code in ["E5INDCOK", "E5RESLPG", "E5INDLPG", "E5INDDSL", "E5INDFOI", "E5INDGSL", "E5COMLPG", "E5COMGSL"]:
        r = bsel.loc[code]
        cells = MAP[code]
        base = sum(b(2024, a, c) or 0 for a, c in cells) * PJ_PER_KBEP_MEM
        v35, v50 = fut(base, G, 2024, 2035), fut(base, G, 2024, 2050)
        add(code, f"{r.value_2024:.2f} PJ (2024), {r.value_2035:.2f} (2035), {r.value_2050:.2f} (2050); constant {r.constant_rate_from_2024_pct:.2f} percent a year",
            r.note, "2024 balance value at MEM's conversion, grown with the model's own GDP path (3.8 percent a year, the high case of PEGT 2020-2034) at an elasticity of 1; no official projection of this fuel exists, so the elasticity is the hub's choice",
            f"{v35:.2f} PJ", f"{v50:.2f} PJ", r.kt_co2e_2050, f"BE2024;BE2010;PEGT2020")
    pegm = 0.0302
    for code in ["E5INDELE", "E5COMELE", "E5RESELE"]:
        r = bsel.loc[code]
        base = b(2024, *MAP[code][0]) * PJ_PER_KBEP_MEM
        v35, v50 = fut(base, pegm, 2024, 2035), fut(base, pegm, 2024, 2050)
        add(code, f"{r.value_2024:.2f} PJ (2024), {r.value_2035:.2f} (2035), {r.value_2050:.2f} (2050); constant {r.constant_rate_from_2024_pct:.2f} percent a year",
            r.note, "2024 balance value at MEM's conversion, grown at the national electricity energy growth of the medium case of PEG 2024-2054 (3.02 percent a year), the same rate for each sector",
            f"{v35:.2f} PJ", f"{v50:.2f} PJ", r.kt_co2e_2050, "BE2024;BE2010;PEG2024")
    # transport group
    r = bsel.loc["E6TDPASPRI"]
    add("E6TDPASPRI, E6TDPASPUB, E6TDFREHEA, E6TDFRELIG and the four private passenger share rows",
        "passenger private 85.38 Gpkm (2018), 120.97 (2024), 327.07 (2050); freight heavy 17.36 Gtkm (2018), 40.72 (2050); solved road fuel %.1f PJ in 2024, %.1f in 2050" % (r.fuel_pj_2024, r.fuel_pj_2050),
        "base year built from fleet, occupancy and distance without sources; GDP coupled from 2018 with an unobserved 3.2 percent GDP growth to 2023 and unsourced elasticities; solved transport diesel is about half of the balance transport diesel in 2018, 2021 and 2023",
        "set the base so that solved transport gasoline and diesel equal the balance transport column (2018 to 2024, at MEM's conversion); grow 2019 to 2024 with Banguat's observed GDP and from 2025 with the model's 3.8 percent; elasticities need a source or a hub decision",
        "not computed (needs a model run)", "not computed (needs a model run)", r.kt_co2e_2050, "BE2018;BE2021;BE2023;BE2024;BANGUAT;PEGT2020")
    for code in ["E5RESFIR", "E5COMFIR"]:
        r = bsel.loc[code]
        base = b(2024, *MAP[code][0]) * PJ_PER_KBEP_MEM
        g = (b(2024, *MAP[code][0]) / b(2021, *MAP[code][0])) ** (1 / 3) - 1
        add(code, f"{r.value_2024:.2f} PJ (2024), {r.value_2035:.2f} (2035), {r.value_2050:.2f} (2050); constant 3.34 percent a year",
            r.note + "; no CO2e factor on firewood in the model, so it does not rank by emissions",
            f"2024 balance value at MEM's conversion, grown at the balance's own firewood growth 2021 to 2024 ({g*100:.2f} percent a year)",
            f"{fut(base, g, 2024, 2035):.2f} PJ", f"{fut(base, g, 2024, 2050):.2f} PJ", 0.0, "BE2021;BE2024;BE2010")
    r = bsel.loc["E5EXPLPG"]
    base = b(2024, "Exportacion", "GLP") * PJ_PER_KBEP_MEM
    add("E5EXPLPG", "5.867 PJ held from 2022 to 2050", r.note,
        "observed exports from the balance to 2024 (at MEM's conversion), held at the 2024 value after; and no combustion factor on exported LPG",
        f"{base:.2f} PJ", f"{base:.2f} PJ", r.kt_co2e_2050, "BE2023;BE2024;BE2010")
    for code, col, act in [("E5EXPELE", "ELEC", "Exportacion"), ("E5EXPCRU", "PETR", "Exportacion")]:
        r = bsel.loc[code]
        base = b(2024, act, col) * PJ_PER_KBEP_MEM
        add(code, "zero" + (" from 2023" if code == "E5EXPCRU" else " in every year"), r.note,
            "observed exports from the balance to 2024 (at MEM's conversion), held at the 2024 value after (no official export projection)",
            f"{base:.2f} PJ", f"{base:.2f} PJ", 0.0, "BE2018;BE2021;BE2023;BE2024;BE2010")
    # loss step
    dist = lossdf[lossdf.year.isin(CHECK_YEARS + [2024])]["implied_distribution_loss_pct_of_distribution_input"].mean() / 100
    ratio = 1 / (1 - dist)
    el50 = sum(bsel.loc[c, "value_2050"] for c in ["E5RESELE", "E5INDELE", "E5COMELE"])
    el35 = sum(bsel.loc[c, "value_2035"] for c in ["E5RESELE", "E5INDELE", "E5COMELE"])
    add("ELE_DIST (distribution loss)", "ratio 1.0 in every year (no distribution loss)",
        "the balance books total electricity losses of 12.2 to 12.5 percent of final use plus losses (2018 to 2024); AMM books transmission losses of 2.9 to 3.5 percent of production, which ELE_TRANS follows; the remainder is distribution loss of about %.1f percent of the energy entering distribution" % (dist * 100),
        "ELE_DIST input ratio = 1 / (1 - d) with d the average distribution loss of 2018, 2021, 2023 and 2024 from the balance less AMM transmission losses (ratio %.4f), held after 2024" % ratio,
        f"ratio {ratio:.4f}; extra generation {el35*(ratio-1):.2f} PJ", f"ratio {ratio:.4f}; extra generation {el50*(ratio-1):.2f} PJ",
        el50 * (ratio - 1) * grid[2050], "BE2018;BE2021;BE2023;BE2024;AMM2018;AMM2021;AMM2023;AMM2024;BE2010")
    add("ELE_TRANS after 2024", "1.033 to 2033, 1.0314 from 2034",
        "matches AMM transmission losses within 0.4 points in 2018 to 2024; AMM 2025 gives 2.91 percent; no document gives a future loss path",
        "hold the last observed AMM share (2.91 percent in 2025, ratio 1.0300) after 2025", "ratio 1.0300", "ratio 1.0300", 0.0, "AMM2025")
    cdf = pd.DataFrame(cand).sort_values("kt_co2e_2050_model_factor", ascending=False, na_position="last")
    cdf.insert(0, "rank", range(1, len(cdf) + 1))
    write(cdf, "recalculation_candidates.csv")

    # Summary print
    print("model implied PJ per kBEP:", round(model_factor, 7), "MEM:", round(PJ_PER_KBEP_MEM, 7), "ratio", round(model_factor / PJ_PER_KBEP_MEM, 4))
    print(basis.projection_class.value_counts().to_string())
    print(pd.crosstab(basis["mode"].str.replace(r" joint with .*", "", regex=True), basis.projection_class).to_string())
    print("grid factor kt/PJ:", {y: round(grid[y], 1) for y in (2018, 2024, 2035, 2050)})
    print("transport:", {y: {k: round(v, 2) for k, v in tr[y].items()} for y in tr})
    print("dist loss avg", round(dist * 100, 2))
    print(cdf[["rank", "candidate", "kt_co2e_2050_model_factor", "proposed_2035", "proposed_2050"]].to_string())


if __name__ == "__main__":
    sys.exit(main())
