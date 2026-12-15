# Print the text of PDF pages. Usage: pages.py file page [page...]
import sys,fitz
sys.stdout.reconfigure(encoding='utf-8')
d=fitz.open(sys.argv[1])
for p in sys.argv[2:]: print(f'=== p{p}'); print(d[int(p)-1].get_text())
