import sys, fitz, re
sys.stdout.reconfigure(encoding="utf-8")
pdf = sys.argv[1]
d = fitz.open(pdf)
for pat in sys.argv[2:]:
    hits = []
    for i, pg in enumerate(d):
        t = " ".join(pg.get_text().split())
        if pat in t:
            hits.append(i + 1)
    print(pdf.split("/")[-1], repr(pat), hits)
