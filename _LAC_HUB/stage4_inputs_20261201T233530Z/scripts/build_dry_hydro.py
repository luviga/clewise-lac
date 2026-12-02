"""Step 10.1-10.2: inputs/scenarios/dry_hydro_factors.csv from Ember yearly electricity data (one public dataset).

For each country and year 2000-2024 with both hydro generation (TWh) and hydro capacity (GW):
    capacity factor = generation / (capacity x 8,760 hours)   (TWh / (GW x h) x 1,000)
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
FIRST, LAST, HOURS, MIN_YEARS = 2000, 2024, 8760.0, 10


def main():
    d = pd.read_csv(sys.argv[1])
    h = d[(d["Electricity source"] == "Hydro") & (d["Year"].between(FIRST, LAST))]
    rows, detail = [], []
    for country, iso in ISO.items():
        x = h[h["ISO 3 code"] == iso].dropna(subset=["Generation (TWh)", "Capacity (GW)"])
        x = x[x["Capacity (GW)"] > 0]
        cf = {int(r["Year"]): float(r["Generation (TWh)"]) * 1000.0 / (float(r["Capacity (GW)"]) * HOURS)
              for _, r in x.iterrows()}
        for y in sorted(cf):
            g = x[x["Year"] == y].iloc[0]
            detail.append(dict(country=country, iso3=iso, year=y, generation_twh=g["Generation (TWh)"],
                               capacity_gw=g["Capacity (GW)"], capacity_factor=round(cf[y], 6)))
        ys = sorted(cf)
        mean = sum(cf.values()) / len(cf)
        low_year = min(ys, key=lambda y: cf[y])
        low = cf[low_year]
        rows.append(dict(country=country, dataset="Ember yearly electricity data (release_generation_yearly_global.csv)",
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
