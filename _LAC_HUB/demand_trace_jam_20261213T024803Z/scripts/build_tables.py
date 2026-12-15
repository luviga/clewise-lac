"""Build demand_basis.csv (step 1 inventory, step 2 history check, step 3 class) for JAM_ENERGY and JAM_TRANSPORT.

Inputs: compiled B1 BAU SpecifiedAnnualDemand (the inventory value), the A-O_Demand.xlsx rows (name, unit, mode),
the parsed MSETT balances (work/balance_<year>.csv, every value checked on the page image), JPS Table 8 sales
(transcribed below from the Energy Statistics 2025 edition, page 15), the model's own emission factors
(EmissionActivityRatio of the DIST_<fuel> technologies, Mt CO2e per PJ) and, for the transport activity rows, the
transport model's BAU fuel use by vehicle group (JAM_TRANSPORT/UseByTechnologyEnergySamples.csv).
"""
import csv
from pathlib import Path
import numpy as np
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
JAM = ROOT / "areas" / "Jamaica"
WORK = JOB / "work"
BAL_PJ = 0.006  # PJ per kBOE: the balance's own factor (0.6 kBOE per GWh, electricity rows vs JPS Table 8)
TOL_REL, TOL_ABS = 0.02, 0.05
BAL_SRC = {2020: "JAM-NEB2020", 2021: "JAM-NEB2021", 2022: "JAM-NEB2022", 2023: "JAM-NEB2023", 2024: "JAM-NEB2024"}
# JPS Rate 10 (residential) sales, MWh, Energy Statistics 2025 Table 8 p.15
JPS_R10 = {2021: 1123328, 2022: 1080875, 2023: 1147708, 2024: 1171284}

SECT = {"RES": ["3.3"], "COM": ["3.4"], "CON": ["3.5"], "INDCEM": ["3.2.1"], "INDBAX": ["3.2.2"], "INDSUM": ["3.2.3"],
        "INDOTM": ["3.2.4"], "TMA": ["3.1.2"], "TAE": ["3.1.3"], "TRO": ["3.1.1"], "EXP": ["1.3"]}
SECT_NAME = {"RES": "3.3 Residential", "COM": "3.4 Commercial", "CON": "3.5 Other", "INDCEM": "3.2.1 Cement Production",
             "INDBAX": "3.2.2 Bauxite/Alumina Processing", "INDSUM": "3.2.3 Sugar Manufacturing",
             "INDOTM": "3.2.4 Other Manufacturing", "TMA": "3.1.2 Shipping (local)", "TAE": "3.1.3 Aviation (local)",
             "TRO": "3.1.1 Road & Rail", "EXP": "1.3 Re-exports and bunkering"}
FUELCOL = {"DSL": ["Diesel Oil"], "GSL": ["Gasoline"], "LPG": ["LPG"], "ELE": ["Electricity"], "FIR": ["Firewood"],
           "CHA": ["Charcoal"], "NGS": ["Natural Gas"], "KER": ["Jet Kerosene"], "JET": ["Jet Kerosene"],
           "FOI": ["Fuel Oil"], "COA": ["Coal"], "BIM": ["Bagasse"], "COK": ["Petcoke"], "OPE": ["Other Non-Energy"],
           "BGS": ["Biogas"], "PV": ["Solar"], "HYD": []}
EFTECH = {"DSL": "DIST_DSL", "GSL": "DIST_GSL", "LPG": "DIST_LPG", "NGS": "DIST_NGS", "KER": "DIST_KER",
          "JET": "DIST_JET", "FOI": "DIST_FOI", "COA": "DIST_COA", "COK": "DIST_COK", "FIR": "DIST_FIR",
          "CHA": "DIST_CHA", "BIM": "DIST_BIM", "BGS": "DIST_BGS"}


def split(code):
    s = code[2:]
    sec = next((k for k in sorted(SECT, key=len, reverse=True) if s.startswith(k)), None)
    return sec, (s[len(sec):] if sec else None)


bal = pd.concat([pd.read_csv(WORK / ("balance_%d.csv" % y)) for y in range(2020, 2025)])
bal["code"] = bal["row_label"].str.extract(r"^(\d\.\d(?:\.\d)?)")[0]


