# Usage: pdfpage.py file.pdf page [page ...]   prints the text of PDF pages
import pymupdf,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=pymupdf.open(sys.argv[1])
for n in sys.argv[2:]:
    print('=====',n)
    print('\n'.join(re.sub(r' {3,}','   ',x) for x in d[int(n)-1].get_text(sort=True).split('\n') if x.strip()))
