"""Gates 2 to 4 of the brief and a page check of every printed value the tables cite.

usage: python -I gates.py
"""
import csv
import os
import re
import sys

import fitz
import openpyxl

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tables as bt  # noqa: E402

DL = os.path.join(JOB, "downloads")
FORBIDDEN = ("readthedocs", "github.com", "_LAC_HUB", "xlsx'", "A-O_", "B1_", "A2_")


def page_text(path, pno):
    return fitz.open(path)[pno - 1].get_text()


def has(text, value):
    s = f"{value:,.2f}" if isinstance(value, float) else str(value)
    forms = {s, s.replace(",", ""), f"{value:.2f}" if isinstance(value, float) else s}
    if isinstance(value, float):
        forms.add(f"{value:.1f}")
        forms.add(f"{value:,.1f}")
    t = text.replace(" ", " ")
    return any(f in t for f in forms)


def main():
    rows = list(csv.DictReader(open(os.path.join(JOB, "demand_basis.csv"), encoding="utf-8")))
    classes = {}
    for r in rows:
        classes[r["projection_class"]] = classes.get(r["projection_class"], 0) + 1
    allowed = {"sourced", "method recoverable", "unexplained"}
    g2 = len(rows) == 54 and all(r["projection_class"] in allowed for r in rows) and sum(classes.values()) == len(rows)
    print("gate 2:", "PASS" if g2 else "FAIL", len(rows), "rows", classes)

    src = {r["source_id"]: r for r in csv.DictReader(open(os.path.join(JOB, "sources.csv"), encoding="utf-8"))}
    used = set()
    for fn in ("demand_basis.csv", "loss_basis.csv", "gdp_basis.csv", "recalculation_candidates.csv", "hydrocarbon_chain.csv"):
        for r in csv.DictReader(open(os.path.join(JOB, fn), encoding="utf-8")):
            for k in ("history_source_ids", "projection_source_ids", "source_ids", "source_id", "source"):
                for s in (r.get(k) or "").split(";"):
                    s = s.strip()
                    if re.fullmatch(r"(DR|UNSD)-[A-Z0-9-]+", s):
                        used.add(s)
    missing = sorted(used - set(src))
    nofile = [s for s, r in src.items() if not os.path.exists(os.path.join(DL, r["download_file"]))]
    manual = list(csv.DictReader(open(os.path.join(JOB, "manual_downloads.csv"), encoding="utf-8")))
    g3 = not missing and not nofile and all(r["url"] and r["pages_or_tables_used"] for r in src.values())
    print("gate 3:", "PASS" if g3 else "FAIL", "ids used", len(used), "missing", missing, "not downloaded", nofile,
          "manual downloads", len(manual))

    bad = [s for s, r in src.items() if any(f in (r["url"] + r["download_file"]) for f in FORBIDDEN)]
    print("gate 4:", "PASS" if not bad else "FAIL", "internal or CLG sources:", bad)

    # ---- page check of printed values
    checks, fails = 0, []
    pen = os.path.join(DL, "pen", "DR_CNE_PEN2022-2036.pdf")
    pages = {"Tabla 77": 227, "Tabla 83": 230, "Tabla 117": 244, "Tabla 161": 263}
    for code, (tab, line, vals) in bt.PEN.items():
        t = page_text(pen, pages[tab])
        comp = [vals] if code != "E5INDBIM" else [(32.53, 37.91, 47.48, 56.95), (117.38, 140.15, 175.95, 209.80)]
        for vv in comp:
            for v in vv:
                checks += 1
                if not has(t, float(v)) and not has(t, str(v)):
                    fails.append(f"PEN {tab} {code} {v}")
    for v, p in [(x, 263) for x in bt.PEN_ROAD] + [(x, 262) for x in bt.PEN_AVTUR]:
        checks += 1
        if not has(page_text(pen, p), float(v)):
            fails.append(f"PEN p.{p} {v}")
    for v, p in (("3.41 %", 225), ("27%", 178), ("36%", 178), ("68%", 186), ("69%", 186), ("67%", 186), ("27%", 89), ("16%", 89), ("21%", 89), ("6%", 89)):
        checks += 1
        if v not in page_text(pen, p):
            fails.append(f"PEN p.{p} {v}")
    oc = page_text(os.path.join(DL, "oc", "DR_OC_Memoria_Anual_2024.pdf"), 133)
    for y, v in bt.OC_TRANS.items():
        checks += 1
        if f"{v:.2f}%" not in oc:
            fails.append(f"OC Tabla 38 {y} {v}")
    mf = page_text(os.path.join(DL, "hacienda", "MFMP-2026-2030-Abril-2026-vf.pdf"), 46)
    for v in ("2.12", "3.75", "5.00"):
        checks += 1
        if v not in mf:
            fails.append(f"MFMP {v}")
    wb = openpyxl.load_workbook(os.path.join(DL, "bcrd", "pib_origen_2018.xlsx"), data_only=True)
    ws = wb["PIBK_Trim_Acum"]
    found = {}
    for row in ws.iter_rows(values_only=True):
        lab = str(row[0]).strip() if row[0] else ""
        if lab in ("Producto Interno Bruto", "Transporte y Almacenamiento"):
            nums = [round(x, 2) for x in row[1:] if isinstance(x, (int, float))]
            found.setdefault(lab, []).append(nums)
    for lab, ref in (("Producto Interno Bruto", bt.BCRD_GDP), ("Transporte y Almacenamiento", bt.BCRD_TRANSPORT)):
        for y, v in ref.items():
            checks += 1
            if not any(v in n for n in found.get(lab, [])):
                fails.append(f"BCRD {lab} {y} {v}")
    met = open(os.path.join(DL, "web", "sien_metodologia.html"), encoding="utf-8", errors="replace").read()
    met = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", met))
    checks += 1
    if "No Técnicas corresponden a la energía no facturada" not in met or "Residencial, Comercial e Industria" not in met:
        fails.append("SIEN methodology statement")
    print("value page check:", checks, "values,", len(fails), "not found", fails)


if __name__ == "__main__":
    main()
