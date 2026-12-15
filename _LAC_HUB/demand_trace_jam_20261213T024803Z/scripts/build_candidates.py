"""Build recalculation_candidates.csv, sources.csv and manual_downloads.csv.

Candidates: every unexplained row of demand_basis.csv plus the distribution loss step, ranked by 2050 emissions at
the model's factor. Proposed values use official sources only:
- base: the 2023 balance value at the balance's own factor (0.006 PJ per kBOE);
- growth (elasticity 1): fiscal-year real GDP growth of the Fiscal Policy Papers for 2024-2030 (FY2023/24 1.9,
  FY2024/25 -0.5, FY2025/26 -4.5, FY2026/27 -0.5, FY2027/28 3.3, FY2028/29 2.6, FY2029/30 1.0), then 2.7 percent a
  year, the 2030-2035 GDP assumption of the 2018 Integrated Resource Plan (reference case), held to 2050;
- residential fuel rows: population path of the 2018 Integrated Resource Plan (2,845,000 in 2025, 2,872,000 in
  2030, 2,883,000 in 2035), held after 2035;
- residential and commercial electricity: customer-class forecasts of the 2018 Integrated Resource Plan (Figure 31,
  most likely case) to 2035, the 2023-2035 rate held after.
"""
import csv
from pathlib import Path
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
WORK = JOB / "work"
BAL_PJ = 0.006
d = pd.read_csv(JOB / "demand_basis.csv")
bal = pd.read_csv(WORK / "balance_2023.csv")
bal["code"] = bal["row_label"].str.extract(r"^(\d\.\d(?:\.\d)?)")[0]
comp = pd.read_csv(ROOT / "areas/Jamaica/JAM_ENERGY/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv").pivot_table(index="FUEL", columns="YEAR", values="Value")
compt = pd.read_csv(ROOT / "areas/Jamaica/JAM_TRANSPORT/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv").pivot_table(index="FUEL", columns="YEAR", values="Value")

G = {2024: 1.9, 2025: -0.5, 2026: -4.5, 2027: -0.5, 2028: 3.3, 2029: 2.6, 2030: 1.0}
idx = {2023: 1.0}
for y in range(2024, 2051):
    idx[y] = idx[y - 1] * (1 + G.get(y, 2.7) / 100)
POP = {2023: 2845000 - 2 * (2845000 - 2806000) / 5, 2035: 2883000}
pop35 = POP[2035] / POP[2023]
IRP_RES = (1820 / 1340)  # residential GWh 2035 / 2023, IRP 2018 Figure 31
IRP_COM = ((678 + 1513) / (627 + 1420))  # small + large commercial and industrial

SECT = {"RES": "3.3", "COM": "3.4", "CON": "3.5", "INDCEM": "3.2.1", "INDBAX": "3.2.2", "INDSUM": "3.2.3",
        "INDOTM": "3.2.4", "TMA": "3.1.2", "TAE": "3.1.3", "TRO": "3.1.1"}
COL = {"DSL": ["Diesel Oil"], "GSL": ["Gasoline"], "LPG": ["LPG"], "ELE": ["Electricity"], "NGS": ["Natural Gas"],
       "KER": ["Jet Kerosene"], "JET": ["Jet Kerosene"], "FOI": ["Fuel Oil"], "COA": ["Coal", "Petcoke"], "BIM": ["Bagasse"],
       "FIR": ["Firewood"], "CHA": ["Charcoal"]}


def b23(code):
    s = code[2:]
    sec = next((k for k in sorted(SECT, key=len, reverse=True) if s.startswith(k)), None)
    f = s[len(sec):] if sec else None
    if not sec or f not in COL:
        return None, sec, f
    v = bal[(bal.code == SECT[sec]) & (bal.column.isin(COL[f]))]["value"]
    return abs(float(v.sum())) * BAL_PJ, sec, f


def path(v, which):
    if which == "pop":
        return v * pop35, v * pop35
    if which == "res_ele":
        r = IRP_RES ** (1 / 12)
        return v * IRP_RES, v * IRP_RES * r ** 15
    if which == "com_ele":
        r = IRP_COM ** (1 / 12)
        return v * IRP_COM, v * IRP_COM * r ** 15
    return v * idx[2035], v * idx[2050]


