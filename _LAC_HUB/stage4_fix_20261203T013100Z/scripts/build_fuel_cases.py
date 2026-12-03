"""Step 9: inputs/scenarios/fuel_prices_cases.csv, the fuel prices of the cases fuel_high (WEO 2025 Current Policies
Scenario) and fuel_low (WEO 2025 Net Zero Emissions by 2050 Scenario) for every row the central (Stated Policies)
build writes.

Central build (by values): the six LAC_COST_SRC jobs (fuel_prices.csv of each, rules F1 to F6), written by the
LAC_OVERNIGHT_COST_RUN job (STEPS rows only; D4: Dominican EXTT_CRU and PRO_COA take the DIST_CRU and DIST_COA
paths; D6: Ecuador coal on the WEO European Union steam coal series) and rule R3 for Ecuador crude (LAC_FIX_RUN:
DIST_CRU at Brent, EXTT_CRU at the export value, T5CRUEXP minus the export value, all on the WEO crude path).
Central method: P(y) = r x B(2024) x WEO_s(y) / WEO_s(2024) in projected years, observed (or r x benchmark) in
history years, WEO linear between 2024, 2035 and 2050 and flat after 2050. The ratio r and the 2024 benchmark are the
same in every case and WEO_s(2024) is one historical value for all scenarios, so the case price of a projected year is
    P_case(y) = P_central(y) x WEO_case(y) / WEO_STEPS(y)
of the row's benchmark series; years that are not projected keep the central value; the step at the join is that
of the central path times the case factor of its first projected year (reported, not smoothed).
Central values are read from the compiled BAU tables (B1_Output_Params/BAU/VariableCost.csv), i.e. the cells the
models carry, including the five cells the cost write kept.
Usage: python -I build_fuel_cases.py
Writes inputs/scenarios/fuel_prices_cases.csv and, in the job folder, fuel_case_checks.csv and fuel_join_steps.csv.
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
from collections import defaultdict

ROOT, JOB = M.ROOT, M.JOB
HUB = ROOT / "_LAC_HUB"
COUNTRIES = {
    "CostaRica": ("CR_ENERGY", "CostaRica/CR_ENERGY/t1_confection", "cost_src_cr_20261110T025401Z"),
    "DominicanRepublic": ("RD_ENERGY", "DominicanRepublic/RD_ENERGY", "cost_src_dr_20261110T025405Z"),
    "Ecuador": ("ECU_Energy", "Ecuador/ECU_Energy", "cost_src_ecu_20261110T025435Z"),
    "Guatemala": ("GUA_ENERGY", "Guatemala/GUA_ENERGY", "cost_src_gua_20261110T025448Z"),
    "Honduras": ("HON_ENERGY", "Honduras/HON_ENERGY", "cost_src_hon_20261110T073537Z"),
    "Jamaica": ("JAM_ENERGY", "Jamaica/JAM_ENERGY", "cost_src_jam_20261110T025557Z"),
}
CASES = {"fuel_high": "CPS", "fuel_low": "NZE"}
SERIES = {"crude": "IEA crude oil", "gas": "Natural gas United States", "coal": "Steam coal European Union"}
# rows outside the per-country tables: (country, technology) -> (path of, basis); the series and projected years are
# those of the row whose path it takes
FOLLOWS = {
    ("DominicanRepublic", "EXTT_CRU"): ("DIST_CRU", "D4 of LAC_OVERNIGHT_COST_RUN: takes the DIST_CRU path"),
    ("DominicanRepublic", "PRO_COA"): ("DIST_COA", "D4 of LAC_OVERNIGHT_COST_RUN: takes the DIST_COA path"),
    ("Ecuador", "DIST_OPE"): ("DIST_FOI", "Ecuador other products priced at the fuel oil export value and path"),
}
R3 = {("Ecuador", "DIST_CRU"): "R3: crude imports at Brent on the WEO crude path",
      ("Ecuador", "EXTT_CRU"): "R3: extraction priced at Ecuador's export value on the WEO crude path",
      ("Ecuador", "T5CRUEXP"): "R3: exports credited at minus Ecuador's export value on the WEO crude path"}
R3_FIRST_PROJECTED = 2026  # fix_run r3_build.py: observed 2021-2025, WEO path from 2026 (checked below by values)


def read(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def series_of(text, country, tech):
    t = (text or "").lower()
    if country == "Ecuador" and tech == "DIST_COA":
        return "coal"  # D6: Ecuador coal moved to the European Union series
    if "crude" in t:
        return "crude"
    if "gas" in t:
        return "gas"
    if "coal" in t:
        return "coal"
    return None


def weo_paths():
    pts = defaultdict(dict)
    for r in read(JOB / "weo_readings.csv"):
        name = next(k for k, v in SERIES.items() if v == r["series"])
        if r["scenario"] == "history":
            for s in ("CPS", "STEPS", "NZE"):
                pts[(name, s)][2024] = float(r["value"])
        else:
            pts[(name, r["scenario"])][int(r["year"])] = float(r["value"])
    return pts


def weo(pts, name, scen, y):
    p = pts[(name, scen)]
    if y <= 2024:
        return p[2024]
    if y >= 2050:
        return p[2050]
    a, b = (2024, 2035) if y <= 2035 else (2035, 2050)
    return p[a] + (p[b] - p[a]) * (y - a) / (b - a)


def main():
    pts = weo_paths()
    out, checks, joins = [], [], []
    for country, (model, path, job) in COUNTRIES.items():
        fp = read(HUB / job / "fuel_prices.csv")
        info = {}
        for r in fp:
            if r["scenario"] != "STEPS":
                continue
            d = info.setdefault(r["row"], dict(series=series_of(r.get("weo_series"), country, r["row"]),
                                               projected=set(), r=r.get("r", ""), sources=r.get("source_ids", "")))
            if r["case"] == "projected":
                d["projected"].add(int(r["year"]))
        for (c, tech), (src, basis) in FOLLOWS.items():
            if c == country and src in info:
                info[tech] = dict(info[src], basis=basis)
                if tech == "DIST_OPE" and not info.get("DIST_OPE", {}).get("projected"):
                    info[tech]["projected"] = set(info[src]["projected"])
        for (c, tech), basis in R3.items():
            if c == country:
                info[tech] = dict(series="crude", projected=set(range(R3_FIRST_PROJECTED, 2101)), r="R3",
                                  sources="fix_run_20261111T200825Z rule R3 (proposals.csv); BEN-001", basis=basis)
        vc = defaultdict(dict)
        for r in read(ROOT / path / "B1_Output_Params" / "BAU" / "VariableCost.csv"):
            if r["TECHNOLOGY"] in info:
                vc[(r["TECHNOLOGY"], r["MODE_OF_OPERATION"])][int(float(r["YEAR"]))] = float(r["Value"])
        for (tech, mode), years in sorted(vc.items()):
            d = info[tech]
            proj = sorted(y for y in years if y in d["projected"])
            s = d["series"]
            if s is None:  # no benchmark: the central value holds in every case
                for y in sorted(years):
                    for case in ("central",) + tuple(CASES):
                        out.append(dict(country=country, model=model, technology=tech, parameter="VariableCost",
                                        mode=mode, year=y, case=case, value=round(years[y], 6), unit="USD/GJ (MUSD/PJ)",
                                        ratio=d["r"], benchmark="none (held at the central value)",
                                        factor=1.0, source_ids=d["sources"]))
                checks.append(dict(country=country, technology=tech, mode=mode, check="no benchmark",
                                   result="held at the central value in both cases", detail=""))
                continue
            # check by values that the central projected years follow the STEPS path of the series
            if proj:
                y0 = proj[0]
                dev = max(abs(years[y] / years[y0] - weo(pts, s, "STEPS", y) / weo(pts, s, "STEPS", y0))
                          for y in proj) if years[y0] else 0.0
                checks.append(dict(country=country, technology=tech, mode=mode, check="central follows STEPS path",
                                   result="yes" if dev < 2e-3 else "no", detail=f"largest deviation {dev:.5f}"))
            for y in sorted(years):
                cen = years[y]
                out.append(dict(country=country, model=model, technology=tech, parameter="VariableCost", mode=mode,
                                year=y, case="central", value=round(cen, 6), unit="USD/GJ (MUSD/PJ)", ratio=d["r"],
                                benchmark=f"WEO 2025 {SERIES[s]} STEPS", factor=1.0,
                                source_ids=d["sources"] + ";WEO2025-T2.3"))
                for case, ws in CASES.items():
                    f = weo(pts, s, ws, y) / weo(pts, s, "STEPS", y) if y in d["projected"] else 1.0
                    out.append(dict(country=country, model=model, technology=tech, parameter="VariableCost",
                                    mode=mode, year=y, case=case, value=round(cen * f, 4), unit="USD/GJ (MUSD/PJ)",
                                    ratio=d["r"], benchmark=f"WEO 2025 {SERIES[s]} {ws}", factor=round(f, 6),
                                    source_ids=d["sources"] + ";WEO2025-T2.3"))
            if proj:
                y0 = proj[0]
                prev = years.get(y0 - 1)
                for case, ws in CASES.items():
                    f = weo(pts, s, ws, y0) / weo(pts, s, "STEPS", y0)
                    joins.append(dict(country=country, technology=tech, mode=mode, case=case, last_history_year=y0 - 1,
                                      last_history_value=prev, first_projected_year=y0,
                                      central_first_projected=round(years[y0], 4),
                                      case_first_projected=round(years[y0] * f, 4),
                                      step_central=round(years[y0] - prev, 4) if prev is not None else "",
                                      step_case=round(years[y0] * f - prev, 4) if prev is not None else ""))
    dest = ROOT / "inputs" / "scenarios" / "fuel_prices_cases.csv"
    fields = ["country", "model", "technology", "parameter", "mode", "year", "case", "value", "unit", "ratio",
              "benchmark", "factor", "source_ids"]
    with open(dest, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for name, rows in (("fuel_case_checks.csv", checks), ("fuel_join_steps.csv", joins)):
        with open(JOB / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print("rows", len(out), "central", sum(r["case"] == "central" for r in out))
    print("checks not following STEPS:", [c for c in checks if c["result"] == "no"])


if __name__ == "__main__":
    main()