def bal_kboe(sec, fuel, y):
    cols = list(FUELCOL.get(fuel, []))
    if sec == "INDCEM" and fuel == "COA":
        cols = ["Coal", "Petcoke"]  # cement coal row holds coal and petcoke (2023 balance splits them)
    if not cols:
        return 0.0
    b = bal[(bal.year == y) & (bal.code.isin(SECT[sec])) & (bal.column.isin(cols))]["value"]
    return abs(float(b.sum())) if len(b) else 0.0


def ok(m, o):
    return abs(m - o) <= max(TOL_REL * abs(o), TOL_ABS)


ear = pd.read_csv(JAM / "JAM_ENERGY/B1_Output_Params/BAU/EmissionActivityRatio.csv")
EF = {f: float(ear[(ear.TECHNOLOGY == t) & (ear.YEAR == 2024)]["Value"].iloc[0]) for f, t in EFTECH.items()}


def rates(series, last):
    """Yearly growth of projection years, constancy, average rates from last observed year to 2035 and 2050."""
    s = series
    yrs = [y for y in s.index if y > last and y <= 2050]
    g = [100 * (s[y] / s[y - 1] - 1) for y in yrs if s[y - 1] != 0]
    if not g:
        return "", "", "", ""
    const = "yes" if max(g) - min(g) < 0.005 else "no"
    txt = "%.2f first projection year, %.2f to %.2f" % (g[0], min(g), max(g))
    a35 = 100 * ((s[2035] / s[last]) ** (1 / (2035 - last)) - 1) if s[last] > 0 else float("nan")
    a50 = 100 * ((s[2050] / s[last]) ** (1 / (2050 - last)) - 1) if s[last] > 0 else float("nan")
    return txt, const, "" if np.isnan(a35) else round(a35, 3), "" if np.isnan(a50) else round(a50, 3)


rows = []
# ---------------------------------------------------------------- JAM_ENERGY
wb = pd.read_excel(JAM / "JAM_ENERGY/A1_Outputs/A-O_Demand.xlsx", sheet_name="Demand_Projection")
comp = pd.read_csv(JAM / "JAM_ENERGY/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv").pivot_table(
    index="FUEL", columns="YEAR", values="Value")
