"""Read the Dominican Republic pages of the UNSD Energy Balances (terajoules) into work/unsd_dr_long.csv.

Editions used: 2019 (data 2018, 2019), 2021 (2020, 2021), 2022 (2021, 2022); file bcf.pdf of each edition,
pages printed 98 and 99. Values are read from the PDF words by row label and column position.
"""
import csv
import os
import re

import fitz

JOB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ["Primary coal and peat", "Coal and peat products", "Primary Oil", "Oil Products", "Natural Gas",
        "Biofuels and waste", "Nuclear", "Electricity", "Heat", "Total energy", "of which: renewables"]
EDITIONS = {2019: (2018, 2019), 2020: (2019, 2020), 2021: (2020, 2021), 2022: (2021, 2022)}
NUM = re.compile(r"^\*?-?\d+$|^\.\.$|^\*-\d+$")


def read_page(page):
    words = page.get_text("words")  # x0, y0, x1, y1, text, block, line, word
    year = None
    for w in words:
        if re.fullmatch(r"20\d\d", w[4]) and w[0] < 260:
            year = int(w[4])
    nums = [w for w in words if NUM.match(w[4]) and w[2] > 190 and w[1] > 105]
    labels = [w for w in words if w[0] < 185 and w[1] > 105 and not NUM.match(w[4])]
    # numbers are right aligned: cluster the right edges into the eleven columns
    centres = sorted({round(w[2]) for w in nums})
    clusters = []
    for c in centres:
        if clusters and c - clusters[-1][-1] <= 4:
            clusters[-1].append(c)
        else:
            clusters.append([c])
    xs = [sum(c) / len(c) for c in clusters]
    if len(xs) != len(COLS):
        raise SystemExit(f"column count {len(xs)} on page {page.number + 1}")
    rows = {}
    for w in labels:
        key = round(w[1])
        rows.setdefault(key, []).append(w)
    out = []
    for y, ws in sorted(rows.items()):
        label = " ".join(x[4] for x in sorted(ws, key=lambda a: a[0]))
        if label.isdigit() or label in ("Dominican Republic", "Terajoules"):
            continue
        vals = [w for w in nums if abs(w[1] - y) < 3]
        for w in vals:
            xc = w[2]
            col = min(range(len(xs)), key=lambda i: abs(xs[i] - xc))
            out.append((year, label, COLS[col], w[4]))
    return year, out


def main():
    res = []
    for ed in sorted(EDITIONS):
        path = os.path.join(JOB, "downloads", "unsd", f"UNSD_EB{ed}_bcf.pdf")
        doc = fitz.open(path)
        for i in range(doc.page_count):
            p = doc[i]
            if "Dominican Republic" not in p.get_text()[:120]:
                continue
            year, rows = read_page(p)
            printed = p.get_text().split()[0]
            for y, label, col, v in rows:
                val = "" if v == ".." else float(v.replace("*", ""))
                res.append([ed, f"bcf.pdf p.{printed}", y, label, col, v, val])
    with open(os.path.join(JOB, "work", "unsd_dr_long.csv"), "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["edition", "page", "year", "row", "column", "printed", "tj"])
        wr.writerows(res)
    print(len(res), "values")


if __name__ == "__main__":
    main()
