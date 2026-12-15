"""Build loss_basis.csv, gdp_basis.csv, hydrocarbon_chain.csv, recalculation_candidates.csv, sources.csv and
manual_downloads.csv for Jamaica. Official values are transcribed from the page images named in sources.csv."""
import csv
import json
from pathlib import Path
import pandas as pd

JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[1]
JAM = ROOT / "areas" / "Jamaica"
WORK = JOB / "work"
BAL_PJ = 0.006


def w(name, rows, cols):
    with open(JOB / name, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow(r)


bal = pd.concat([pd.read_csv(WORK / ("balance_%d.csv" % y)) for y in range(2020, 2025)])
bal["code"] = bal["row_label"].str.extract(r"^(\d\.\d(?:\.\d)?)")[0]


def cell(y, code, col):
    b = bal[(bal.year == y) & (bal.code == code) & (bal.column == col)]["value"]
    return float(b.sum()) if len(b) else 0.0


def tfc(y, col):
    b = bal[(bal.year == y) & (bal.row_label.str.upper().str.startswith("TOTAL FINAL")) & (bal.column == col)]["value"]
    return float(b.iloc[0]) if len(b) else 0.0


# ------------------------------------------------------------------ losses
iar = pd.read_csv(JAM / "JAM_ENERGY/B1_Output_Params/BAU/InputActivityRatio.csv")
trans = iar[iar.TECHNOLOGY == "ELE_TRANS"].set_index("YEAR")["Value"]
dist = iar[iar.TECHNOLOGY == "ELE_DIST"].set_index("YEAR")["Value"]
# JPS Table 8: net generation and losses, MWh (ES2021 p.15 for 2018-2020, ES2025 p.15 for 2021-2025)
JPS = {2018: (4355502, 1143994, "JAM-ES2021 p.15"), 2019: (4424839, 1148916, "JAM-ES2021 p.15"),
       2020: (4227433, 1184788, "JAM-ES2021 p.15"), 2021: (4303955, 1217766, "JAM-ES2025 p.15"),
       2022: (4424771, 1254574, "JAM-ES2025 p.15"), 2023: (4664859, 1299607, "JAM-ES2025 p.15"),
       2024: (4590936, 1229161, "JAM-ES2025 p.15")}
loss_rows = []
for y in range(2018, 2025):
    ng, lo, src = JPS[y]
    pct = 100 * lo / ng
    need_ratio = ng / (ng - lo)
    t = float(trans.get(y, float("nan"))) if y in trans.index else None
    d = float(dist.get(y, float("nan"))) if y in dist.index else None
    model_pct = 100 * (1 - 1 / (t * d)) if t else None
    bl = abs(cell(y, "2.5", "Electricity")) if y >= 2020 else None
    be = tfc(y, "Electricity") if y >= 2020 else None
    bpct = 100 * bl / (bl + be) if bl else None
    note = ""
    if y == 2021:
        note = "regulator: 28.29 percent of net generation (JAM-OUR-2023 p.117, 8.7.4)"
    if y == 2022:
        note = "regulator: 28.35 percent of net generation, technical 7.77 and non-technical 20.59 (JAM-OUR-2023 p.117, 8.7.4)"
    if y == 2019:
        note = "regulator: 26.05 percent of net generation at the end of 2019 (JAM-OUR-2023 p.118, 8.7.7)"
    loss_rows.append(dict(
        year=y, ele_trans_ratio=t if t else "", ele_dist_ratio=d if d else "",
        model_loss_pct_of_input=round(model_pct, 2) if model_pct else "",
        jps_net_generation_mwh=ng, jps_losses_mwh=lo, jps_loss_pct_of_net_generation=round(pct, 2),
        ratio_that_reproduces_jps=round(need_ratio, 4),
        diff_model_vs_jps_pts=round(model_pct - pct, 2) if model_pct else "",
        balance_td_losses_kboe=bl if bl is not None else "", balance_electricity_final_kboe=be if be is not None else "",
        balance_loss_pct_of_supply=round(bpct, 2) if bpct else "",
        jps_source=src, balance_source=("JAM-NEB%d row 2.5 and Total Final Consumption" % y) if y >= 2020 else "",
        transmission_distribution_split="not published in the documents read; the regulator splits losses into technical and non-technical, not transmission and distribution",
        note=note))
lr_after = ("ELE_TRANS 1.0 and ELE_DIST 1.27 in every year %d-%d; no source holds 1.27 or a held ratio; the operator's losses imply 1.35 to 1.39 in 2018-2024"
            % (min(dist.index), max(dist.index)))
loss_rows.append(dict(year="2025-2055", ele_trans_ratio=1.0, ele_dist_ratio=1.27, model_loss_pct_of_input=21.26,
                      jps_net_generation_mwh=4413014, jps_losses_mwh=1162487, jps_loss_pct_of_net_generation=round(100 * 1162487 / 4413014, 2),
                      ratio_that_reproduces_jps=round(4413014 / (4413014 - 1162487), 4), diff_model_vs_jps_pts="",
                      balance_td_losses_kboe="", balance_electricity_final_kboe="", balance_loss_pct_of_supply="",
                      jps_source="JAM-ES2025 p.15 (2025 preliminary)", balance_source="",
                      transmission_distribution_split="", note=lr_after))
w("loss_basis.csv", loss_rows, list(loss_rows[0].keys()))

# ------------------------------------------------------------------ GDP
# calendar-year growth from the statistics institute (STATIN): annual table 50 to 2023 (GDP, 2015 prices);
# 2024 and 2025 only as preliminary total value added in the fourth-quarter news releases
st = pd.read_csv(WORK / "statin_gdp.csv")
CAL = {int(r.year): (r.growth_pct, "JAM-STATIN-A50 (GDP, 2015 prices)") for r in st[st.table == "annual 50"].itertuples()}
CAL[2024] = (-0.7, "JAM-STATIN-Q4-2024 p.2 (total value added, preliminary, 2007 prices)")
CAL[2025] = (0.1, "JAM-STATIN-Q4-2025 p.2 (total value added, preliminary, 2015 prices)")
SFY = {int(r.year): r.recomputed_from_levels for r in st[st.table == "quarterly 56"].itertuples()}


def statin_src(y):
    parts = (["calendar: " + CAL[y][1]] if y in CAL else []) + (["fiscal year: JAM-STATIN-Q56 (total value added, 2015 prices)"] if (y - 1) in SFY else [])
    return "; ".join(parts)
# fiscal-year real GDP growth, percent (FY ending in March of calendar year y+1 is labelled FY y/y+1)
FY = {2020: (-11.1, "JAM-FPP2023 p.20 Table 2F (actual)"), 2021: (8.2, "JAM-FPP2023 p.20 Table 2F (actual)"),
      2022: (4.7, "JAM-FPP2024 p.23 Table 2G (actual)"), 2023: (1.9, "JAM-FPP2025 p.21 Table 2G (actual)"),
      2024: (-0.5, "JAM-FPP2026 p.21 Table 2G (actual)"), 2025: (-4.5, "JAM-FPP2026 p.21 Table 2G (estimate)"),
      2026: (-0.5, "JAM-FPP2026 p.21 Table 2G (projection)"), 2027: (3.3, "JAM-FPP2026 p.21 Table 2G (projection)"),
      2028: (2.6, "JAM-FPP2026 p.21 Table 2G (projection)"), 2029: (1.0, "JAM-FPP2026 p.21 Table 2G (projection)")}
pr = pd.read_excel(JAM / "JAM_TRANSPORT/A2_Extra_Inputs/A-Xtra_Projections.xlsx", sheet_name=0)
gdp_rows = []
for _, r in pr.iterrows():
    y = int(r["Year"])
    if y > 2050:
        continue
    fy = FY.get(y - 1)
    gv = r["Variation_GDP"]
    off = fy[0] if fy else ""
    gdp_rows.append(dict(item="GDP growth (percent)", file="JAM_TRANSPORT/A2_Extra_Inputs/A-Xtra_Projections.xlsx",
                         sheet="Projections", year=y, model_value=round(gv, 6),
                         official_value=off, official_basis=("fiscal year %d/%02d real GDP growth" % (y - 1, y % 100)) if fy else "none published",
                         source_id=fy[1] if fy else "",
                         difference=("%+.2f" % (gv - off)) if fy else "",
                         statin_calendar_growth=CAL[y][0] if y in CAL else "", statin_fiscal_year_value_added_growth=SFY.get(y - 1, ""),
                         statin_source=statin_src(y),
                         use_in_model="drives the seven E6 transport activity demands: demand(y) = demand(y-1) x (1 + elasticity x growth / 100), 2021 included",
                         note=("equals the official fiscal-year figure to one decimal" if fy and abs(round(gv, 1) - off) < 0.05 else
                               ("2021 repeats the FY2021/22 value" if y == 2021 else ("differs from the official figure; the FY2025/26 figure is the Ministry's estimate in the 2026 Fiscal Policy Paper; STATIN's later fiscal-year figure for total value added is -1.23" if y == 2026 else ("no official figure for this year; the government's projections end in FY2029/30" if not fy else "differs from the official figure"))))))
for col in ("e_Passenger", "e_Freight"):
    for _, r in pr.iterrows():
        y = int(r["Year"])
        if y > 2050 or y not in (2021, 2025, 2026, 2030, 2031, 2035, 2036, 2040, 2041, 2045, 2046, 2050):
            continue
        gdp_rows.append(dict(item="elasticity %s" % col, file="JAM_TRANSPORT/A2_Extra_Inputs/A-Xtra_Projections.xlsx",
                             sheet="Projections", year=y, model_value=round(r[col], 6), official_value="", official_basis="none published",
                             source_id="", difference="", statin_calendar_growth="", statin_fiscal_year_value_added_growth="", statin_source="",
                             use_in_model="multiplies the GDP growth for passenger (e_Passenger) and freight (e_Freight) rows",
                             note="1.0 to 2025, then a value that makes elasticity x growth fall in a straight line within each five-year block (product 1.93 in 2026 to 1.79 in 2030, 1.96 to 1.82, 2.18 to 2.01, 2.32 to 2.12, 2.31 to 2.11); no source"))
gr = pd.read_excel(JAM / "JAM_TRANSPORT/_GDP_Ref.xlsx", sheet_name="GDP")
for _, r in gr.iterrows():
    y = int(r["Year"])
    if y in (2021, 2022, 2025, 2030, 2035, 2050):
        gdp_rows.append(dict(item="GDP level and growth (_GDP_Ref.xlsx)", file="JAM_ENERGY/_GDP_Ref.xlsx and JAM_TRANSPORT/_GDP_Ref.xlsx",
                             sheet="GDP", year=y, model_value="%.3f (growth %s)" % (r["GDP"], "" if pd.isna(r["GDP_Growth"]) else r["GDP_Growth"]),
                             official_value=FY[y - 1][0] if (y - 1) in FY else "", official_basis="fiscal-year real GDP growth" if (y - 1) in FY else "",
                             source_id=FY[y - 1][1] if (y - 1) in FY else "", difference="",
                             statin_calendar_growth=CAL[y][0] if y in CAL else "", statin_fiscal_year_value_added_growth=SFY.get(y - 1, ""),
                             statin_source=statin_src(y),
                             use_in_model="read by the B1 runners only to divide results by GDP; drives no demand",
                             note="the same table (68004 in 2018, 70634 in 2019, 69561 in 2020, then 3.5 percent a year) sits in the Costa Rica, Guatemala and Honduras folders; it is not Jamaican data; sheets Elasticities and Intensities are read by no Jamaica script"))
gdp_rows.append(dict(item="GDP growth (percent), JAM_ENERGY", file="JAM_ENERGY/A2_Extra_Inputs/A-Xtra_Projections.xlsx", sheet="Projections",
                     year="2019-2055", model_value="3.87, -1.52, then 3.5", official_value="", official_basis="", source_id="", difference="",
                     statin_calendar_growth="", statin_fiscal_year_value_added_growth="", statin_source="",
                     use_in_model="none: JAM_ENERGY has no GDP coupling row",
                     note="the same column as the Honduras model; elasticities 0.82, 16.06, 5.25 falling to 0.30; not Jamaican data"))
w("gdp_basis.csv", gdp_rows, list(gdp_rows[0].keys()))

# ------------------------------------------------------------------ hydrocarbon chain
lo = pd.read_csv(JAM / "JAM_ENERGY/B1_Output_Params/BAU/TotalTechnologyAnnualActivityLowerLimit.csv")
up = pd.read_csv(JAM / "JAM_ENERGY/B1_Output_Params/BAU/TotalTechnologyAnnualActivityUpperLimit.csv")
dem = pd.read_csv(JAM / "JAM_ENERGY/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv").pivot_table(index="FUEL", columns="YEAR", values="Value")
PROD = {"GSL": ("Gasoline", "REF_GSL", None), "DSL": ("Diesel Oil", "REF_DSL", "E5EXPDSL"), "JET": ("Jet Kerosene", "REF_JET", "E5EXPJET"),
        "FOI": ("Fuel Oil", "REF_FOI", "E5EXPFOI"), "LPG": ("LPG", "REF_LPG", None)}
hc = []
for y in (2021, 2022, 2023, 2024):
    for p, (col, ref, exp) in PROD.items():
        rk = cell(y, "2.2", col)
        ex = abs(cell(y, "1.3", col))
        imp = cell(y, "1.2", col)
        fin = tfc(y, col)
        powr = abs(sum(cell(y, c, col) for c in ("2.1", )) or 0) + abs(bal[(bal.year == y) & (bal.row_label.str.contains(r"^2\.1\.\d", regex=True)) & (bal.column == col)]["value"].sum())
        l = lo[(lo.TECHNOLOGY == ref) & (lo.YEAR == y)]["Value"]
        u = up[(up.TECHNOLOGY == ref) & (up.YEAR == y)]["Value"]
        lv = float(l.iloc[0]) if len(l) else ""
        uv = float(u.iloc[0]) if len(u) else ""
        mexp = float(dem.loc[exp, y]) if exp else 0.0
        use_pj = (fin + powr) * BAL_PJ
        hc.append(dict(year=y, product=p, balance_refinery_output_kboe=rk, balance_refinery_output_pj=round(rk * BAL_PJ, 3),
                       model_ref_lower_pj=lv, model_ref_upper_pj=uv,
                       diff_lower_vs_balance_pct=round(100 * (lv / (rk * BAL_PJ) - 1), 1) if rk and lv != "" else "",
                       balance_imports_kboe=imp, balance_reexports_bunkering_kboe=ex, balance_reexports_pj=round(ex * BAL_PJ, 3),
                       model_export_demand_pj=round(mexp, 4),
                       balance_domestic_use_pj=round(use_pj, 3),
                       forced_output_exceeds_use_plus_exports="yes" if lv != "" and lv > use_pj + mexp + 1e-9 else "no",
                       source_id="JAM-NEB%d rows 1.2, 1.3, 2.1, 2.2 and Total Final Consumption" % y,
                       note=("model export demand is zero; balance re-exports and bunkering of diesel are not in the model" if p == "DSL" and ex else
                             ("2024 is a projection year in the model" if y == 2024 else ""))))
w("hydrocarbon_chain.csv", hc, list(hc[0].keys()))
print("hydrocarbon rows", len(hc))
