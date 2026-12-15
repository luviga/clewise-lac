"""Cars and motorcycles owned by households (INE household survey databases), a check on the registry fleet.
usage: python -I ephpm_vehicles.py <job folder>; writes ephpm_vehicles.csv"""
import sys, os, glob, csv, re, unicodedata, pyreadstat
JOB = sys.argv[1]; D = os.path.join(JOB, 'downloads', 'ephpm')
pl = lambda s: ''.join(c for c in unicodedata.normalize('NFD', str(s)) if unicodedata.category(c) != 'Mn').lower()
rows = []
for y in (2018, 2019, 2021, 2022, 2023, 2024, 2025):
    f = glob.glob(os.path.join(D, str(y), '**', '*.sav'), recursive=True)[0]
    df, m = pyreadstat.read_sav(f); lab = dict(zip(m.column_names, m.column_labels))
    low = {c.lower(): c for c in df.columns}; w = low['factor']; h = df[df[low['rela_j']] == 1]
    car = [c for c in df.columns if re.search(r'carros?\s*$', pl(lab[c])) and c.startswith(('DH207', 'H01'))]
    mot = [c for c in df.columns if 'motocicleta' in pl(lab[c])]
    print(y, [(c, lab[c][-70:]) for c in car[:6]], [(c, lab[c][-70:]) for c in mot[:6]])
    r = {'year': y, 'households': round(h[w].sum())}
    for k, cs in (('cars', car), ('motorcycles', mot)):
        if not cs: continue
        c = cs[0]; s = h[c]; vl = m.variable_value_labels.get(c)
        print('   ', k, c, vl, s.describe().to_dict())
        v = s.fillna(0).where(s.fillna(0) < 90, 0)
        r[k + '_variable'] = c; r[k] = round((v * h[w]).sum()); r[k + '_households_owning'] = round(h[w][v > 0].sum())
    rows.append(r)
ks = []
for r in rows: ks += [k for k in r if k not in ks]
with open(os.path.join(JOB, 'ephpm_vehicles.csv'), 'w', newline='', encoding='utf-8') as fh:
    cw = csv.DictWriter(fh, ks); cw.writeheader(); cw.writerows(rows)
for r in rows: print(r)
