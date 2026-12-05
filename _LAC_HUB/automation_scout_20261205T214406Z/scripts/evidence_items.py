"""Turn an evidence table into checker items: one item per printed low, central and high value.

Usage: python -I evidence_items.py EVIDENCE_CSV SOURCES_CSV OUT_ITEMS_CSV
The page is the first 'page N' in the locator (PDF page index); HTML files are searched whole.
"""
import csv
import re
import sys


def main():
    ev = list(csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8-sig")))
    src = {r["id"]: r for r in csv.DictReader(open(sys.argv[2], newline="", encoding="utf-8-sig"))}
    out = []
    for i, r in enumerate(ev, start=1):
        s = src.get(r["source_id"])
        if s is None:
            print("no source", r["source_id"])
            continue
        pages = []
        for a, b in re.findall(r"page (\d+)(?: to (\d+))?", r["locator"]):
            pages += [str(x) for x in range(int(a), int(b or a) + 1)]
        page = ";".join(pages) if pages and s["file"].lower().endswith(".pdf") else ""
        for lvl in ("low", "central", "high"):
            v = r[lvl].strip()
            if v and re.search(r"\d", v):
                out.append({"id": f"{r.get('evidence_id') or i}:{lvl}", "file": s["file"], "page": page, "value": v})
    with open(sys.argv[3], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "file", "page", "value"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(len(out), "items")


if __name__ == "__main__":
    main()
