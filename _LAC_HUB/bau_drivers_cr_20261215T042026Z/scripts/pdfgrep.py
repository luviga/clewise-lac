# Usage: pdfgrep.py file.pdf regex [context]   prints the matching lines with PDF page numbers
import pymupdf,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=pymupdf.open(sys.argv[1]);r=re.compile(sys.argv[2],re.I);c=int(sys.argv[3]) if len(sys.argv)>3 else 0
print(sys.argv[1],len(d),'pages')
for n,p in enumerate(d,1):
    L=[x for x in p.get_text(sort=True).split('\n') if x.strip()]
    for i,l in enumerate(L):
        if r.search(l): print(f'p{n}:',' | '.join(re.sub(r'\s+',' ',x) for x in L[max(0,i-c):i+c+1])[:500])
