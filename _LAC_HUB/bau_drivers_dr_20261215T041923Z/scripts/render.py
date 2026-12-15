"""Render PDF pages to PNG for reading. usage: render.py pdf zoom page..."""
import sys,pymupdf,os
d=pymupdf.open(sys.argv[1]); z=float(sys.argv[2]); b=os.path.basename(sys.argv[1])[:-4]
for p in sys.argv[3:]:
    d[int(p)-1].get_pixmap(matrix=pymupdf.Matrix(z,z)).save(f'downloads/img/{b}_p{p}.png')