TRO_FROM_TRANSPORT = {"E5TRODSL", "E5TROGSL", "E5TROFOI", "E5TROELE"}
SECTOR_INDEX_NOTE = {
    "COM": "commercial fuel rows share one path: 0.14 to 0.25 percent a year, linear between 2023, 2030, 2035, 2040, 2045, 2050",
    "RES": "residential fuel rows share one path: 0.70 percent a year to 2030 falling to 0.09 by 2046-2050, linear between knot years",
    "ELE": "E5RESELE and E5COMELE share one path: about 0.73 to 0.82 percent a year, linear between knot years",
    "INDBAX": "bauxite rows share one path: 2.2 to 2.6 percent a year, linear between knot years",
    "INDSUM": "sugar rows share one path: 1.8 to 2.3 percent a year, linear between knot years 2025, 2030, ..., 2050",
    "INDOTM": "other manufacturing rows share one path: 1.6 to 2.0 percent a year, linear between knot years",
    "INDCEM": "cement rows share one path: 0.04 to 0.16 percent a year",
    "CON": "construction rows share one path: 2.0 to 2.6 percent a year, linear between knot years",
    "TMA": "shipping and aviation rows share one path: 1.8 to 2.3 percent a year, the same yearly rates as the transport activity demands of JAM_TRANSPORT",
    "TAE": "shipping and aviation rows share one path: 1.8 to 2.3 percent a year, the same yearly rates as the transport activity demands of JAM_TRANSPORT",
}
for _, r in wb.iterrows():
    code, name, mode, unit = r["Fuel/Tech"], r["Name"], r["Projection.Mode"], r["Target.Unit"]
    s = comp.loc[code]
    sec, fuel = split(code)
    allzero = (s == 0).all()
    note = []
    hist, hsrc = "", ""
    last = 2023
    if code in TRO_FROM_TRANSPORT or mode == "Flat" or code in ("E5HOU", "E5INDCEMCEM_PROD") or code.startswith("E5IPPU"):
        last = 2021
    if code in ("E5EXPFOI", "E5EXPJET"):
        last = 2023
    # ---- history
    years = [y for y in range(2021, last + 1)]
    ymatch = {}
    if sec and fuel in FUELCOL and not code.startswith("E5IPPU"):
        res, bad, srcs = [], [], set()
        for y in years:
            kb = bal_kboe(sec, fuel, y)
            off = kb * BAL_PJ
            m = float(s[y])
            srcs.add(BAL_SRC[y])
            alt = ""
            good = ok(m, off)
            if code == "E5RESELE" and y in JPS_R10:
                jps = JPS_R10[y] * 3.6e-6
                srcs.add("JAM-ES2025")
                if not good and ok(m, jps):
                    good, alt = True, " (matches JPS Rate 10 sales %d MWh = %.4f PJ)" % (JPS_R10[y], jps)
                elif good:
                    alt = " (JPS Rate 10 sales %.4f PJ)" % jps
            res.append(good)
            ymatch[y] = good
            if not good:
                d = m - off
                bad.append("%d model %.4f vs balance %.1f kBOE = %.4f PJ (%+.4f PJ%s)" % (
                    y, m, kb, off, d, ", %+.1f percent" % (100 * d / off) if off else ""))
            elif alt:
                note.append("%d%s" % (y, alt))
        cell = "%s, %s" % (SECT_NAME[sec], "/".join(FUELCOL.get(fuel, []) or ["none"]))
        if sec == "INDCEM" and fuel == "COA":
            cell = "3.2.1 Cement Production, Coal + Petcoke"
        if all(res):
            hist = "match all %d years %d-%d (%s)" % (len(years), years[0], years[-1], cell)
        else:
            hist = "no match in %d of %d years (%s): %s" % (len(bad), len(years), cell, "; ".join(bad))
        hsrc = ";".join(sorted(srcs))
    else:
        hist = "no balance row (unit %s); not checked against an official source" % unit
    # ---- class and rule
    cls, rule, psrc = "unexplained", "", ""
    hist_ok = hist.startswith("match")
    if code in TRO_FROM_TRANSPORT:
        rule = ("copied from the JAM_TRANSPORT BAU results (fuel use of the road vehicle technologies, "
                "SpecifiedAnnualDemandTransport.csv written by extract_samples_enegy_model.py)")
        note.append("follows the transport activity demands, whose GDP column and elasticities are not sourced (see gdp_basis.csv); "
                    "2022 and 2023 are model values grown with the transport GDP column, not observed")
    elif allzero and hist_ok:
        cls, rule, psrc = "method recoverable", "zero in every year; the balance shows no use in %s" % ("2021" if last == 2021 else "2021-2023"), hsrc
    elif allzero:
        rule = "zero in every year"
        note.append("the balance shows use that the model does not hold")
    elif mode == "Flat":
        cls = "method recoverable" if hist_ok else "unexplained"
        rule = "Flat: held at the 2021 value"
        psrc = hsrc if hist_ok else ""
    elif code == "E5EXPFOI":
        cls, psrc = "method recoverable", hsrc
        rule = "each year from 2024 is the mean of the three years before it (2024 = mean of the 2021-2023 balance values), converging to 16.85 PJ"
    elif code == "E5EXPJET":
        cls, psrc = "method recoverable", hsrc
        rule = "held from 2024 at 7.6579 PJ, the mean of the 2021-2023 balance values"
    elif (s.loc[2023:2050] == s[2023]).all() and ymatch.get(2023):
        cls, psrc = "method recoverable", BAL_SRC[2023]
        rule = "held at the 2023 balance value" + (" (zero)" if s[2023] == 0 else "")
    else:
        key = "ELE" if code in ("E5RESELE", "E5COMELE") else sec
        rule = SECTOR_INDEX_NOTE.get(key, "")
        if code == "E5HOU":
            rule = "grows 0.36 percent a year to 2025, 0.22 to 2030, 0.07 to 2035, then falls 0.08, 0.22 and 0.35 percent a year to 2050"
            note.append("unit millions of houses; 1.77 million in 2021; the path is close to, not equal to, the population path of the 2018 Integrated Resource Plan (0.19 percent a year 2025-2030, 0.08 2030-2035)")
        elif code == "E5INDCEMCEM_PROD":
            rule = "grows with the cement path: 0.16 percent a year to 2025, then 0.04 to 0.14"
        elif code == "E5IPPUR32":
            rule = "falls 1.7 to 1.0 percent a year"
        elif code in ("E5IPPULIME", "E5IPPULUBRI"):
            rule = "constant in every year"
        elif code in ("E5INDBAXELE", "E5INDCEMELE", "E5INDOTMELE", "E5INDSUMELE", "E5CONELE"):
            note.append("industry electricity rows do not follow the balance in any year (model PJ per balance kBOE 0.002 to 0.004)")
        if code == "E5INDSUMELE":
            rule = "1.4568 in 2021 then zero from 2022"
    # ---- values and sizing
    v = {y: float(s[y]) for y in (2024, 2035, 2050)}
    if unit == "PJ":
        fpj = v
        if fuel in EF:
            kt = {y: v[y] * EF[fuel] * 1000 for y in v}
        else:
            kt = {y: 0.0 for y in v}
        if sec == "EXP":
            kt = {y: 0.0 for y in v}
            note.append("exports take refinery and import fuel before the distribution step that carries the emission factor, so the model counts no emissions; at the %s factor they would be %.1f kt in 2050" % (fuel, v[2050] * EF.get(fuel, 0) * 1000))
        if fuel in ("ELE", "HYD", "PV"):
            note.append("no emissions at the demand; electricity emissions sit at the power plants") if fuel == "ELE" and v[2050] else None
    elif unit == "MtCO2e":
        fpj = {y: "" for y in v}
        kt = {y: v[y] * 1000 for y in v}
    else:
        fpj = {y: "" for y in v}
        kt = {y: "" for y in v}
    rtxt, const, a35, a50 = rates(s, last)
    rows.append(dict(model="JAM_ENERGY", code=code, name=name, unit=unit, mode=mode, last_observed_year=last,
                     implied_rate_pct=rtxt, constant_rate=const, avg_rate_to_2035_pct=a35, avg_rate_to_2050_pct=a50,
                     history_check=hist, history_source_ids=hsrc, projection_class=cls, rule_or_method=rule,
                     projection_source_ids=psrc, value_2024=round(v[2024], 4), value_2035=round(v[2035], 4),
                     value_2050=round(v[2050], 4),
                     fuel_pj_2024=fpj[2024] if fpj[2024] == "" else round(fpj[2024], 4),
                     fuel_pj_2035=fpj[2035] if fpj[2035] == "" else round(fpj[2035], 4),
                     fuel_pj_2050=fpj[2050] if fpj[2050] == "" else round(fpj[2050], 4),
                     kt_co2e_2024=kt[2024] if kt[2024] == "" else round(kt[2024], 2),
                     kt_co2e_2035=kt[2035] if kt[2035] == "" else round(kt[2035], 2),
                     kt_co2e_2050=kt[2050] if kt[2050] == "" else round(kt[2050], 2),
                     note="; ".join(n for n in note if n)))