rows = []
road23 = {"GSL": (4469.0 * BAL_PJ, float(comp.loc["E5TROGSL", 2023])), "DSL": (2536.4 * BAL_PJ, float(comp.loc["E5TRODSL", 2023]))}
scale = {"E6TDPASPRI": road23["GSL"][0] / road23["GSL"][1], "E6TDFREHEA": road23["DSL"][0] / road23["DSL"][1]}
comb = (road23["GSL"][0] + road23["DSL"][0]) / (road23["GSL"][1] + road23["DSL"][1])
scale["E6TDPASPUB"] = scale["E6TDFRELIG"] = comb
for _, r in d[d.projection_class == "unexplained"].iterrows():
    code = r.code
    s = comp.loc[code] if code in comp.index else (compt.loc[code] if code in compt.index else None)
    cur = ""
    if s is not None:
        cur = "2024 %.4f, 2030 %.4f, 2035 %.4f, 2050 %.4f (%s)" % (s[2024], s[2030], s[2035], s[2050], r.unit)
    method, p35, p50, src = "", "", "", ""
    base, sec, f = b23(code) if r.model == "JAM_ENERGY" else (None, None, None)
    if code in scale:
        k = scale[code]
        p35, p50 = s[2023] * k * idx[2035], s[2023] * k * idx[2050]
        method = ("scale the activity so that road fuel equals the 2023 balance (factor %.3f for this row), then grow with the official real GDP growth "
                  "(fiscal years to 2029/30, then 2.7 percent) at elasticity 1; replace the 2021 growth step on the base year" % k)
        src = "JAM-NEB2023;JAM-FPP2025;JAM-FPP2026;JAM-IRP2018"
    elif code in ("E5TROGSL", "E5TRODSL", "E5TROFOI"):
        p35, p50 = path(base, "gdp")
        method = "start from the 2023 balance road value (%.3f PJ) and grow with the official real GDP growth at elasticity 1 (follows from the transport rows once they are recalculated)" % base
        src = "JAM-NEB2023;JAM-FPP2025;JAM-FPP2026;JAM-IRP2018"
    elif code == "E5RESELE":
        p35, p50 = path(base, "res_ele")
        method = "2023 balance value grown with the residential class forecast of the 2018 Integrated Resource Plan (1,340 GWh in 2023 to 1,820 in 2035, 2.58 percent a year), that rate held to 2050"
        src = "JAM-NEB2023;JAM-IRP2018"
    elif code == "E5COMELE":
        p35, p50 = path(base, "com_ele")
        method = "2023 balance value grown with the small and large commercial and industrial forecast of the 2018 Integrated Resource Plan (2,047 GWh in 2023 to 2,191 in 2035, 0.57 percent a year), that rate held to 2050"
        src = "JAM-NEB2023;JAM-IRP2018"
    elif base is not None and sec == "RES":
        p35, p50 = path(base, "pop")
        method = "2023 balance value grown with the population path of the 2018 Integrated Resource Plan (0.63 percent in total from 2023 to 2035), held after 2035"
        src = "JAM-NEB2023;JAM-IRP2018"
    elif base is not None:
        p35, p50 = path(base, "gdp")
        method = "2023 balance value at the balance's own factor, grown with the official real GDP growth at elasticity 1 (fiscal years to 2029/30, then 2.7 percent)"
        src = "JAM-NEB2023;JAM-FPP2025;JAM-FPP2026;JAM-IRP2018"
    elif code.startswith("Techs_"):
        method = "no official fleet split by vehicle type was opened; the motor vehicle register would support the shares"
    elif code in ("E6TDPASMAR", "E6TDFREMAM", "E6TDPASAVI"):
        method = "placeholder activity 1.0; no vehicle of this row reaches JAM_ENERGY, where shipping and aviation fuel sits in E5TMA* and E5TAEJET"
    elif code.startswith("E5IPPU"):
        method = "the national greenhouse gas inventory would hold lime, lubricant and HFC values; not opened"
    elif code == "E5HOU":
        method = "the census dwelling count and the population projection of the Planning Institute would support it; not opened"
    elif code == "E5INDCEMCEM_PROD":
        method = "cement production is printed in the Economic and Social Survey Jamaica; not opened"
    kt50 = r.kt_co2e_2050 if pd.notna(r.kt_co2e_2050) and r.kt_co2e_2050 != "" else 0.0
    kt35 = r.kt_co2e_2035 if pd.notna(r.kt_co2e_2035) and r.kt_co2e_2035 != "" else 0.0
    rows.append(dict(row_or_step=code, model=r.model, kt_co2e_2050_model_factor=round(float(kt50), 2),
                     kt_co2e_2035_model_factor=round(float(kt35), 2), current_path=cur,
                     what_is_known=(r.history_check if str(r.history_check).startswith("no match") else "") + ("; " if str(r.history_check).startswith("no match") and isinstance(r.note, str) and r.note else "") + (r.note if isinstance(r.note, str) else ""),
                     plain_method_from_official_sources=method,
                     proposed_2035="" if p35 == "" else round(p35, 4), proposed_2050="" if p50 == "" else round(p50, 4),
                     source_ids=src, note="proposed values in the row's own unit; E6 rows and E5TRO rows hold the same road fuel and emissions"
                     if code.startswith("E6TD") or code.startswith("E5TRO") else ""))
