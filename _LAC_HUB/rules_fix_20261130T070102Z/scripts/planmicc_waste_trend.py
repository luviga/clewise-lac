"""Step 5.1 (D4): W_trend, the 2050 waste emission of PLANMICC's trend scenario (Escenario Tendencial), read three
times from Figura 35 (PDF page 142, printed page 138), where the trend line carries no printed value at 2050.

The figure is a vector drawing: the grey polyline is the trend scenario, the orange one the CC 2070 scenario; both
start at the 2018 inventory. The value at 2050 is read at the x of 2050 (the 2018 to 2070 span of the lines is 52
years) and converted with three calibrations:
  1. anchor 2018 = 2,541 Gg CO2e (Linea Base 2018, Figura 36, p.143) and the axis spacing (2,000 Gg CO2e between
     the tick labels 2.000, 4.000, 6.000 and 8.000);
  2. anchors 2018 = 2,541 and the trend value printed at 2070 (7.200);
  3. anchors 2018 = 2,541 and the CC 2070 target of Fase III (3,650 Gg CO2e, Figura 36, p.143) on the CC line.
Usage: py -I planmicc_waste_trend.py <PLANMICC pdf>   (prints the readings as CSV rows)"""
import csv
import sys

import fitz

PDF = sys.argv[1]
page = fitz.open(PDF)[141]
words = page.get_text('words')
ticks = {}
for w in words:
    if w[4] in ('2.000', '4.000', '6.000', '8.000') and w[0] < 150:
        ticks[int(w[4].replace('.', ''))] = (w[1] + w[3]) / 2
lines = {}
for g in page.get_drawings():
    c = g.get('color')
    if c and len(g['items']) >= 10 and g['rect'].y0 < 420:
        pts = [(q.x, q.y) for it in g['items'] for q in it[1:] if isinstance(q, fitz.Point)]
        lines['trend' if c[2] > 0.5 else 'cc'] = sorted(set(pts))


def y_at(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError(x)


tr, cc = lines['trend'], lines['cc']
x18, x70 = tr[0][0], tr[-1][0]
x50 = x18 + (x70 - x18) * (2050 - 2018) / (2070 - 2018)
y18, y50, y70, yc70 = tr[0][1], y_at(tr, x50), tr[-1][1], cc[-1][1]
gg_per_pt = 2000 / ((ticks[2000] - ticks[8000]) / 3)
base = 2541.0
reads = [
    ('axis spacing', base + (y18 - y50) * gg_per_pt, f'{gg_per_pt:.3f} Gg CO2e per point from the tick labels'),
    ('trend 2070 label 7.200', base + (y18 - y50) * (7200 - base) / (y18 - y70), 'scale from 2,541 (2018) to 7,200 (2070) on the trend line'),
    ('CC 2070 target 3,650', base + (y18 - y50) * (3650 - base) / (y18 - yc70), 'scale from 2,541 (2018) to 3,650 (2070) on the CC line'),
]
w = csv.writer(sys.stdout, lineterminator='\n')
w.writerow(['reading', 'calibration', 'w_trend_2050_gg_co2e', 'detail'])
for i, (cal, v, det) in enumerate(reads, 1):
    w.writerow([i, cal, round(v, 1), f'{det}; trend line y at 2050 = {y50:.2f}, at 2018 = {y18:.2f} (points)'])
