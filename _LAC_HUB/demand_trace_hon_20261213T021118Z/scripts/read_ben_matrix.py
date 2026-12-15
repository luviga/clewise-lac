"""Rebuild the printed matrix of a Honduras national energy balance (BEN) from the
word coordinates of its PDF pages, and write it as a long table.

usage: python -I read_ben_matrix.py <pdf> <year> <page> [<page> ...] <out_csv>

The table is anchored on its first row label (PRODUCCION). On rotated pages one
printed row shares one x coordinate; on upright pages one y coordinate. Columns
are found by clustering the numbers along the other axis (left end, right end or
centre, whichever gives the tightest columns). Header words above the anchor row
are assigned to the column whose number band holds the header word's centre.
Values are kept as printed plus a parsed number, in the unit of the document
(kBEP). The result is checked by hand against the rendered page; it is a reading
aid, not a source.
"""
import csv
import re
import sys
import unicodedata

import fitz

NUM = re.compile(r"^-?\(?\d[\d,]*(\.\d+)?\)?$")


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").upper()


def cluster(values, tol):
    values = sorted(values)
    groups = []
    for v in values:
        if groups and v - groups[-1][-1] <= tol:
            groups[-1].append(v)
        else:
            groups.append([v])
    return groups


def read_page(page):
    words = page.get_text("words")
    anc = [w for w in words if plain(w[4]).startswith("PRODUCCI")]
    if not anc:
        return []
    anc = anc[0]
    vertical = (anc[3] - anc[1]) > (anc[2] - anc[0])
    if vertical:
        nxt = [w for w in words if plain(w[4]).startswith(("IMPORTACI", "OFERTA", "EXPORTACI")) and abs(w[1] - anc[1]) < 15]
        sx = 1 if (nxt and min(nxt, key=lambda w: abs(w[0] - anc[0]))[0] > anc[0]) else -1
        same = [w for w in words if abs(w[0] - anc[0]) < 1 and NUM.match(w[4])]
        sy = 1 if (not same or same[0][1] > anc[1]) else -1
        rowkey = lambda w: sx * w[0]
        a0 = (lambda w: w[1]) if sy > 0 else (lambda w: -w[3])
        a1 = (lambda w: w[3]) if sy > 0 else (lambda w: -w[1])
    else:
        rowkey = lambda w: w[1]
        a0 = lambda w: w[0]
        a1 = lambda w: w[2]
    r0 = rowkey(anc)
    # last row: a label word that starts at the label column, below the anchor, before a gap of > 40 points
    lab = sorted(rowkey(w) for w in words if abs(a0(w) - a0(anc)) < 12 and rowkey(w) >= r0 - 1 and not NUM.match(w[4]))
    row_end = r0
    for k in lab:
        if k - row_end > 40:
            break
        row_end = k
    cand = [w for w in words if r0 - 1 <= rowkey(w) <= row_end + 2 and a0(w) > a1(anc)]
    nums_all = [w for w in cand if NUM.match(w[4])]
    first_num = min(a0(w) for w in nums_all)
    # drop numbers far to the right of the table (page numbers): keep the dense band
    nums = nums_all
    best = None
    for name, f in (("right", a1), ("left", a0), ("centre", lambda w: (a0(w) + a1(w)) / 2)):
        g = cluster([f(w) for w in nums], 6)
        if best is None or len(g) < len(best[1]):
            best = (f, g)
    f, groups = best
    centres = [sum(g) / len(g) for g in groups]
    spans = []
    for g in groups:
        ws = [w for w in nums if min(g) - 0.01 <= f(w) <= max(g) + 0.01]
        spans.append((min(a0(w) for w in ws), max(a1(w) for w in ws)))
    hdr = [w for w in words if r0 - 45 <= rowkey(w) < r0 - 1 and a0(w) >= first_num - 30 and a0(w) <= spans[-1][1] + 30 and not NUM.match(w[4])]
    names = {i: [] for i in range(len(groups))}
    for w in sorted(hdr, key=lambda w: (rowkey(w), a0(w))):
        c = (a0(w) + a1(w)) / 2
        inside = [i for i, s in enumerate(spans) if s[0] - 3 <= c <= s[1] + 3]
        i = inside[0] if inside else min(range(len(spans)), key=lambda i: abs((spans[i][0] + spans[i][1]) / 2 - c))
        names[i].append(w[4])
    colnames = [" ".join(names[i]) if names[i] else f"col{i}" for i in range(len(groups))]
    rows = cluster([rowkey(w) for w in cand] + [rowkey(w) for w in words if abs(a0(w) - a0(anc)) < 200 and r0 - 1 <= rowkey(w) <= row_end + 2], 3)
    out = []
    for g in rows:
        lo, hi = min(g), max(g)
        rw = [w for w in words if lo - 0.01 <= rowkey(w) <= hi + 0.01]
        label = " ".join(w[4] for w in sorted(rw, key=a0) if not NUM.match(w[4]) and a0(anc) - 3 <= a0(w) < first_num)
        for w in rw:
            if w in nums:
                ci = min(range(len(groups)), key=lambda i: abs(centres[i] - f(w)))
                out.append((label, colnames[ci], w[4]))
    return out


def main():
    pdf, year = sys.argv[1], sys.argv[2]
    pages = [int(p) for p in sys.argv[3:-1]]
    out_csv = sys.argv[-1]
    doc = fitz.open(pdf)
    with open(out_csv, "w", newline="\n", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["year", "pdf_page", "row", "column", "value_printed", "value"])
        for p in pages:
            for label, col, val in read_page(doc[p - 1]):
                v = float(val.replace(",", "").replace("(", "-").replace(")", ""))
                wr.writerow([year, p, label, col, val, v])


if __name__ == "__main__":
    main()
