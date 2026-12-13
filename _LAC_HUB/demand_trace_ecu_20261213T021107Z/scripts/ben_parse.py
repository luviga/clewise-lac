"""Read the yearly balance matrices (chapter 7, kBEP) of Ecuador's Balance Energetico Nacional.

Writes ben_matrix.csv in the job folder: edition, year, pdf page, row label, column label, value (kBEP).
Rows are rebuilt from word positions; a number token is '-' (zero) or a Spanish-format decimal.
Usage: python -I ben_parse.py
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pdf_rows import page_rows  # noqa: E402

import fitz  # noqa: E402

JOB = HERE.parent
COLS = [
    "PETROLEO", "LIQUIDOS DE GAS NATURAL", "GAS NATURAL", "HIDROENERGIA", "EOLICA", "SOLAR", "LENA",
    "PRODUCTOS DE CANA", "OTRA BIOMASA", "OTRAS PRIMARIAS", "TOTAL PRIMARIA",
    "ELECTRICIDAD", "GAS LICUADO DE PETROLEO", "GASOLINA", "KEROSENE/JETFUEL", "DIESEL OIL", "FUEL OIL",
    "GAS DE REFINERIA", "OTROS PRODUCTOS DE PETROLEO Y GAS", "ETANOL", "BIODIESEL", "BIOGAS", "COQUE",
    "OTRAS FUENTES SECUNDARIAS", "NO ENERGETICOS", "TOTAL SECUNDARIA", "TOTAL",
]
# Sub-rows that repeat under two parents get the parent's name in front.
PARENTS = {"CENTRALES ELECTRICAS", "AUTOPRODUCTORES", "BUNKERS"}
SOURCES = [
    # edition, file (in downloads), {year: 1-based page}
    ("BEN 2023", "web/BEN_2023-cap_7.pdf", {2021: 10, 2022: 11, 2023: 12}),
    ("BEN 2024", "arch/BEN_2024_a.pdf", {2014: 128, 2018: 132, 2019: 133, 2020: 134, 2021: 135, 2022: 136, 2023: 137, 2024: 138}),
]
NUM = re.compile(r"^-?\d+(\.\d{3})*(,\d+)?$")
ACCENTS = str.maketrans("ÁÉÍÓÚÑáéíóúñ", "AEIOUNaeioun")


def to_float(tok):
    if tok == "-":
        return 0.0
    return float(tok.replace(".", "").replace(",", "."))


def parse_page(page):
    out = []
    parent = ""
    for _, text in page_rows(page):
        toks = text.split(" | ")
        nums = [t for t in toks if t == "-" or NUM.match(t)]
        words = [t for t in toks if not (t == "-" or NUM.match(t))]
        if len(nums) != len(COLS):
            continue
        label = " ".join(words).translate(ACCENTS).upper().replace(" ,", ",")
        label = label.replace("AGRO, PESCA, MINER.", "AGRO,PESCA,MINER.")
        if label in PARENTS:
            parent = label
        elif label.startswith(("TERMICAS", "HIDRAULICA", "EOLICA", "SOLAR", "BIOGAS", "BUNKERS ")):
            label = f"{parent} / {label}"
        else:
            parent = "" if label not in PARENTS else parent
        out.append((label, [to_float(t) for t in nums]))
    return out


def main():
    rows = []
    for edition, rel, pages in SOURCES:
        doc = fitz.open(JOB / "downloads" / rel)
        for year, p in pages.items():
            parsed = parse_page(doc[p - 1])
            labels = [r[0] for r in parsed]
            if "TRANSPORTE" not in labels or "CONSUMO FINAL" not in labels:
                raise SystemExit(f"{edition} {year}: page {p} did not parse")
            for label, vals in parsed:
                # check: total primary and total secondary add up
                prim = sum(vals[0:10]); sec = sum(vals[11:25])
                ok = abs(prim - vals[10]) <= 0.25 and abs(sec - vals[25]) <= 0.25 and abs(vals[10] + vals[25] - vals[26]) <= 0.25
                for c, v in zip(COLS, vals):
                    rows.append([edition, year, p, label, c, v, "yes" if ok else "no"])
    with open(JOB / "ben_matrix.csv", "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["edition", "year", "pdf_page", "row", "column", "kbep", "row_totals_add_up"])
        w.writerows(rows)
    bad = {(r[0], r[1], r[3]) for r in rows if r[6] == "no"}
    print(len(rows), "cells;", len(bad), "rows whose totals do not add up:")
    for b in sorted(bad):
        print("  ", b)


if __name__ == "__main__":
    main()
