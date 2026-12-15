"""Total population of Honduras (1 July) from INE Tomo 9, Proyecciones de poblacion 2013-2050.

usage: python -I read_ine_population.py

Annual tables 2013-2030 start at PDF page 26 (one year every four pages); five-year
tables 2030-2050 start at PDF page 248. On each first page the year is printed as
the year and a table whose total equals men plus women. Writes work/ine_population.csv.
"""
import csv
import os
import re

import fitz

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(JOB, "downloads", "INE_Tomo-9-Proyecciones-poblacion-2013-2050.pdf")


def total_on(page, year):
    """Total = men + women: the first two numbers above 3 million on the page. Where the
    printed total is also in the text layer it must equal their sum (on PDF page 50 the
    text layer splits it in two)."""
    t = page.get_text()
    if str(year) not in t:
        raise SystemExit(f"year {year} not printed on PDF page {page.number + 1}")
    big = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+", t) if int(x.replace(",", "")) > 3_000_000]
    if len(big) >= 3 and big[0] > 8_000_000:
        assert big[0] == big[1] + big[2], (year, big[:3])
        return big[0]
    return big[0] + big[1]


def main():
    d = fitz.open(PDF)
    pages = [(y, 26 + 4 * (y - 2013)) for y in range(2013, 2031)] + [(y, 248 + 4 * (y - 2030) // 5) for y in range(2035, 2051, 5)]  # the 2030 five-year page has no total in its text layer; the annual 2030 page is used
    out = []
    for y, p in pages:
        out.append([y, total_on(d[p - 1], y), p])
    with open(os.path.join(JOB, "work", "ine_population.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["year", "population_1_july", "pdf_page"])
        w.writerows(out)
    for r in out:
        print(*r)


if __name__ == "__main__":
    main()
