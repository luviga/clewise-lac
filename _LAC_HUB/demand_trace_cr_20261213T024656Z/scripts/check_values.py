"""Check that every value transcribed into the job's tables is printed on the cited PDF page.

usage: python -I check_values.py   (writes work/value_check.csv; exit code 1 if any value is missing)
"""
import csv
import os
import sys

import fitz

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(JOB, "downloads")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tables as bt  # noqa: E402

checks = []
for code, lst in bt.H.items():
    for (y, v, printed, src, loc) in lst:
        f = {"CR-BEN2022": "BEN_2022.pdf", "CR-CENCE2021": "cence/Informe__Anual_CENCE_2021.pdf",
             "CR-CENCE2022": "cence/Informe_Anual_DOCSE_2022.pdf", "CR-CENCE2023": "cence/Informe_Anual_2023.pdf",
             "CR-CENCE2024": "cence/Informe_Anual_2024.pdf"}[src]
        page = int(loc.split("PDF p.")[1].split()[0])
        for part in printed.replace(" TJ", "").replace(" MWh", "").split(" + "):
            if part != "0.00":
                checks.append((code, f, page, part))
for y in bt.PEG_SALES:
    for d in (bt.PEG_SALES, bt.PEG_TRANS, bt.PEG_GEN):
        checks.append((f"PEG table 6.2 {y}", "ice/CR_ICE_PEG_2024-2040.pdf", 77, f"{d[y]:,}".replace(",", " ")))
for y, g in bt.PEG_G_SALES.items():
    checks.append((f"PEG table 6.3 {y}", "ice/CR_ICE_PEG_2024-2040.pdf", 78, f"{g:.1f}%"))
checks.append(("PEG table 6.3 2023 generation", "ice/CR_ICE_PEG_2024-2040.pdf", 78, "3.6%"))
checks.append(("PEG long term", "ice/CR_ICE_PEG_2024-2040.pdf", 76, "2.3% en energía"))
checks.append(("PEG 2022 long term", "ice/PEG_2022-2040.pdf", 76, "1.6% en energía"))
for y, g in bt.BCCR.items():
    checks.append((f"BCCR {y}", "gdp/cp-bccr-026-2026-ipm-octubre-2026.pdf", 1, f"{g:.1f}".replace(".", ",") + "%"))
for y, (g, sid, page, printed) in bt.GDP_HIST.items():
    checks.append((f"BCCR GDP {y}", f"gdp/memoria-anual-{sid[-4:]}.pdf", page, printed))
for what, (g, sid, page, printed) in (("BCCR GDP 2024 earlier print", bt.GDP_2024_EARLIER), ("BCCR GDP average 2020-2024", bt.GDP_AVG_2020_2024)):
    checks.append((what, f"gdp/memoria-anual-{sid[-4:]}.pdf", page, printed))
checks.append(("BCCR GDP 2023 first print", "gdp/memoria-anual-2023.pdf", 21, "creció 5,1%"))
checks.append(("BCCR GDP 2021 print", "gdp/memoria-anual-2022.pdf", 37, "7,8%"))
for s in ("3 109.786", "4 228.113", "3 312.069"):
    checks.append(("BEN electricity GWh", "BEN_2022.pdf", 39, s))
for s in ("4,210.55", "2,075.77", "38,339.88", "2,786.35", "34,439.70", "21,305.96", "22,192.76", "1,446.56", "43.77",
          "5,496.53", "918.65", "3,708.65"):
    checks.append(("BEN matrix", "BEN_2022.pdf", 57, s))
checks.append(("CENCE 2021 ICE exports", "cence/Informe__Anual_CENCE_2021.pdf", None, "1 009 042 MWh"))

rows, bad = [], 0
docs = {}
for what, f, page, s in checks:
    d = docs.setdefault(f, fitz.open(os.path.join(DL, f)))
    if page is None:
        hits = [i + 1 for i, p in enumerate(d) if s in p.get_text()]
        ok = bool(hits)
        page = hits[0] if hits else ""
    else:
        ok = s in d[page - 1].get_text()
    bad += not ok
    rows.append([what, f, page, s, "found" if ok else "NOT FOUND"])
with open(os.path.join(JOB, "work", "value_check.csv"), "w", newline="\n", encoding="utf-8") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(["item", "file", "pdf_page", "printed", "result"])
    wr.writerows(rows)
print(len(rows), "values checked,", bad, "not found")
for r in rows:
    if r[-1] != "found":
        print(r)
sys.exit(1 if bad else 0)