# loss step: sized as the extra generation in 2050 at the natural gas plant factor
ele50 = sum(float(comp.loc[f, 2050]) for f in comp.index if f.endswith("ELE"))
extra = ele50 * (1.3946 - 1.27)
rows.append(dict(row_or_step="ELE_DIST loss ratio 1.27", model="JAM_ENERGY", kt_co2e_2050_model_factor=round(extra * 132.52462, 2),
                 kt_co2e_2035_model_factor="", current_path="1.27 in every year 2021-2055 (21.26 percent of input lost); ELE_TRANS 1.0",
                 what_is_known="the operator's losses are 28.3 percent of net generation in 2021-2022 (ratio 1.39) and 26.8 in 2024 (1.37); the regulator's 2022 split is 7.77 technical and 20.59 non-technical",
                 plain_method_from_official_sources="set the combined ratio to net generation over sales of the JPS statistics for history (1.3946 in 2021, 1.3957 in 2022, 1.3862 in 2023, 1.3656 in 2024) and hold the 2024 value, or follow the regulator's loss targets once read",
                 proposed_2035=1.3656, proposed_2050=1.3656, source_ids="JAM-ES2025;JAM-OUR-2023",
                 note="kt sized as the extra 2050 generation (%.2f PJ of %.2f PJ electricity demand) at the natural gas plant factor 0.1325 Mt per PJ" % (extra, ele50)))
cand = pd.DataFrame(rows).sort_values("kt_co2e_2050_model_factor", ascending=False)
cand.insert(0, "rank", range(1, len(cand) + 1))
cand.to_csv(JOB / "recalculation_candidates.csv", index=False, lineterminator="\n")
print(cand[["rank", "row_or_step", "kt_co2e_2050_model_factor", "proposed_2035", "proposed_2050"]].head(20).to_string())
print("GDP index 2035 %.4f 2050 %.4f" % (idx[2035], idx[2050]))

