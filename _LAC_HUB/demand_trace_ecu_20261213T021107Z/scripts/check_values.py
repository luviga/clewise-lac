"""Gate 3 helper: every official value hard-coded in basis.py is searched on its cited PDF page.

A value counts as found when its Spanish print form (thousands '.', decimals ',') or its plain form appears in
the page text. Writes value_check.csv. Usage: python -I check_values.py
"""
import csv
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import basis  # noqa: E402

JOB = HERE.parent
DL = JOB / "downloads"


def forms(v):
    out = set()
    if isinstance(v, int) or float(v).is_integer():
        n = int(v)
        out.add(f"{n:,}".replace(",", "."))
        out.add(str(n))
    else:
        for d in (1, 2, 3, 4):
            s = f"{v:.{d}f}"
            if float(s) == float(v):
                ip, fp = s.split(".")
                ip = f"{int(ip):,}".replace(",", ".")
                out.add(f"{ip},{fp}")
                out.add(s)
                if d == 1:
                    s2 = f"{v:.2f}"
                    ip2, fp2 = s2.split(".")
                    out.add(f"{int(ip2):,}".replace(",", ".") + "," + fp2)
                break
    return out


def page_text(pdf, pages):
    d = fitz.open(DL / pdf)
    return " ".join(d[p - 1].get_text() for p in pages)


CHECKS = []


def add(source_id, pdf, pages, label, values):
    txt = page_text(pdf, pages)
    for k, v in values.items():
        if v is None:
            continue
        found = any(f in txt for f in forms(v))
        CHECKS.append([source_id, pdf, ";".join(map(str, pages)), f"{label} {k}", v, "found" if found else "NOT FOUND"])


def main():
    add("ECU-S07", "arch/BCE_IPM_Ecuador.pdf", [32], "crude exports Mbbl", basis.BCE_CRUDE_EXPORT_PROJ)
    add("ECU-S07", "arch/BCE_IPM_Ecuador.pdf", [46], "real GDP", basis.BCE_GDP)
    add("ECU-S07", "arch/BCE_IPM_Ecuador.pdf", [46, 47], "GDP growth", basis.BCE_GDP_GROWTH)
    add("ECU-S01", "arch/BEN_2024_a.pdf", [119], "GDP", basis.BEN_GDP)
    add("ECU-S01", "arch/BEN_2024_a.pdf", [158], "factor", {"crude kBEP per kBBL": basis.KBEP_PER_KBBL_CRUDE, "electricity BEP per MWh": 0.6196})
    add("ECU-S06", "arch/ARCONEL_Estadistica_2024.pdf", [90], "transmission loss pct", basis.ARCONEL_TRANS)
    add("ECU-S06", "arch/ARCONEL_Estadistica_2024.pdf", [132], "distribution loss pct", basis.ARCONEL_DIST)
    add("ECU-S05", "arch/ECU_PME_2023-2032.pdf", [52], "distribution loss target", basis.PME_DIST_TARGET)
    add("ECU-S05", "arch/ECU_PME_2023-2032.pdf", [114, 115, 116], "electricity growth", basis.PME_ELEC_RATE)
    for act, vals in basis.BEN_EMIS.items():
        add("ECU-S01", "arch/BEN_2024_a.pdf", [142], f"emissions {act}", vals)
    add("ECU-S03", "web/BEN_2023-cap_8.pdf", [3], "emissions total", {2021: 38731})
    import openpyxl
    wb = openpyxl.load_workbook(DL / "web" / "INEC_Tabulados_Estimacion_Proyeccion_v2.xlsx", read_only=True, data_only=True)
    rows = list(wb["1.1"].iter_rows(values_only=True))
    yr, kind = rows[13], rows[14]
    cols, cur = {}, None
    for j, c in enumerate(yr):
        if isinstance(c, int):
            cur = c
        if cur and kind[j] == "Total":
            cols[cur] = j
    tot = [r for r in rows if isinstance(r[1], str) and r[1].strip() == "Total Nacional"][0]
    for y, v in basis.INEC_POP.items():
        CHECKS.append(["ECU-S09", "web/INEC_Tabulados_Estimacion_Proyeccion_v2.xlsx", "sheet 1.1 row Total Nacional",
                       f"population {y}", v, "found" if tot[cols[y]] == v else "NOT FOUND"])
    with open(JOB / "value_check.csv", "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_id", "file", "pdf_pages", "value", "printed_value", "result"])
        w.writerows(CHECKS)
    bad = [c for c in CHECKS if c[-1] != "found"]
    print(len(CHECKS), "values checked;", len(bad), "not found")
    for c in bad:
        print("  ", c)


if __name__ == "__main__":
    main()
