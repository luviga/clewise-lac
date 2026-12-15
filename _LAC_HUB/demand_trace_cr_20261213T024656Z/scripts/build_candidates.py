"""Rank the recalculation candidates of the Costa Rica demand trace.

usage: python -I build_candidates.py   (after build_tables.py)

Reads demand_basis.csv and loss_basis.csv of the job folder, writes recalculation_candidates.csv.
Proposals only; no model value changes.
"""
import csv
import os

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(JOB))
MODEL = os.path.join(ROOT, "areas", "CostaRica", "CR_ENERGY", "t1_confection")

import sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_tables import GH  # noqa: E402  central bank annual-report growth, 2019-2025
BCCR = {2026: 3.2, 2027: 3.3, 2028: 3.6}
LONG = 3.5  # ASSUMPTION: the central bank's 2027-2028 average of about 3.5 percent, held from 2029


def gdp(y):
    if y in GH:
        return GH[y]
    if y in BCCR:
        return BCCR[y]
    return LONG


def grow(v, y0, y1, elast=1.0, el_of=None):
    for y in range(y0 + 1, y1 + 1):
        e = el_of(y) if el_of else elast
        v *= 1 + e * gdp(y) / 100
    return v


def main():
    rows = list(csv.DictReader(open(os.path.join(JOB, "demand_basis.csv"), encoding="utf-8")))
    inv = {}
    for r in csv.DictReader(open(os.path.join(JOB, "work", "inventory_values.csv"), encoding="utf-8")):
        inv[(r["code"], int(r["year"]))] = float(r["compiled_b1_bau"])
    # projections workbook elasticities, for the transport proposal
    import pandas as pd
    pj = pd.read_excel(os.path.join(MODEL, "A2_Extra_Inputs", "A-Xtra_Projections.xlsx"), sheet_name=0).dropna(subset=["Year"]).set_index("Year")
    for c in ("e_Passenger", "e_Freight", "e_Public"):
        pj[c] = pj[c].astype(float).interpolate(limit_direction="forward")
    el = {"DEMTRNPASPUB": "e_Public", "DEMTRNPASPRI": "e_Passenger", "DEMTRNFREHEA": "e_Freight", "DEMTRNFRELIG": "e_Freight"}

    gdp_txt = (f"Costa Rica real GDP growth printed by the central bank: {GH[2023]:.1f}, {GH[2024]:.1f}, {GH[2025]:.1f} for 2023-2025 "
               "(annual reports 2024 and 2025), 3.2, 3.3, 3.6 projected for 2026-2028, then 3.5 held")
    out = []
    for r in rows:
        if r["projection_class"] != "unexplained":
            continue
        code = r["code"]
        kt50 = float(r["kt_co2e_2050"]) if r["kt_co2e_2050"] else None
        kt35 = float(r["kt_co2e_2035"]) if r["kt_co2e_2035"] else None
        if code.startswith("E5"):
            v = {y: inv[(code, y)] for y in (2022, 2024, 2030, 2035, 2050)}
            path = f"2022 {v[2022]:.4f}, 2024 {v[2024]:.4f}, 2030 {v[2030]:.4f}, 2035 {v[2035]:.4f}, 2050 {v[2050]:.4f} (PJ)"
            if code in ("E5TAEJTF", "E5TAEAVG"):
                method = ("none from the documents read: the balance prints aviation fuel without a domestic and international split; "
                          "first read the domestic share from a national source, then grow as the other rows")
                p35 = p50 = ""
                srcs = "CR-BEN2022"
            else:
                method = ("2022 balance value grown with " + gdp_txt + ", elasticity 1 (equal growth with GDP), until the 2023 and "
                          "2024 balances and an official sector outlook are read")
                p35 = round(grow(v[2022], 2022, 2035), 4)
                p50 = round(grow(v[2022], 2022, 2050), 4)
                srcs = "CR-BEN2022;CR-BCCR-MA2024;CR-BCCR-MA2025;CR-BCCR-IPM2026-10"
            note = "proposed values in PJ; " + r["note"]
            known = r["note"].split("; no official document read")[0]
        elif code.startswith("DEMTRN"):
            v = {y: inv[(code, y)] for y in (2021, 2024, 2030, 2035, 2050)}
            path = f"2021 {v[2021]:.4f}, 2024 {v[2024]:.4f}, 2030 {v[2030]:.4f}, 2035 {v[2035]:.4f}, 2050 {v[2050]:.4f} ({r['unit']})"
            col = el[code]
            elof = lambda y, c=col: float(pj.loc[y, c])
            gdp22 = GH[2022]
            v22 = v[2021] * (1 + elof(2022) * gdp22 / 100)
            p35 = round(grow(v22, 2022, 2035, el_of=elof), 4)
            p50 = round(grow(v22, 2022, 2050, el_of=elof), 4)
            method = ("keep the compiler rule and the model's elasticities, replace the GDP column by " + gdp_txt.replace("for 2023-2025", f"for 2023-2025 (and {GH[2022]:.1f} for 2022, annual report 2023)") +
                      "; then check the 2022 base against the balance road fuel (diesel at the vehicle floors is 28.5 percent above the "
                      "balance, gasoline 2.2 percent below, LPG 36.6 percent below) before any scaling")
            srcs = "CR-BCCR-MA2023;CR-BCCR-MA2024;CR-BCCR-MA2025;CR-BCCR-IPM2026-10;CR-BEN2022"
            known = r["note"]
            note = f"proposed values in {r['unit']}; the elasticities stay unsourced"
        else:
            path = "held share " + r["note"].split(" of ")[0].replace("share ", "")
            method = "none from the documents read; a modal split by vehicle type from the transport ministry or the statistics institute would settle it"
            p35 = p50 = ""
            srcs = ""
            known = r["note"]
            note = "share row; its emissions are inside its demand row"
        out.append([code, kt50, kt35, path, known, method, p35, p50, srcs, note])
    # loss steps
    out.append(["ELE_TRN and ELE_DTR (grid losses)", 0.0, 0.0,
                "ELE_TRN 1.04 and ELE_DTR 1.06 in every year 2021-2050 (total losses 9.29 percent of generation)",
                "the operator's factors (PEG 2024-2040 Table 6.2) give transmission losses of 1.5 to 2.4 percent and distribution losses "
                "of 7.2 to 9.8 percent in 2021-2024, total 9.4 to 11.1 percent; the operator projects 9.44 percent from 2023 to 2040",
                "use the operator's factors: transmission = generation / transmission energy and distribution = transmission / sales "
                "energy of Table 6.2 (historical to 2023, medium projection 2024-2040, 2040 held after)",
                "ELE_TRN 1.0246, ELE_DTR 1.0777 (2035)", "ELE_TRN 1.0245, ELE_DTR 1.0778 (2040 held)", "CR-ICE-PEG2024",
                "no direct emissions; total losses change by about 0.15 point from 2023, the split moves about 1.5 points from transmission to distribution"])
    known_order = sorted(out, key=lambda x: (-(x[1] if isinstance(x[1], float) else -1), x[0]))
    with open(os.path.join(JOB, "recalculation_candidates.csv"), "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["rank", "row_or_step", "kt_co2e_2050_model_factor", "kt_co2e_2035_model_factor", "current_path", "what_is_known",
                     "plain_method_from_official_sources", "proposed_2035", "proposed_2050", "source_ids", "note"])
        for i, x in enumerate(known_order, start=1):
            wr.writerow([i, x[0], "" if x[1] is None else round(x[1], 1), "" if x[2] is None else round(x[2], 1)] + x[3:])
    print(len(known_order), "candidates")


if __name__ == "__main__":
    main()
