"""Read the CNE balance exports (sieDO, Sistema de Informacion Energetica Nacional) for the Dominican Republic.

usage: python -X utf8 -I read_cne.py

Reads, in downloads/cne/siedo/ (ignored by Git, see sources.csv DR-CNE-SIEDO-*):
  Series de oferta y demanda 20260310190057525.xlsx   balance by year 2000-2022, TJ (export left as exported)
  Matriz de balance energetico 20260310185723394.xlsx  same balance as a matrix, TJ (the copy read was resaved
                                                       after export; compared cell by cell with the series)
  * - Consumo por sectores *.xlsx                       final consumption by sector and fuel 2000-2024, physical units
  Electrico - Perdidas de electricidad, Consumo propio  electricity technical losses and own use 2000-2024, GWh
  Hidrocarburos - Exportacion *.xlsx                    exports by month and year 2016-2024 (natural gas, 10^6 m3)
Writes in work/: cne_balance_long.csv (series, TJ), cne_matrix_vs_series.csv, cne_sector_long.csv (physical units).
"""
import csv
import glob
import os
import re

import openpyxl

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(JOB, "downloads", "cne", "siedo")
WORK = os.path.join(JOB, "work")
YEARS = range(2018, 2025)


def norm(s):
    s = str(s).strip().lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n"), ("ü", "u")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s)


def w(path, header, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def read_series():
    wb = openpyxl.load_workbook(glob.glob(os.path.join(SRC, "Series de oferta*.xlsx"))[0], read_only=True)
    ws = wb[wb.sheetnames[0]]
    out, year, cols = [], None, None
    for row in ws.iter_rows(values_only=True):
        if not row:
            continue
        a = row[0]
        if isinstance(a, str) and re.match(r"República Dominicana - \d{4}$", a.strip()):
            year, cols = int(a.strip()[-4:]), None
            continue
        if year is None:
            continue
        if a is None and cols is None and any(isinstance(v, str) for v in row[1:]):
            cols = [norm(v) if v else None for v in row]
            continue
        if isinstance(a, str) and cols and year in YEARS:
            for c, v in zip(cols[1:], row[1:]):
                if c and isinstance(v, (int, float)):
                    out.append([year, norm(a), c, v])
    return out


def read_matrix():
    wb = openpyxl.load_workbook(glob.glob(os.path.join(SRC, "Matriz de balance*.xlsx"))[0], read_only=True)
    out = []
    for name in wb.sheetnames:
        year = int(name[:4])
        if year not in YEARS:
            continue
        cols = None
        for row in wb[name].iter_rows(values_only=True):
            if not row:
                continue
            a = row[0]
            if a is None and cols is None and isinstance(row[1], str):
                cols = [norm(v) if v else None for v in row]
                continue
            if isinstance(a, str) and cols:
                for c, v in zip(cols[1:], row[1:]):
                    if c and isinstance(v, (int, float)):
                        out.append([year, norm(a), c, v])
    return out


def read_sectors():
    out = []
    for p in sorted(glob.glob(os.path.join(SRC, "* - Consumo por sectores *.xlsx"))):
        topic = os.path.basename(p).split(" - ")[0]
        wb = openpyxl.load_workbook(p, read_only=True)
        rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))
        for i, row in enumerate(rows):
            a = row[0] if row else None
            if not (isinstance(a, str) and a.startswith("República Dominicana - ")):
                continue
            parts = [x.strip() for x in a.split(" - ")]
            year, sector = int(parts[1]), parts[2]
            if year not in YEARS:
                continue
            hdr = rows[i + 1]
            for r in rows[i + 2:i + 4]:
                if r and isinstance(r[0], str) and r[0].startswith("Consumo final"):
                    for c, v in zip(hdr[2:], r[2:]):
                        if c and isinstance(v, (int, float)):
                            out.append([topic, year, norm(sector), norm(c), r[1], v, os.path.basename(p)])
                    break
    return out


def read_yearcols(pattern, label):
    """Files with one row per item and one column per year (losses, own use, exports)."""
    p = glob.glob(os.path.join(SRC, pattern))[0]
    topic = os.path.basename(p).split(" - ")[0]
    wb = openpyxl.load_workbook(p, read_only=True)
    out, years = [], None
    for r in wb[wb.sheetnames[0]].iter_rows(values_only=True):
        if not r:
            continue
        if years is None and any(str(v).strip() == "2018" for v in r if v is not None):
            years = [int(str(v).strip()) if v is not None and re.fullmatch(r"\d{4}", str(v).strip()) else None for v in r]
            continue
        if years and isinstance(r[0], str) and not r[0].startswith("Fuente"):
            unit = r[1] if isinstance(r[1], str) else ("10⁶ m³" if label == "exportacion" else "")
            for y, v in zip(years, r):
                if y in YEARS and isinstance(v, (int, float)):
                    out.append([topic, y, label, norm(r[0]), unit, v, os.path.basename(p)])
    return out


def main():
    s = read_series()
    m = read_matrix()
    w(os.path.join(WORK, "cne_balance_long.csv"), ["year", "row", "column", "tj"], s)
    sd = {(y, r, c): v for y, r, c, v in s}
    md = {(y, r, c): v for y, r, c, v in m}
    cmp_rows, same, diff, only_m = [], 0, 0, 0
    for k, v in sorted(md.items()):
        if k in sd:
            d = v - sd[k]
            if abs(d) <= 1e-6 * max(1.0, abs(v)):
                same += 1
            else:
                diff += 1
                cmp_rows.append(list(k) + [v, sd[k], d])
        else:
            only_m += 1
    w(os.path.join(WORK, "cne_matrix_vs_series.csv"), ["year", "row", "column", "matrix_tj", "series_tj", "difference_tj"], cmp_rows)
    sec = (read_sectors() + read_yearcols("Electrico - P*rdidas*.xlsx", "perdidas")
           + read_yearcols("Electrico - Consumo propio*.xlsx", "consumo propio")
           + read_yearcols("Hidrocarburos - Exportaci*.xlsx", "exportacion"))
    w(os.path.join(WORK, "cne_sector_long.csv"), ["topic", "year", "sector", "fuel", "unit", "value", "file"], sec)
    print("series values", len(s), "matrix values", len(m), "equal", same, "different", diff, "matrix only", only_m)
    print("sector values", len(sec))


if __name__ == "__main__":
    main()
