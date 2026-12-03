"""Step 4 of LAC_STAGE4_FIX: inputs/scenarios/dry_hydro_factors.csv from Ember yearly electricity data, with mid-year
capacity (decision of 2 December 2026).

For each country and year 2001-2024 with hydro generation (TWh) and hydro capacity (GW) of the year and of the year
before (the year 2000 gives only the earlier capacity):
    capacity factor = generation / (mean of the capacity of the year and of the year before x 8,760 hours)
factor = lowest capacity factor / mean capacity factor over the same years. Fewer than 10 years: flagged.
Usage: python -I build_dry_hydro.py <Ember csv>
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import pandas as pd

ISO = {"CostaRica": "CRI", "DominicanRepublic": "DOM", "Ecuador": "ECU", "Guatemala": "GTM", "Honduras": "HND",
       "Jamaica": "JAM"}
FIRST, LAST, HOURS, MIN_YEARS = 2001, 2024, 8760.0, 10


def main():
    d = pd.read_csv(sys.argv[1])
    h = d[(d["Electricity source"] == "Hydro") & (d["Year"].between(FIRST - 1, LAST))]
    rows, detail = [], []
    for country, iso in ISO.items():
        x = h[h["ISO 3 code"] == iso].dropna(subset=["Generation (TWh)", "Capacity (GW)"])
        x = x[x["Capacity (GW)"] > 0]
        cap = {int(r["Year"]): float(r["Capacity (GW)"]) for _, r in x.iterrows()}
        gen = {int(r["Year"]): float(r["Generation (TWh)"]) for _, r in x.iterrows()}
        cf, mid = {}, {}
        for y in range(FIRST, LAST + 1):
            if y in gen and y in cap and y - 1 in cap:
                mid[y] = (cap[y] + cap[y - 1]) / 2.0
                cf[y] = gen[y] * 1000.0 / (mid[y] * HOURS)
        for y in sorted(cf):
            detail.append(dict(country=country, iso3=iso, year=y, generation_twh=gen[y], capacity_gw=cap[y],
                               capacity_previous_year_gw=cap[y - 1], mid_year_capacity_gw=round(mid[y], 6),
                               capacity_factor=round(cf[y], 6)))
        ys = sorted(cf)
        mean = sum(cf.values()) / len(cf)
        low_year = min(ys, key=lambda y: cf[y])
        low = cf[low_year]
        rows.append(dict(country=country, dataset="Ember yearly electricity data; capacity factor on mid-year capacity "
                         "(mean of the capacity of the year and of the year before)",
                         years_used=f"{ys[0]}-{ys[-1]}" if len(ys) == ys[-1] - ys[0] + 1 else "|".join(map(str, ys)),
                         number_of_years=len(ys), mean_capacity_factor=round(mean, 6),
                         lowest_capacity_factor=round(low, 6), lowest_year=low_year, factor=round(low / mean, 4),
                         flag="fewer than 10 years" if len(ys) < MIN_YEARS else "", source_id="EMBER-YEARLY-2025"))
    out = M.ROOT / "inputs" / "scenarios" / "dry_hydro_factors.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(M.JOB / "dry_hydro_capacity_factors.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(detail[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(detail)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
