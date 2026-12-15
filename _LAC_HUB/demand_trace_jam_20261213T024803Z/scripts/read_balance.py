"""Read the MSETT National Energy Balance matrix (one page, kBOE) into a long CSV with PyMuPDF word coordinates.

Columns are found from the right edges of the 22 numbers of the 'Total Final Consumption' row; each number of
another row goes to the column whose right edge is nearest. Row labels are the text left of the first column.
Usage: read_balance.py <pdf> <year> ; writes work/balance_<year>.csv (row_label, column, value, printed).
Every value is then checked against the rendered page image by eye.
"""
import re
import sys
import csv
from pathlib import Path
import fitz

BASE = ["Coal", "Natural Gas", "Crude Oil", "Gasoline", "Diesel Oil", "Jet Kerosene", "Fuel Oil", "LPG"]
RE = ["Firewood", "Charcoal", "Bagasse", "Biogas"]
COLS_BY_YEAR = {
    "2020": BASE + ["Other Non-Energy", "Total Petroleum Products"] + RE + ["Hydro", "Wind", "Solar", "Geothermal", "Total RE", "Electricity", "Total", "Share"],
    "2021": BASE + ["Feed stock", "Other Non-Energy", "Total Petroleum Products"] + RE + ["Hydro", "Wind", "Solar", "Geothermal", "Total RE", "Electricity", "Total"],
    "2023": BASE + ["Petcoke", "Waste Oil", "Other Non-Energy", "Total Petroleum Products"] + RE + ["Hydro", "Wind", "Solar", "Total RE", "Electricity", "Heat", "Total"],
    "2024": BASE + ["Petcoke", "Waste Oil", "Other Non-Energy", "Total Petroleum Products"] + RE + ["Liquid Biofuels", "Hydro", "Wind", "Solar", "Total RE", "Electricity", "Heat", "Total"],
}
COLS_BY_YEAR["2022"] = COLS_BY_YEAR["2020"]
NUM = re.compile(r"^\(?-?[\d,]+(\.\d+)?\)?%?$")

pdf, year = sys.argv[1], sys.argv[2]
COLS = COLS_BY_YEAR[year]
job = Path(__file__).resolve().parents[1]
page = fitz.open(pdf)[0]
words = page.get_text("words")  # x0, y0, x1, y1, word, block, line, wordno


def val(s):
    neg = s.startswith("(")
    v = float(s.strip("()%").replace(",", ""))
    return -v if neg else v


# group words into lines by y centre
lines = {}
for w in words:
    yc = round((w[1] + w[3]) / 2 / 2.5)
    lines.setdefault(yc, []).append(w)
keys = sorted(lines)
# label lines: text words left of x of first numeric column; find TFC row
first_num_x = min(w[0] for w in words if NUM.match(w[4]) and w[0] > 150) - 5
rows = []
for k in keys:
    ws = sorted(lines[k], key=lambda w: w[0])
    label = " ".join(w[4] for w in ws if w[2] < first_num_x and not NUM.match(w[4]) or (w[2] < first_num_x and w[4][0].isdigit() and "." in w[4] and len(w[4]) <= 6))
    nums = [w for w in ws if NUM.match(w[4]) and w[0] >= first_num_x]
    rows.append((k, label.strip(), nums))
full = [r for r in rows if len(r[2]) == len(COLS)]
tfc = full or [r for r in rows if r[1].lower().startswith("total final consumption")]
if not tfc:
    sys.exit("no row with all columns")
print("edge row:", tfc[-1][1] or "(unlabelled line)")
edges = [w[2] for w in tfc[-1][2]]
print("TFC numbers", len(edges), [w[4] for w in tfc[-1][2]])
if len(edges) != len(COLS):
    print("WARNING column count", len(edges))
out = job / "work" / ("balance_%s.csv" % year)
with open(out, "w", newline="\n", encoding="utf-8") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(["year", "y", "row_label", "column", "value", "printed"])
    labelled = [(w[1] + w[3]) / 2 for w in words if False]
    lab = []
    for w in words:
        if w[2] < first_num_x:
            lab.append(((w[1] + w[3]) / 2, w))
    # label lines: group label words by y
    lab_lines = {}
    for yc, w in lab:
        lab_lines.setdefault(round(yc / 2.5), []).append(w)
    lab_list = [(sum((w[1] + w[3]) / 2 for w in ws) / len(ws), " ".join(w[4] for w in sorted(ws, key=lambda w: w[0]))) for ws in lab_lines.values()]
    lab_list = [l for l in lab_list if any(ch.isalpha() for ch in l[1])]
    for k, label, nums in rows:
        for w in nums:
            j = min(range(len(edges)), key=lambda i: abs(edges[i] - w[2]))
            if abs(edges[j] - w[2]) > 12:
                continue
            yc = (w[1] + w[3]) / 2
            best = min(lab_list, key=lambda l: abs(l[0] - yc))
            wr.writerow([year, round(yc, 1), best[1], COLS[j], val(w[4]), w[4]])
print("wrote", out.name)
