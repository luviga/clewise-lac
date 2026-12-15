# Print the words of the Guatemala balance pages laid out in rows and columns. Usage: unsd.py file page
import sys,fitz
sys.stdout.reconfigure(encoding='utf-8')
d=fitz.open(sys.argv[1])
for p in sys.argv[2:]:
    pg=d[int(p)-1]; print('===',p,pg.rect,pg.rotation)
    rows={}
    for w in pg.get_text('words'): rows.setdefault(round(w[1]/3),[]).append((w[0],w[4]))
    for k in sorted(rows): print(k*3,' | '.join(t for x,t in sorted(rows[k])))
