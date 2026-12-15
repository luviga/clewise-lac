"""Road rows of the balance matrices (kBEP), read from word positions: TERRESTRE CARGA and TERRESTRE PASAJEROS, residential firewood.
Edition BEN 2025, Tablas 7.7 to 7.11 (PDF p.134 to 138). Column order after the 11 primary columns: electricity, LPG, gasoline, kerosene/jet, diesel."""
import sys, csv, os, re, unicodedata, pymupdf
D, OUT = sys.argv[1], sys.argv[2]
P = {2021: 134, 2022: 135, 2023: 136, 2024: 137, 2025: 138}
num = re.compile(r'^-?\d+(\.\d{3})*(,\d+)?$')
f = lambda t: 0.0 if t == '-' else float(t.replace('.', '').replace(',', '.'))
doc = pymupdf.open(os.path.join(D, 'BEN_2025.pdf')); rows = []
for y, p in P.items():
    pg = doc[p - 1]; W = pg.get_text('words')
    if pg.rotation: W = [(*(pymupdf.Rect(w[:4]) * pg.rotation_matrix), w[4]) for w in W]
    lines = {}
    for w in W: lines.setdefault(round((w[1] + w[3]) / 2 / 3), []).append(w)
    ks = sorted(lines)
    for k in ks:
        L = sorted(lines[k] + lines.get(k + 1, []), key=lambda w: w[0])
        lab = ' '.join(w[4] for w in L if not (w[4] == '-' or num.match(w[4])))
        v = [f(w[4]) for w in L if w[4] == '-' or num.match(w[4])]
        for key in ('TERRESTRE CARGA', 'TERRESTRE PASAJEROS', 'RESIDENCIAL', 'TRANSPORTE', 'INDUSTRIA'):
            if lab.strip() == key and len(v) == 27 and not any(r[0] == y and r[2] == key for r in rows):
                assert abs(sum(v[:10]) - v[10]) < .3 and abs(sum(v[11:25]) - v[25]) < .3, (y, key)
                rows.append([y, p, key, v[6], v[11], v[12], v[13], v[14], v[15], v[26]])
with open(OUT, 'w', newline='', encoding='utf-8') as g:
    w = csv.writer(g, lineterminator='\n'); w.writerow('year,pdf_page,row,firewood_kbep,electricity_kbep,lpg_kbep,gasoline_kbep,jet_kbep,diesel_kbep,total_kbep'.split(',')); w.writerows(rows)
for r in rows: print(r)
