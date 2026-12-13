"""Recalculation candidates of the Honduras demand trace, plus two sum checks.

usage: python -I build_candidates.py

Reads demand_basis.csv, loss_basis.csv, work/ben_canon.csv, work/ben_overrides.csv,
work/road_fuel_model.csv, work/inventory_values.csv and the downloaded World Bank and
UN files. Writes recalculation_candidates.csv, work/road_fuel_check.csv and
work/electricity_sum_check.csv. Proposals only; no model value changes.
"""
import csv
import json
import math
import os
from collections import defaultdict

import pandas as pd

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PJ = 0.0036 / 0.6196


def w(name, header, rows):
    with open(os.path.join(JOB, name), "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def main():
    db = pd.read_csv(os.path.join(JOB, "demand_basis.csv"))
    inv = pd.read_csv(os.path.join(JOB, "work", "inventory_values.csv"))
    comp = {c: g.set_index("year")["compiled_bau"].to_dict() for c, g in inv.groupby("code")}
    cells = {}
    for r in csv.DictReader(open(os.path.join(JOB, "work", "ben_canon.csv"), encoding="utf-8")):
        cells.setdefault((int(r["year"]), r["row_key"], r["fuel_key"]), float(r["kbep"]))
    for r in csv.DictReader(open(os.path.join(JOB, "work", "ben_overrides.csv"), encoding="utf-8")):
        cells[(int(r["year"]), r["row_key"], r["fuel_key"])] = float(r["kbep"])
    g = lambda y, rk, fk: cells.get((y, rk, fk), 0.0) or 0.0

    # official series
    wbj = json.load(open(os.path.join(JOB, "downloads", "wb_NY.GDP.MKTP.KD.ZG_HND.json")))
    wbg = {int(r["date"]): r["value"] for r in wbj[1] if r["value"] is not None}
    gm = math.prod(1 + wbg[y] / 100 for y in range(2015, 2025)) ** (1 / 10) - 1
    wpp = pd.read_excel(os.path.join(JOB, "downloads", "WPP2022_compact_wayback.xlsx"), "Medium variant", header=16)
    wpp = wpp[wpp["ISO3 Alpha-code"] == "HND"].set_index("Year")["Total Population, as of 1 July (thousands)"].astype(float)
    p35, p50 = wpp[2035] / wpp[2024], wpp[2050] / wpp[2024]

    # road fuel check
    mod = defaultdict(float)
    for r in csv.DictReader(open(os.path.join(JOB, "work", "road_fuel_model.csv"), encoding="utf-8")):
        mod[(r["fuel"], int(r["year"]))] = float(r["model_kbep"])
    rf = []
    tot_m, tot_b = {}, {}
    for y in range(2018, 2025):
        tm = tb = 0.0
        for f in ("DSL", "GSL", "LPG"):
            sub = any(k[0] == y and k[1] == "ROAD" for k in cells)
            if sub:
                b = g(y, "ROAD", f) + g(y, "SEA", f) + g(y, "TRA_NE", f)
                how = "CARRETERO + MARITIMO + TRANSPORTE NO ESPECIFICADO"
            else:
                b = g(y, "TRA", f) - (g(y, "AIR", f) if f == "GSL" else 0.0)
                how = "TRANSPORTE (no sub-rows printed)"
            m = mod[(f, y)]
            tm += m
            tb += b
            rf.append([y, f, round(m, 1), round(b, 2), round(m - b, 1), round((m / b - 1) * 100, 1) if b else "", how, f"HON-BEN{y}"])
        tot_m[y], tot_b[y] = tm, tb
        rf.append([y, "all", round(tm, 1), round(tb, 2), round(tm - tb, 1), round((tm / tb - 1) * 100, 1), "sum of the three fuels", f"HON-BEN{y}"])
    w(os.path.join("work", "road_fuel_check.csv"), ["year", "fuel", "model_kbep_at_floors", "balance_kbep", "difference_kbep", "difference_pct", "balance_cells", "source_id"], rf)

    # electricity sum check: model IND+RES+COM against the balance final consumption
    es = []
    for y in range(2018, 2025):
        m = sum(comp[c][y] for c in ("E5INDELE", "E5RESELE", "E5COMELE", "E5AGRELE", "E5TOTELE"))
        b = sum(g(y, k, "ELE") for k in ("IND", "RES", "COM", "AGR")) * PJ
        es.append([y, round(m, 4), round(b, 4), round(m - b, 4), round((m / b - 1) * 100, 2), f"HON-BEN{y}"])
    w(os.path.join("work", "electricity_sum_check.csv"), ["year", "model_pj", "balance_pj", "difference_pj", "difference_pct", "source_id"], es)

    # candidates
    road_factor = tot_b[2024] / tot_m[2024]
    cands = []
    un = db[db.projection_class == "unexplained"]
    for _, r in un.iterrows():
        code = r.code
        path = ""
        if code.startswith(("E5", "E6")):
            path = f"2024 {r.value_2024}, 2030 {round(comp[code][2030], 3)}, 2035 {r.value_2035}, 2050 {r.value_2050} ({r.unit})"
        known, method, v35, v50, src = r.note if isinstance(r.note, str) else "", "", "", "", ""
        if code.startswith("E5EXP"):
            fk = code[5:]
            hist = [abs(g(y, "EXP", fk)) for y in range(2018, 2025)]
            mean = sum(hist) / 7 * PJ
            method = ("hold the mean of the 2018-2024 balance exports from 2025, the rule the model already uses for LPG exports "
                      "(exports are trade, not a domestic driver)")
            v35 = v50 = round(mean, 4)
            src = ";".join(f"HON-BEN{y}" for y in range(2018, 2025))
        elif code.startswith(("E5IND", "E5COM", "E5AGR", "E5TAC", "E5TOT")):
            b24 = comp[code][2024]
            method = (f"2024 balance value grown at real GDP growth with elasticity 1; until the finance ministry path "
                      f"(manual download) is read, the 2015-2024 World Bank average of {gm*100:.2f} percent a year gives the values")
            v35, v50 = round(b24 * (1 + gm) ** 11, 4), round(b24 * (1 + gm) ** 26, 4)
            src = "HON-BEN2024;WB-GDP"
        elif code.startswith("E5RES"):
            b24 = comp[code][2024]
            method = "2024 balance value grown with the UN medium variant population of Honduras (1.50 percent in 2025 falling to 0.68 percent in 2050)"
            v35, v50 = round(b24 * p35, 4), round(b24 * p50, 4)
            src = "HON-BEN2024;UN-WPP2022"
            if code == "E5RESFIR":
                known += "; the balance shows residential firewood falling from 10,116 kBEP in 2018 to 8,198 in 2024 and 7,925 in 2025"
        elif code.startswith("E6"):
            method = (f"scale the 2024 demand so that road fuel equals the 2024 balance (factor {road_factor:.3f} on all four rows), "
                      f"replace the GDP column by Honduras growth, and grow with elasticity 1 at the {gm*100:.2f} percent World Bank average until the finance ministry path is read")
            v35 = round(r.value_2024 * road_factor * (1 + gm) ** 11, 4)
            v50 = round(r.value_2024 * road_factor * (1 + gm) ** 26, 4)
            src = "HON-BEN2024;WB-GDP"
        elif code.startswith("Techs_"):
            method = ("take the base fleet by type from the statistics institute table (2020 and 2021 by type, Cuadro 1) and "
                      "occupancy and km from a national transport survey; no value until those are matched to the model's nine groups")
            src = "HON-INE-PV2017-2021"
        cands.append([code, r.kt_co2e_2050 if not pd.isna(r.kt_co2e_2050) else 0.0, r.kt_co2e_2035 if not pd.isna(r.kt_co2e_2035) else "",
                      path, known, method, v35, v50, src])
    cands.sort(key=lambda c: -float(c[1] or 0))
    # loss step
    lb = pd.read_csv(os.path.join(JOB, "loss_basis.csv"))
    l24 = float(lb[lb.year == 2024].balance_matrix_loss_pct_of_available.iloc[0])
    ratio = 1 / (1 - l24 / 100)
    ele50 = sum(comp[c][2050] for c in ("E5INDELE", "E5RESELE", "E5COMELE"))
    cands.append(["ELE_TRANS and ELE_TRANS2 loss ratio", "", "",
                  "1.4446 in 2024, 1.457 in 2025, 1.4446 held 2026-2050 (ELE_DIST 1.0)",
                  "model losses 26 to 33 percent of input 2018-2024, 1 to 4 points below the balance matrix and 2 to 6 points below the SIN percentages printed in the balances; no transmission and distribution split published in the documents read",
                  f"hold the 2024 balance matrix loss share ({l24:.2f} percent of electricity available, ratio {ratio:.4f}); split 3 percent transmission (operator cap) and the rest distribution",
                  round(ratio, 4), round(ratio, 4), "HON-BEN2024;HON-ODS-PIEG2026-ANX"])
    hdr = ["rank", "row_or_step", "kt_co2e_2050_model_factor", "kt_co2e_2035_model_factor", "current_path", "what_is_known",
           "plain_method_from_official_sources", "proposed_2035", "proposed_2050", "source_ids", "note"]
    out = []
    for i, c in enumerate(cands, 1):
        note = ""
        if c[0].startswith("Techs_"):
            note = "share row; its emissions sit in the parent transport demand"
        elif c[0].startswith("ELE_TRANS"):
            note = "not ranked by a fuel factor; it raises generation by about " + f"{ele50 * (ratio - 1.4446):.2f} PJ in 2050 against the current ratio"
        elif c[0].startswith("E6"):
            note = "proposed values in the row's own unit (Gpkm or Gtkm)"
        else:
            note = "proposed values in PJ"
        out.append([i] + [round(x, 1) if isinstance(x, float) and j in (1, 2) else x for j, x in enumerate(c)] + [note])
    w("recalculation_candidates.csv", hdr, out)
    print("candidates", len(out), "gm", round(gm * 100, 3), "road factor", round(road_factor, 3), "pop", round(p35, 4), round(p50, 4))


if __name__ == "__main__":
    main()
