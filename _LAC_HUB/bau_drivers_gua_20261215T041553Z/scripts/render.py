# Render PDF pages to PNG for reading by eye. Usage: render.py file out_prefix dpi page [page...]
import sys,fitz
d=fitz.open(sys.argv[1])
for p in sys.argv[4:]:
    d[int(p)-1].get_pixmap(dpi=int(sys.argv[3])).save(f'{sys.argv[2]}_p{p}.png')
