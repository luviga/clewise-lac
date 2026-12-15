"""Render PDF pages to PNG tiles for reading by eye: render.py <pdf> <page1based> <zoom> <cols> <rows> <outprefix>."""
import sys
from pathlib import Path
import fitz

pdf, page, zoom, cols, rows, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
doc = fitz.open(pdf)
pg = doc[page - 1]
r = pg.rect
print("page size", r, "rotation", pg.rotation)
w, h = r.width / cols, r.height / rows
for i in range(rows):
    for j in range(cols):
        clip = fitz.Rect(r.x0 + j * w - 10 * (j > 0), r.y0 + i * h - 10 * (i > 0), r.x0 + (j + 1) * w, r.y0 + (i + 1) * h)
        pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
        p = Path("%s_r%d_c%d.png" % (out, i, j))
        pix.save(p)
        print(p.name, pix.width, pix.height)
