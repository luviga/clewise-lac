"""Step B3 helper: print the text around chosen evidence values on their cited pages, for reading.

Usage: python -I spot_context.py E001 E014 ...   (prints to the console only; nothing is stored)
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_values as cv  # noqa: E402

JOB = Path(__file__).resolve().parent.parent


def main():
    ev = {r["evidence_id"]: r for r in csv.DictReader(open(JOB / "evidence.csv", encoding="utf-8"))}
    src = {r["id"]: r for r in csv.DictReader(open(JOB / "sources.csv", encoding="utf-8"))}
    for eid in sys.argv[1:]:
        r = ev[eid]
        s = src[r["source_id"]]
        pg = cv.pages(s["file"])
        m = re.search(r"page (\d+)", r["locator"])
        i = int(m.group(1)) if (m and s["file"].endswith(".pdf")) else 1
        text = cv.norm(pg[i - 1] if i <= len(pg) else "")
        v = r["central"] or r["low"] or r["high"]
        print(f"=== {eid} {r['source_id']} {r['locator']} | {r['quantity']} | {r['low']}/{r['central']}/{r['high']} {r['unit']} | {r['geography']} {r['target_year']} {r['scenario']}")
        hits = 0
        for f in cv.forms(v):
            for mm in re.finditer(r"(?<![\d.,])" + re.escape(f) + r"(?![\d])", text):
                print("   ...", text[max(0, mm.start() - 160):mm.end() + 120].encode("ascii", "replace").decode(), "...")
                hits += 1
                if hits >= 2:
                    break
            if hits >= 2:
                break
        if not hits:
            print("   value not found on the page")


if __name__ == "__main__":
    main()