# ---------------------------------------------------------------- JAM_TRANSPORT
wbt = pd.read_excel(JAM / "JAM_TRANSPORT/A1_Outputs/A-O_Demand.xlsx", sheet_name="Demand_Projection")
compt = pd.read_csv(JAM / "JAM_TRANSPORT/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv").pivot_table(
    index="FUEL", columns="YEAR", values="Value")
use = pd.read_csv(JAM / "JAM_TRANSPORT/UseByTechnologyEnergySamples.csv").set_index("Year")
use.columns = [int(c) for c in use.columns]
GROUP = {"E6TDPASPRI": "PRI", "E6TDPASPUB": "PUB", "E6TDFREHEA": "HEA", "E6TDFRELIG": "LIG"}
road = {y: {"GSL": bal_kboe("TRO", "GSL", y) * BAL_PJ, "DSL": bal_kboe("TRO", "DSL", y) * BAL_PJ} for y in (2021, 2022, 2023)}
mod_road = {y: {"GSL": float(comp.loc["E5TROGSL", y]), "DSL": float(comp.loc["E5TRODSL", y])} for y in (2021, 2022, 2023)}
road_txt = "; ".join("%d gasoline %.2f vs %.2f PJ (%+.1f percent), diesel %.2f vs %.2f PJ (%+.1f percent)" % (
    y, mod_road[y]["GSL"], road[y]["GSL"], 100 * (mod_road[y]["GSL"] / road[y]["GSL"] - 1),
    mod_road[y]["DSL"], road[y]["DSL"], 100 * (mod_road[y]["DSL"] / road[y]["DSL"] - 1)) for y in (2021, 2022, 2023))