# ------------------------------------------------------------------ sources
S = [
    ("JAM-NEB2020", "National Energy Balance 2020 (revised 2023)", "Ministry of Science, Energy and Technology, Energy Division", "national official", 2023,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/Energy-Balance-2020-Rev.-2023.pdf", "mset/Energy-Balance-2020-Rev.-2023.pdf", "single page matrix, kBOE: rows 2.5 T&D losses and Total Final Consumption"),
    ("JAM-NEB2021", "National Energy Balance - 2021", "Ministry of Science, Energy and Technology, Energy Division", "national official", 2022,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/Energy-Balance-2021-final-1.pdf", "mset/Energy-Balance-2021-final-1.pdf", "single page matrix, kBOE: rows 1.2, 1.3, 2.1-2.5, 3.1.1-3.5, Total Final Consumption"),
    ("JAM-NEB2022", "National Energy Balance 2022 (final, 27 December 2023)", "Ministry of Science, Energy and Technology, Energy Division", "national official", 2023,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/Energy-Balance-2022-Final-Dec-27-2023.pdf", "mset/Energy-Balance-2022-Final-Dec-27-2023.pdf", "single page matrix, kBOE: rows 1.2, 1.3, 2.1-2.5, 3.1.1-3.5, Total Final Consumption"),
    ("JAM-NEB2023", "National Energy Balance, Year 2023 (updated 19 September 2025)", "Ministry of Science, Energy, Telecommunications and Transport", "national official", 2025,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/MSETT-National-Energy-Balance-2023-Updated-Sept-19-2025_FINAL.pdf", "mset/MSETT-National-Energy-Balance-2023-Updated-Sept-19-2025_FINAL.pdf", "single page matrix, kBOE: rows 1.2, 1.3, 2.1-2.5, 3.1.1-3.5, Total Final Consumption"),
    ("JAM-NEB2024", "National Energy Balance 2024 (update)", "Ministry of Science, Energy, Telecommunications and Transport", "national official", 2025,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/MSETT-National-Energy-Balance-2024_Update.pdf", "mset/MSETT-National-Energy-Balance-2024_Update.pdf", "single page matrix, kBOE: rows 1.2, 1.3, 2.1-2.5, 3.1.1-3.5, Total Final Consumption"),
    ("JAM-ES2021", "Jamaica Energy Statistics 2021", "Ministry of Science, Energy and Technology, Energy Economics and Planning Unit", "national official", 2022,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/Jamaica-Energy-Statistics-2021.pdf", "mset/Jamaica-Energy-Statistics-2021.pdf", "p.15 Table 8 JPS Electricity Statistics 2017-2021: net generation, losses, sales by rate"),
    ("JAM-ES2025", "Jamaica Energy Statistics 2025", "Ministry of Energy, Transport and Telecommunications, Energy Economics and Planning Unit", "national official", 2026,
     "https://www.mset.gov.jm/wp-content/uploads/2021/07/JAMAICA-ENERGY-STATISTICS-2025.pdf", "mset/JAMAICA-ENERGY-STATISTICS-2025.pdf", "p.15 Table 8 JPS Electricity Statistics 2021-2025: net generation, losses, sales by rate (Rate 10 residential)"),
    ("JAM-FPP2023", "Fiscal Policy Paper FY2023/24", "Ministry of Finance and the Public Service", "national official", 2023,
     "https://www.mof.gov.jm/wp-content/uploads/Fiscal-Policy-Paper-FY2023-24.pdf", "gdp/Fiscal-Policy-Paper-FY2023-24.pdf", "PDF p.20 Table 2F Medium Term Macroeconomic Profile: real GDP growth FY2020/21 -11.1, FY2021/22 8.2"),
    ("JAM-FPP2024", "Fiscal Policy Paper 2024", "Ministry of Finance and the Public Service", "national official", 2024,
     "https://www.mof.gov.jm/wp-content/uploads/FPP-2024-Final.pdf", "gdp/FPP-2024-Final.pdf", "PDF p.23 Table 2G Medium Term Macroeconomic Profile: real GDP growth FY2022/23 4.7 (actual)"),
    ("JAM-FPP2025", "Fiscal Policy Paper 2025 (as presented)", "Ministry of Finance and the Public Service", "national official", 2025,
     "https://www.mof.gov.jm/wp-content/uploads/FPP-2025-As-Presented.pdf", "gdp/FPP-2025-As-Presented.pdf", "PDF p.21 Table 2G: real GDP growth FY2023/24 1.9 (actual), FY2024/25 -0.7 (estimate), FY2025/26 2.2; PDF p.5 Table 1A"),
    ("JAM-FPP2026", "Fiscal Policy Paper 2026 (as passed)", "Ministry of Finance and the Public Service", "national official", 2026,
     "https://www.mof.gov.jm/wp-content/uploads/FPP-2026-As-Passed.pdf", "gdp/FPP-2026-As-Passed.pdf", "PDF p.21 Table 2G: real GDP growth FY2024/25 -0.5 (actual), FY2025/26 -4.5 (estimate), FY2026/27 -0.5, FY2027/28 3.3, FY2028/29 2.6, FY2029/30 1.0"),
    ("JAM-IRP2018", "2018 Jamaica Integrated Resource Plan", "Ministry of Science, Energy and Technology", "national official", 2020,
     "https://www.mset.gov.jm/wp-content/uploads/2020/03/2018-Jamaica-Integrated-Resource-Feb-21-2020.pdf", "plans/JAM_IRP_2018_mset_Feb2020.pdf", "printed p.76 Figure 22 GDP growth (reference case 2.7 percent 2030-2035), p.77 Figure 24 population, p.84 Figure 31 electricity demand by customer class"),
    ("JAM-OUR-2023", "Jamaica Public Service Company Limited Annual Review 2023: Determination Notice (Document 2023/ELE/012/DET.001)", "Office of Utilities Regulation", "national official", 2023,
     "https://our.org.jm/wp-content/uploads/2023/08/JPS-2023-Annual-Tariff-Review-Determination-Notice.pdf", "our/JPS-2023-Annual-Tariff-Review-Determination-Notice.pdf", "printed p.117 section 8.7.4 (2022 losses 28.35 percent of net generation, technical 7.77, non-technical 20.59; 2021 28.29), p.118 section 8.7.7 (26.05 percent at the end of 2019)"),
    ("JAM-STATIN-A50", "Rate of growth of gross value added by industry at constant (2015) prices, 2016 - 2023 (annual GDP table 50)", "Statistical Institute of Jamaica", "national official", 2025,
     "https://statinja.gov.jm/NationalAccounting/Annual/NewAnnualGDP.aspx", "statin/t50_frame.html",
     "row Gross Domestic Product at constant prices: 2016 2.6, 2017 3.3, 2018 2.8, 2019 2.0, 2020 -10.9, 2021 6.1, 2022 7.6, 2023 2.8; checked against the levels of table 48 Main aggregates and per capita indicators"),
    ("JAM-STATIN-Q56", "Fiscal year value added by industry at constant (2015) prices (quarterly GDP table 56)", "Statistical Institute of Jamaica", "national official", 2026,
     "https://statinja.gov.jm/NationalAccounting/Quarterly/NewQuarterlyGDP.aspx", "statin/q56_frame.html",
     "row Total Value Added at Basic Prices, fiscal years 2020/21 to 2025/26 (column 2026 equals the sum of the quarters April 2025 to March 2026 in table 60)"),
    ("JAM-STATIN-Q4-2024", "News release: Fourth Quarter 2024 (October-December) Quarterly Gross Domestic Product, 31 March 2025", "Statistical Institute of Jamaica", "national official", 2025,
     "https://wups.statinja.gov.jm/WUP/20250331_GDPQ_0e40d8ed-be77-428e-9e1c-c35b5403ae93.pdf", "statin/20250331_GDPQ_0e40d8ed-be77-428e-9e1c-c35b5403ae93.pdf",
     "p.2: preliminary estimates for the calendar year 2024, total value added at constant prices fell by 0.7 percent"),
    ("JAM-STATIN-Q4-2025", "News release: Fourth Quarter (October-December) 2025 Quarterly Gross Domestic Product, 31 March 2026", "Statistical Institute of Jamaica", "national official", 2026,
     "https://wups.statinja.gov.jm/WUP/20260401_GDPA_f90ea660-e507-42de-bbbb-a12203b4fe18.pdf", "statin/20260401_GDPA_f90ea660-e507-42de-bbbb-a12203b4fe18.pdf",
     "p.2: preliminary estimates, total value added at constant prices increased by 0.1 percent for the calendar year 2025"),
]
with open(JOB / "sources.csv", "w", newline="\n", encoding="utf-8") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(["source_id", "title", "issuer", "national_or_international_official", "year", "url", "download_file", "pages_or_tables_used"])
    for s in S:
        wr.writerow(s)
M = [
    ("https://www.pioj.gov.jm/product/economic-and-social-survey-jamaica-2025-selected-indicators-overview/", "Economic and Social Survey Jamaica 2025 (Planning Institute of Jamaica)",
     "cement production (E5INDCEMCEM_PROD), the motor vehicle fleet by type (transport share rows) and fiscal-year growth; the download link did not come through"),
    ("https://unfccc.int/first-biennial-transparency-reports", "Jamaica's First Biennial Transparency Report and National Inventory Document",
     "lime, lubricant and HFC (R-32) values of the E5IPPU rows; the UNFCCC site shows a bot check to scripts"),
]
with open(JOB / "manual_downloads.csv", "w", newline="\n", encoding="utf-8") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(["url", "title", "what_it_would_settle"])
    for m in M:
        wr.writerow(m)
