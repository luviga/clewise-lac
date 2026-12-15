"""Step 1 and step 2 of the Ecuador demand trace.

Writes, in the job folder:
- demand_inventory.csv: every row of Demand_Projection with compiled values 2021-2050, growth statistics,
  2024/2035/2050 PJ and kt CO2 eq at the model's own factor (label CO2e_DE of the supplying technology).
- history_check.csv: model 2021-2023 against the balance (BEN 2023 edition, the edition holding 2023),
  plus the BEN 2024 edition (revisions of 2021-2023 and the 2024 value) for information.
- workbook_check.txt: compiled SpecifiedAnnualDemand against the demand workbooks.
Usage: python -I inventory.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trace_common import (BEN_MAP, JOB, MODEL, NOT_ENERGY, PJ_PER_KBEP, YEARS, ben, ben_value,  # noqa: E402
                          compiled_demand, demand_workbook, within)


def emission_factors():
    o = pd.read_csv(MODEL / "B1_Output_Params" / "BAU" / "OutputActivityRatio.csv")
    e = pd.read_csv(MODEL / "B1_Output_Params" / "BAU" / "EmissionActivityRatio.csv")
    e = e[e.EMISSION == "CO2e_DE"]
    out = {}
    for fuel in o.FUEL.unique():
        techs = o[(o.FUEL == fuel)].TECHNOLOGY.unique()
        if len(techs) != 1:
            continue
        t = techs[0]
        ef = {}
        for y in (2024, 2035, 2050):
            x = e[(e.TECHNOLOGY == t) & (e.YEAR == y)]
            ef[y] = float(x.Value.iloc[0]) if not x.empty else 0.0
        out[fuel] = (t, ef)
    return out


def growth_stats(v, last_obs_idx):
    """v: values 2021..2050. Returns yearly growth list from the year after last observed, flags, averages."""
    base = v[last_obs_idx]
    g = []
    for i in range(last_obs_idx + 1, len(v)):
        g.append(v[i] / v[i - 1] - 1 if v[i - 1] != 0 else np.nan)
    g = np.array(g, dtype=float)
    finite = g[np.isfinite(g)]
    if base == 0 or len(finite) == 0:
        const = "all zero" if np.allclose(v, 0) else "n/a"
        return g, const, np.nan, np.nan
    const = "yes" if np.nanmax(np.abs(finite - finite[0])) < 1e-6 else "no"
    n35 = 2035 - (2021 + last_obs_idx)
    n50 = 2050 - (2021 + last_obs_idx)
    a35 = (v[2035 - 2021] / base) ** (1 / n35) - 1 if v[2035 - 2021] > 0 else np.nan
    a50 = (v[2050 - 2021] / base) ** (1 / n50) - 1 if v[2050 - 2021] > 0 else np.nan
    return g, const, a35, a50


def main():
    wb = demand_workbook()
    comp = compiled_demand()
    efs = emission_factors()
    b = ben()

    # workbook check
    lines = []
    wbv = wb.set_index("Fuel/Tech")
    common = [c for c in comp.index if c in wbv.index]
    d = (wbv.loc[common, YEARS].astype(float) - comp.loc[common, YEARS]).abs().max().max()
    lines.append(f"A-O_Demand.xlsx (sheet Demand_Projection) vs compiled BAU SpecifiedAnnualDemand: {len(common)} demand rows, max abs difference {d:.3g} PJ")
    for name, sheet in [("A-O_Demand_COMPLETED.xlsx", 0), ("A-O_Demand_Ecuador.xlsx", 0)]:
        x = pd.read_excel(MODEL / "A1_Outputs" / name, sheet_name=sheet).set_index("Fuel/Tech")
        cc = [c for c in common if c in x.index]
        dd = (x.loc[cc, YEARS].astype(float) - comp.loc[cc, YEARS]).abs()
        lines.append(f"{name} vs compiled: max abs difference {dd.max().max():.3g} PJ; rows differing by more than 1e-9: {int((dd.max(axis=1) > 1e-9).sum())}")
    for scen in ("NDC", "LTS"):
        p = MODEL / "B1_Output_Params" / scen / "SpecifiedAnnualDemand.csv"
        if p.exists():
            s = pd.read_csv(p).pivot_table(index="FUEL", columns="YEAR", values="Value")
            cc = [c for c in common if c in s.index]
            dd = (s.loc[cc, YEARS] - comp.loc[cc, YEARS]).abs().max(axis=1)
            lines.append(f"{scen} compiled demand rows differing from BAU by more than 1e-6 PJ in any year: {int((dd > 1e-6).sum())} of {len(cc)}")
    (JOB / "workbook_check.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))

    inv = []
    hist = []
    for _, r in wb.iterrows():
        code = r["Fuel/Tech"]
        mode = r["Projection.Mode"]
        unit = r["Target.Unit"] if isinstance(r["Target.Unit"], str) else ""
        if code in comp.index:
            v = comp.loc[code, YEARS].values.astype(float)
            src = "compiled"
        else:
            v = r[YEARS].values.astype(float)
            src = "workbook (not a demand parameter)"
        # last observed year: 2023 where the balance holds the row and 2021-2023 match, else judged in basis step
        pairs = BEN_MAP.get(code)
        last_obs = 2023
        g, const, a35, a50 = growth_stats(v, last_obs - 2021)
        rec = {
            "code": code, "name": r["Name"], "unit": unit, "mode": mode, "values_from": src,
            "last_observed_year": last_obs,
            "growth_first_years_pct": ";".join("" if not np.isfinite(x) else f"{100 * x:.2f}" for x in g[:6]),
            "constant_rate": const,
            "avg_rate_to_2035_pct": "" if not np.isfinite(a35) else round(100 * a35, 3),
            "avg_rate_to_2050_pct": "" if not np.isfinite(a50) else round(100 * a50, 3),
        }
        for y in YEARS:
            rec[str(y)] = round(v[y - 2021], 6)
        tech, ef = efs.get(code, ("", {2024: 0.0, 2035: 0.0, 2050: 0.0}))
        rec["supplying_technology"] = tech
        for y in (2024, 2035, 2050):
            rec[f"pj_{y}"] = round(v[y - 2021], 4) if unit in ("PJ", "") and code not in NOT_ENERGY else ""
            rec[f"ef_{y}_mt_per_pj"] = ef[y]
            rec[f"kt_co2e_{y}"] = round(v[y - 2021] * ef[y] * 1000, 2) if code not in NOT_ENERGY else 0.0
        inv.append(rec)

        if code in NOT_ENERGY:
            continue
        for y in (2021, 2022, 2023, 2024):
            m = float(v[y - 2021])
            for edition in ("BEN 2023", "BEN 2024"):
                if edition == "BEN 2023" and y == 2024:
                    continue
                kb = ben_value(b, edition, y, pairs) if pairs else None
                ref = None if kb is None else kb * PJ_PER_KBEP
                hist.append({
                    "code": code, "year": y, "edition": edition,
                    "balance_cells": "; ".join(f"{a} x {c}" for a, c in pairs) if pairs else "no balance cell",
                    "balance_kbep": "" if kb is None else round(kb, 1),
                    "balance_pj": "" if ref is None else round(ref, 4),
                    "model_pj": round(m, 4),
                    "diff_pj": "" if ref is None else round(m - ref, 4),
                    "diff_pct": "" if (ref is None or ref == 0) else round(100 * (m - ref) / ref, 2),
                    "match": "" if ref is None else ("yes" if within(m, ref) else "no"),
                    "role": "history check" if (edition == "BEN 2023" and y <= 2023) else (
                        "projected 2024 vs balance 2024" if y == 2024 else "later edition, information"),
                })
    pd.DataFrame(inv).to_csv(JOB / "demand_inventory.csv", index=False, lineterminator="\n")
    pd.DataFrame(hist).to_csv(JOB / "history_check.csv", index=False, lineterminator="\n")
    h = pd.DataFrame(hist)
    hc = h[h.role == "history check"]
    print("history check cells:", len(hc), "match:", (hc.match == "yes").sum(), "no:", (hc.match == "no").sum(),
          "no balance cell:", (hc.match == "").sum())
    print(hc[hc.match == "no"][["code", "year", "balance_pj", "model_pj", "diff_pj", "diff_pct"]].to_string())


if __name__ == "__main__":
    main()