for _, r in wbt.iterrows():
    code, name, mode, unit = r["Fuel/Tech"], r["Name"], r["Projection.Mode"], r["Target.Unit"]
    note, fpj, kt = [], {2024: "", 2035: "", 2050: ""}, {2024: "", 2035: "", 2050: ""}
    if code in compt.index:
        s = compt.loc[code]
        v = {y: round(float(s[y]), 4) for y in (2024, 2035, 2050)}
        rtxt, const, a35, a50 = rates(s, 2021)
    else:
        s, v = None, {2024: "", 2035: "", 2050: ""}
        rtxt = const = a35 = a50 = ""
    if code.startswith("E5OTH"):
        hist = "zero; the balance has no other transport use outside road, shipping and aviation"
        cls, rule, psrc, hsrc = "method recoverable", "zero in every year", "JAM-NEB2021", "JAM-NEB2021"
        fpj = {y: 0.0 for y in fpj}
        kt = {y: 0.0 for y in kt}
    elif "GDP" in str(mode):
        hsrc = "JAM-NEB2021;JAM-NEB2022;JAM-NEB2023"
        hist = ("no balance row in Gpkm or Gtkm; road fuel of the transport model (as copied to JAM_ENERGY) against the balance road row: " + road_txt) \
            if code in GROUP else "no balance row; placeholder base value 1.0 (no unit basis)"
        cls, psrc = "unexplained", ""
        rule = ("2021 base grown every year, 2021 included, by elasticity x Variation_GDP of A2_Extra_Inputs/A-Xtra_Projections.xlsx; "
                "the yearly products give a path linear between 2025, 2030, ..., 2050")
        note.append("compiled 2021 (%.4f) is the workbook 2021 value (%.4f) times 1.0819: the A2 compiler applies the 2021 growth step to the base year" % (
            float(s[2021]), float(r[2021])))
        note.append("Variation_GDP 2022-2024 (8.19, 4.67, 1.92) equal the official fiscal-year growth of FY2021/22 to FY2023/24 (8.2, 4.7, 1.9); 2021 repeats 8.19 where FY2020/21 was -11.1; 2025 1.94 against -0.5 actual for FY2024/25; 2026-2050 (2.35, 2.11, 1.90, 2.61, 2.31) and the elasticities (1.0 to 2025, then 0.76 to 1.14) have no source")
        if code in GROUP:
            g = GROUP[code]
            for y in (2024, 2035, 2050):
                tot, e = 0.0, 0.0
                for idx in use.index:
                    if idx.startswith("BAU-") and idx.endswith("_" + g):
                        fuel = idx.split("-")[1][2:5]
                        val = float(use.loc[idx, y])
                        tot += val
                        e += val * EF.get(fuel, 0.0) * 1000
                fpj[y], kt[y] = round(tot, 4), round(e, 2)
            note.append("fuel and kt from the transport model's BAU fuel use of this vehicle group (UseByTechnologyEnergySamples.csv) at the energy model's fuel factors")
        else:
            note.append("no vehicle technology of this row is passed to JAM_ENERGY; maritime and aviation fuel sits in the JAM_ENERGY rows E5TMA* and E5TAEJET")
    elif code == "E6TRNOMOT":
        hist, hsrc = "zero by definition in BAU (no non-motorised reduction)", ""
        cls, rule, psrc = "method recoverable", "Flat: held at 0", ""
    else:  # share rows
        hist, hsrc = "share of the activity demand above it; no official fleet split opened", ""
        cls, rule, psrc = "unexplained", "Flat: held at the 2021 share", ""
        note.append("share %.4f in 2021; no unit basis or source recorded" % float(r[2021]))
    rows.append(dict(model="JAM_TRANSPORT", code=code, name=name, unit=unit, mode=mode, last_observed_year=2021,
                     implied_rate_pct=rtxt, constant_rate=const, avg_rate_to_2035_pct=a35, avg_rate_to_2050_pct=a50,
                     history_check=hist, history_source_ids=hsrc, projection_class=cls, rule_or_method=rule,
                     projection_source_ids=psrc, value_2024=v[2024], value_2035=v[2035], value_2050=v[2050],
                     fuel_pj_2024=fpj[2024], fuel_pj_2035=fpj[2035], fuel_pj_2050=fpj[2050],
                     kt_co2e_2024=kt[2024], kt_co2e_2035=kt[2035], kt_co2e_2050=kt[2050], note="; ".join(note)))

out = pd.DataFrame(rows)
out.to_csv(JOB / "demand_basis.csv", index=False, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
print(out.groupby(["model", "projection_class"]).size())
print(out.groupby(["model", "mode"]).size())
print("history mismatches:", (out.history_check.str.startswith("no match")).sum())
