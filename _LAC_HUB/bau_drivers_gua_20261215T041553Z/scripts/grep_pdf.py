# Search a PDF page by page. Usage: grep_pdf.py file regex [context_chars]
import sys,re,fitz
sys.stdout.reconfigure(encoding='utf-8')
d=fitz.open(sys.argv[1]); rx=re.compile(sys.argv[2],re.I); c=int(sys.argv[3]) if len(sys.argv)>3 else 200
print(sys.argv[1],len(d),'pages',d.metadata.get('title'))
for n,p in enumerate(d,1):
    t=re.sub(r'\s+',' ',p.get_text())
    last=-c
    for m in rx.finditer(t):
        if m.start()-last<c: continue
        last=m.start(); print(f'[p{n}]',t[max(0,m.start()-c):m.end()+c])
