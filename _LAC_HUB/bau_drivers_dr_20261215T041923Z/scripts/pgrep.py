"""Search text files and print PDF page, line and match. usage: pgrep.py regex file..."""
import sys,re
sys.stdout.reconfigure(encoding="utf-8")
rx=re.compile(sys.argv[1],re.I)
for f in sys.argv[2:]:
    p=0
    for l in open(f,encoding='utf-8'):
        m=re.match(r'=====PDF p\.(\d+)',l)
        if m: p=m[1]; continue
        if rx.search(l): print(f'{f.split("/")[-1][:-4]} p.{p}: {l.strip()[:230]}')
