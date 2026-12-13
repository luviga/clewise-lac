"""Put the matrices read from the Honduras energy balances (work/ben<year>_matrix*.csv)
into one long table with plain row and fuel keys: work/ben_canon.csv.

usage: python -I ben_canon.py   (run from anywhere; paths are relative to the job folder)
"""
import csv
import glob
import os
import unicodedata

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plain(s):
    s = "" if s is None else str(s)
    return " ".join("".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").upper().split())


def row_key(label, seen):
    p = plain(label)
    if not p:
        return None
    if p.startswith("EXPORTACI"):
        return "EXP"
    if p.startswith("IMPORTACI"):
        return "IMP"
    if p in ("TRANSPORTE NO ESPECIFICADO", "ESPECIFICADO"):
        return "TRA_NE"
    if p.startswith("TRANSPORTE"):
        return "TRA"
    if p.startswith("CARRETERO"):
        return "ROAD"
    if p.startswith("AEREO"):
        return "AIR"
    if p.startswith("MARITIMO"):
        return "SEA"
    if p in ("INDUSTRIA NO ESPECIFICADA", "ESPECIFICADA"):
        return "IND_NE"
    if p in ("INDUSTRIAL", "IINDUSTRIAL", "INDUSTRIA"):
        return "IND"
    if p.startswith("MINAS"):
        return "MIN"
    if p.startswith("CONSTRUCCI"):
        return "CON"
    if p.startswith("RESIDENCIAL"):
        return "RES"
    if p.startswith("COMERCIAL") or p == "PUBLICOS":
        return "COM"
    if p.startswith("AGRO"):
        return "AGR"
    if p in ("AGRICULTURA Y SILVICULTURA", "SILVICULTURA"):
        return "AGR_AS"
    if p == "PESCA":
        return "AGR_P"
    if p.startswith("PERDIDAS") or p.startswith("TECNICAS"):
        return "LOSS"
    if p.startswith("CONSUMO PROPIO"):
        return "OWN"
    if p.startswith("CENTRALES") and "PP" not in seen:
        return "PP"
    if p.startswith("AUTO") and "AUTO" not in seen:
        return "AUTO"
    if p.startswith("CONSUMO FINAL") or p == "CCONSUMO FINAL":
        return "FINAL"
    if p.startswith("CONSUMO ENERG"):
        return "FINAL_EN"
    return None


def col_key(col, page_first_secondary):
    p = plain(col)
    if "CARB" in p and "VEGETAL" in p:
        return "CHA"
    if "ELECTRICIDAD" in p or (p == "COL0" and page_first_secondary):
        return "ELE"
    if "TOTAL" in p:
        return None
    if "GLP" in p:
        return "LPG"
    if "GASOLINA" in p:
        return "GSL"
    if "KEROSENE" in p:
        return "KER"
    if "FUEL OIL" in p:
        return "FOI"
    if "DIESEL" in p:
        return "DSL"
    if "COQ" in p:
        return "COK"
    if "NO ENERG" in p:
        return "NEN"
    if "LENA" in p:
        return "FIR"
    if "BAGAZO" in p:
        return "BAG"
    if "OTRA BIOMASA" in p or "VEGETALES" in p:
        return "OBM"
    if "MINERAL" in p:
        return "COA"
    return None


def main():
    files = sorted(glob.glob(os.path.join(JOB, "work", "ben20*_matrix*.csv")))
    out = []
    for f in files:
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        pages = sorted({r["pdf_page"] for r in rows})
        seen_by_page = {}
        order = []
        for r in rows:
            key = (r["pdf_page"], r["row"])
            if key not in order:
                order.append(key)
        keymap = {}
        for page in pages:
            seen = set()
            for (pg, lab) in order:
                if pg != page:
                    continue
                k = row_key(lab, seen)
                if k:
                    seen.add(k)
                keymap[(pg, lab)] = k
        for r in rows:
            rk = keymap.get((r["pdf_page"], r["row"]))
            second = len(pages) > 1 and r["pdf_page"] == pages[-1]
            ck = col_key(r["column"], second)
            if rk and ck:
                out.append([r["year"], r["pdf_page"], rk, ck, r["row"], r["column"], r["value_printed"], r["value"], os.path.basename(f)])
    with open(os.path.join(JOB, "work", "ben_canon.csv"), "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["year", "pdf_page", "row_key", "fuel_key", "row_printed", "column_printed", "value_printed", "kbep", "read_file"])
        w.writerows(out)
    print(len(out), "cells")


if __name__ == "__main__":
    main()
