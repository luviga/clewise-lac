"""Step C1: model_levers.csv from B1_Output_Params/BAU of the seven energy-chain models (read-only).

One row per model, channel and model row the channel would move. Units come from the
model's own A1_Outputs workbooks (A-O_Demand.xlsx unit columns, A-O_Parametrization.xlsx
unit columns); where a workbook states none, the row says so.
"""
import csv
import re
from pathlib import Path

import openpyxl
import pandas as pd

JOB = Path(__file__).resolve().parent.parent
REPO = JOB.parent.parent
MODELS = [
    ("CR_ENERGY", "Costa Rica", "CostaRica/CR_ENERGY/t1_confection"),
    ("RD_ENERGY", "Dominican Republic", "DominicanRepublic/RD_ENERGY"),
    ("ECU_Energy", "Ecuador", "Ecuador/ECU_Energy"),
    ("GUA_ENERGY", "Guatemala", "Guatemala/GUA_ENERGY"),
    ("HON_ENERGY", "Honduras", "Honduras/HON_ENERGY"),
    ("JAM_ENERGY", "Jamaica", "Jamaica/JAM_ENERGY"),
    ("JAM_TRANSPORT", "Jamaica", "Jamaica/JAM_TRANSPORT"),
]
YEARS = [2024, 2030, 2035, 2050]
SOLAR_WIND = re.compile(r"SOL|SUN|SPV|PV|CSP|WND|WIND|WNO|WNS")
STORAGE = re.compile(r"STO|BAT|BESS")
PAS_PRI = {"DEMTRNPASPRI", "E6TDPASPRI"}
PAS_PUB = {"DEMTRNPASPUB", "E6TDPASPUB", "E6TDPASTUR"}
FRE = {"DEMTRNFREHEA", "DEMTRNFRELIG", "E6TDFREHEA", "E6TDFRELIG", "E6TDFREMAM"}
# representative road vehicle per group for energy use per vehicle-km (gasoline car, diesel truck)
REP_CAR = {"CR_ENERGY": "TRNSEDGSL", "RD_ENERGY": "TRAUTGSL", "GUA_ENERGY": "TRAUTGSL",
           "HON_ENERGY": "TRAUTGSL", "JAM_TRANSPORT": "TRAUTGSL"}
REP_TRUCK = {"CR_ENERGY": "TRNFREHEADSL", "RD_ENERGY": "TRYTKDSL", "GUA_ENERGY": "TRYTKDSL",
             "HON_ENERGY": "TRYTKDSL", "JAM_TRANSPORT": "TRYTKDSL"}
PRIVATE_SHARE_ROWS = ("TRNSED", "TRNSUV", "TRNMOT", "Techs_Auto", "Techs_SUV", "Techs_Motos")
FREIGHT_SHARE_ROWS = ("TRNFREHEA", "TRNFRELIG", "Techs_He_Freight", "Techs_Li_Freight")


def b1(path, param):
    f = REPO / path / "B1_Output_Params" / "BAU" / f"{param}.csv"
    if not f.exists():
        return None
    return pd.read_csv(f, low_memory=False)


def years(df, col, key):
    s = df[df[col] == key]
    out = {}
    for y in YEARS:
        v = s[s.YEAR == y].Value
        out[y] = round(float(v.iloc[0]), 6) if len(v) else ""
    return out


def demand_sheet(path):
    wb = openpyxl.load_workbook(REPO / path / "A1_Outputs" / "A-O_Demand.xlsx", read_only=True,
                                data_only=True)
    ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    ucol = None
    for name in ("Target.Unit", "Unit"):
        if name in head:
            ucol = head.index(name)
            break
    info = {}
    for i, r in enumerate(rows[1:], start=2):
        if r[1] is None:
            continue
        info[str(r[1])] = {"kind": r[0], "unit": (str(r[ucol]) if ucol is not None and r[ucol] is not None else ""),
                           "cap": r[3], "oar": r[4], "km": r[5], "row": i,
                           "units": (r[head.index("Ref.OAR.BY.Unit")] if "Ref.OAR.BY.Unit" in head else "",
                                     r[head.index("Ref.km.BY.Unit")] if "Ref.km.BY.Unit" in head else "")}
    return ws.title, info


def param_units(path):
    wb = openpyxl.load_workbook(REPO / path / "A1_Outputs" / "A-O_Parametrization.xlsx", read_only=True,
                                data_only=True)
    out = {}
    for ws in wb.worksheets:
        rows = ws.iter_rows(values_only=True)
        head = [str(h) for h in next(rows)]
        if "Parameter" not in head or "Tech" not in head:
            continue
        ti, pi = head.index("Tech"), head.index("Parameter")
        ui = head.index("Unit") if "Unit" in head else None
        for r in rows:
            if r[ti] and r[pi] in ("CapitalCost", "FixedCost") and ui is not None and r[ui]:
                out[(str(r[ti]), r[pi])] = str(r[ui]).replace("M US$ /Gvkm", "M US$ / Gvkm")
    return out


