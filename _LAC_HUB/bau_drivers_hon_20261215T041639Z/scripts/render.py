"""Render PDF pages to PNG: render.py file.pdf out_prefix dpi page [page ...]"""
import sys,pymupdf
d=pymupdf.open(sys.argv[1])
for p in sys.argv[4:]:
    d[int(p)-1].get_pixmap(dpi=int(sys.argv[3])).save(f'{sys.argv[2]}_p{p}.png')
