"""Registered vehicles by class, fuel and service, 2021 to 2025, from the INEC workbooks in downloads (values only)."""
import sys, os, csv, unicodedata, openpyxl
D, OUT = sys.argv[1], sys.argv[2]
F = {2021: ('ESTRA_2021_tabulados.xlsx', '14'), 2022: ('ESTRA_2022_tabulados.xlsx', '15'), 2023: ('ESTRA_2023_tabulados.xlsx', '15'),
     2024: ('ESTRA_2024_vehiculos.xlsx', '17'), 2025: ('ESTRA_2025_vehiculos.xlsx', '17')}
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', str(s)) if unicodedata.category(c) != 'Mn').strip().lower()
FUELS = {'diesel': 'diesel', 'gasolina': 'gasoline', 'hibrido': 'hybrid', 'electrico': 'electric', 'gas licuado de petroleo': 'LPG', 'otro': 'other'}
rows = []
for y, (f, s) in F.items():
    ws = openpyxl.load_workbook(os.path.join(D, f), read_only=True, data_only=True)[s]
    cls, hdr = None, None
    for i, r in enumerate(ws.iter_rows(values_only=True, max_row=90), 1):
        v = list(r); t = [norm(x) if x is not None else '' for x in v]
        if any(x.startswith('particular') for x in t) and any(x.startswith('alquiler') for x in t):
            hdr = {('rental' if x.startswith('alquiler') else 'private' if x.startswith('particular') else 'state' if x.startswith('estado') else 'others'): j
                   for j, x in enumerate(t) if x.startswith(('alquiler', 'particular', 'estado', 'otros'))}
            continue
        k = [j for j, x in enumerate(t) if x in FUELS]
        if not k or hdr is None: continue
        j = k[0]
        c = [t[m] for m in range(j) if t[m]]
        if c: cls = c[-1]
        tot = next(x for x in v[j + 1:] if x is not None)
        rows.append(dict(year=y, vehicle_class=cls, fuel=FUELS[t[j]], total=int(tot), **{a: int(v[b] or 0) for a, b in hdr.items()}, file=f, sheet=s, row=i))
# checks: services add to total; classes add to the national row
for y in F:
    R = [r for r in rows if r['year'] == y]
    bad = [r for r in R if r['private'] + r['rental'] + r['state'] + r['others'] != r['total']]
    n = [r for r in R if r['vehicle_class'].startswith('total')]; c = [r for r in R if not r['vehicle_class'].startswith('total')]
    print(y, 'national', sum(r['total'] for r in n), 'classes', sum(r['total'] for r in c), 'bad service sums', len(bad), bad[:2], sorted({r['vehicle_class'] for r in c}))
with open(OUT, 'w', newline='', encoding='utf-8') as g:
    w = csv.DictWriter(g, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