def main():
    rows = []

    def add(model, country, ch, kind, param, tech, fuel, unit, vals, file, note="", base=("", "")):
        rows.append({"model": model, "country": country, "channel": ch, "lever": kind,
                     "parameter": param, "technology": tech, "fuel": fuel, "unit": unit,
                     "bau_2024": vals.get(2024, ""), "bau_2030": vals.get(2030, ""),
                     "bau_2035": vals.get(2035, ""), "bau_2050": vals.get(2050, ""),
                     "base_year": base[0], "base_year_value": base[1], "file": file, "note": note})

    for model, country, path in MODELS:
        sad = b1(path, "SpecifiedAnnualDemand")
        sheet, dinfo = demand_sheet(path)
        punits = param_units(path)
        fdem = f"{path}/B1_Output_Params/BAU/SpecifiedAnnualDemand.csv"
        wbd = f"{path}/A1_Outputs/A-O_Demand.xlsx, sheet {sheet}"
        fuels = sorted(sad.FUEL.dropna().unique())
        # D channels: electricity demand rows and their sum
        ele = [f for f in fuels if f.endswith("ELE") and f.startswith("E5")
               and sad[(sad.FUEL == f) & (sad.YEAR >= 2024)].Value.abs().sum() > 0]
        ele = [f for f in ele if f not in ("E5ALLTRNELE", "E5TOTELE")]
        if not ele:
            for ch in ("D1", "D2", "D3"):
                add(model, country, ch, "none", "SpecifiedAnnualDemand", "", "", "", {}, fdem,
                    "no electricity demand row above zero; the model holds transport only")
        else:
            tot = {y: round(sum(float(years(sad, "FUEL", f)[y] or 0) for f in ele), 6) for y in YEARS}
            for ch in ("D1", "D2", "D3"):
                add(model, country, ch, "electricity demand, total", "SpecifiedAnnualDemand", "",
                    "+".join(ele), dinfo.get(ele[0], {}).get("unit") or "PJ (no unit column in the workbook)",
                    tot, fdem, "sum of the electricity demand rows listed; sizing base for D1, D2 and D3")
            for f in ele:
                ch = "D1" if "IND" in f else ("D2;D3" if "COM" in f else ("D2" if "RES" in f else "D1;D2;D3"))
                u = dinfo.get(f, {}).get("unit") or "PJ (no unit column in the workbook)"
                add(model, country, ch, "electricity demand row", "SpecifiedAnnualDemand", "", f, u,
                    years(sad, "FUEL", f), fdem, f"unit from {wbd}, row {dinfo.get(f, {}).get('row', '')}")
        # T channels
        iar, oar = b1(path, "InputActivityRatio"), b1(path, "OutputActivityRatio")
        pas = [f for f in fuels if f in PAS_PRI | PAS_PUB]
        fre = [f for f in fuels if f in FRE]
        if not pas:
            tro = [f for f in fuels if f.startswith("E5TRO") and sad[(sad.FUEL == f) & (sad.YEAR >= 2024)].Value.abs().sum() > 0]
            if tro:
                for f in tro:
                    add(model, country, "T1", "road transport fuel demand", "SpecifiedAnnualDemand", "", f,
                        dinfo.get(f, {}).get("unit", "PJ"), years(sad, "FUEL", f), fdem,
                        "no passenger service demand; road transport enters as fuel demand for all road vehicles")
            else:
                add(model, country, "T1", "none", "", "", "", "", {}, fdem,
                    "no passenger service demand and no road fuel demand; transport sits in JAM_TRANSPORT")
        for f in pas:
            add(model, country, "T1", "passenger service demand", "SpecifiedAnnualDemand", "", f,
                dinfo.get(f, {}).get("unit") or "Gpkm (no unit column in the workbook)", years(sad, "FUEL", f), fdem,
                f"unit from {wbd}, row {dinfo.get(f, {}).get('row', '')}")
        if not fre:
            add(model, country, "T2", "none", "", "", "", "", {}, fdem, "no freight service demand row")
        for f in fre:
            add(model, country, "T2", "freight service demand", "SpecifiedAnnualDemand", "", f,
                dinfo.get(f, {}).get("unit") or "Gtkm (no unit column in the workbook)", years(sad, "FUEL", f), fdem,
                f"unit from {wbd}, row {dinfo.get(f, {}).get('row', '')}")
        for key, info in dinfo.items():
            if key.startswith(PRIVATE_SHARE_ROWS) or key.startswith(FREIGHT_SHARE_ROWS):
                ch = "T1" if key.startswith(PRIVATE_SHARE_ROWS) else "T2"
                ou, ku = info["units"]
                add(model, country, ch, "occupancy or load per vehicle (base year)", "A-O_Demand Ref.OAR.BY", key, "",
                    str(ou or "passengers or tonnes per vehicle"), {}, wbd,
                    f"row {info['row']}; enters OutputActivityRatio of the group's vehicles",
                    base=("base year", info["oar"]))
                add(model, country, ch, "distance per vehicle per year (base year)", "A-O_Demand Ref.km.BY", key, "",
                    str(ku or "km per vehicle per year"), {}, wbd,
                    f"row {info['row']}; enters the fleet and capacity conversion", base=("base year", info["km"]))
        for ch, rep, dem in (("T1", REP_CAR, PAS_PRI), ("T2", REP_TRUCK, {"DEMTRNFREHEA", "E6TDFREHEA"})):
            t = rep.get(model)
            if t is None or iar is None:
                continue
            si = iar[iar.TECHNOLOGY == t]
            for fuel in sorted(si.FUEL.dropna().unique()):
                add(model, country, ch, "energy use per vehicle-km", "InputActivityRatio", t, fuel,
                    "PJ per Gvkm (model energy unit over vehicle activity unit)", years(si, "FUEL", fuel),
                    f"{path}/B1_Output_Params/BAU/InputActivityRatio.csv")
            so = oar[(oar.TECHNOLOGY == t) & (oar.FUEL.isin(dem))]
            for fuel in sorted(so.FUEL.dropna().unique()):
                add(model, country, ch, "service per vehicle-km (occupancy or load)", "OutputActivityRatio", t, fuel,
                    "Gpkm or Gtkm per Gvkm", years(so, "FUEL", fuel),
                    f"{path}/B1_Output_Params/BAU/OutputActivityRatio.csv")
        # C1 and C2: costs
        for param in ("CapitalCost", "FixedCost"):
            df = b1(path, param)
            fcost = f"{path}/B1_Output_Params/BAU/{param}.csv"
            techs = sorted(df.TECHNOLOGY.dropna().unique())
            pw = [t for t in techs if re.match(r"(PP|PWR)", t) and SOLAR_WIND.search(t)]
            st = [t for t in techs if STORAGE.search(t) and t != "BACKSTOP"]
            if model == "JAM_TRANSPORT":
                add(model, country, "C1", "none", param, "", "", "", {}, fcost, "no power technologies")
            else:
                for t in pw + st:
                    u = punits.get((t, param), "M US$ / GW (no unit cell in the workbook)")
                    add(model, country, "C1", "solar or wind plant" if t in pw else "battery storage",
                        param, t, "", u, years(df, "TECHNOLOGY", t), fcost)
                if not st:
                    add(model, country, "C1", "none", param, "battery storage", "", "", {}, fcost,
                        "no battery storage technology in the model")
            veh = [t for t in techs if t.startswith("TR") and not t.endswith("HYD")
                   and not t.startswith(("TRX", "TRAN", "TRM AM", "TRMAM", "TRMAR", "TRAV", "TRNPASRAI"))]
            if not veh:
                add(model, country, "C2", "none", param, "", "", "", {}, fcost,
                    "no road vehicle technologies; road transport enters as fuel demand" if model == "ECU_Energy"
                    else "no road vehicle technologies; they sit in JAM_TRANSPORT")
                continue
            groups = {}
            for t in veh:
                g = re.sub(r"(HYB)?(DSL|GSL|ELE|LPG|NGV|NGS|HG|HD|PHG|PHD|FOI|Flex_Fuel)$", "", t)
                groups.setdefault(g, []).append(t)
            for g, ts in sorted(groups.items()):
                vals = {}
                for y in YEARS:
                    v = [years(df, "TECHNOLOGY", t)[y] for t in ts]
                    v = [x for x in v if x != "" and x != 0]
                    vals[y] = round(sum(v) / len(v), 6) if v else ""
                u = punits.get((ts[0], param), "M US$ / Gvkm (no unit cell in the workbook)")
                add(model, country, "C2", "road vehicle group, mean of technologies", param, g, "", u, vals, fcost,
                    "mean over " + " ".join(ts) + " (hydrogen vehicles and zero costs left out)")
    with open(JOB / "model_levers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
