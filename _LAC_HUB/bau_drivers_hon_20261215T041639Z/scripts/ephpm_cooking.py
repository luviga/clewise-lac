"""Main cooking fuel of households from the INE household survey databases (EPHPM).

Counts one record per household (head of household), weighted with the survey's own
expansion factor. Writes ephpm_cooking.csv. usage: python -I ephpm_cooking.py <job folder>
"""
import sys, os, glob, re, csv, unicodedata
import pyreadstat
JOB = sys.argv[1]; D = os.path.join(JOB, 'downloads', 'ephpm')
FILES = {2010: 'Spss_2001_2011/Hogar2010.sav', 2011: 'Spss_2001_2011/Hogar2011.sav'}
def pl(s):
    return ''.join(c for c in unicodedata.normalize('NFD', str(s)) if unicodedata.category(c) != 'Mn').lower()
def files():
    for y, f in FILES.items(): yield y, os.path.join(D, '2001_2011', f)
    for y in (2018, 2019, 2021, 2022, 2023, 2024, 2025):
        yield y, glob.glob(os.path.join(D, str(y), '**', '*.sav'), recursive=True)[0]
def key(lab):
    t = pl(lab)
    if 'no cocina' in t: return 'none'
    if 'lena' in t or 'lea' == t or t.startswith('le'): return 'wood'
    if 'kero' in t: return 'kerosene'
    if 'propano' in t or 'chimbo' in t or 'lpg' in t: return 'lpg'
    if 'electr' in t: return 'electricity'
    return 'other'
out = []
for y, f in files():
    for enc in (None, 'latin1'):
        try:
            df, m = pyreadstat.read_sav(f, encoding=enc); break
        except Exception as e: err = e
    lab = dict(zip(m.column_names, m.column_labels))
    cand = [c for c, v in m.variable_value_labels.items() if any('kero' in pl(x) or 'propano' in pl(x) for x in v.values()) and any(pl(x).startswith('le') for x in v.values())]
    low = {c.lower(): c for c in df.columns}
    w = next((low[c] for c in ('factor', 'factor_p', 'factor_h', 'fact', 'factorp') if c in low), None)
    ur = next((low[c] for c in ('ur', 'area') if c in low), None)
    rel = next((c for c in df.columns if pl(lab[c] or '').startswith('relacion') or c.lower() in ('rela_j',)), None)
    print(y, os.path.basename(f), len(df), cand, [lab[c] for c in cand], 'w', w, 'ur', ur, m.variable_value_labels.get(ur), 'rel', rel, (m.variable_value_labels.get(rel) or {}).get(1.0))
    if not cand or not w or not rel: 
        print('   candidates:', [c for c in df.columns if re.search('fact|pond|fexp|area|domin', pl(c + ' ' + str(lab[c])))][:15]); continue
    c = cand[0]; vl = m.variable_value_labels[c]; h = df[df[rel] == 1]
    for a, q in (('total', None), ('urban', 1), ('rural', 2)):
        s = h if q is None else h[h[ur] == q]
        tot = s[w].sum(); r = {'year': y, 'area': a, 'households': tot, 'records': len(s)}
        for k in ('wood', 'lpg', 'electricity', 'kerosene', 'other', 'none'): r[k] = 0.0
        for code, g in s.groupby(c)[w]: r[key(vl.get(code, 'other'))] += g.sum()
        r['missing'] = s[s[c].isna()][w].sum(); r['variable'] = c
        pers = df if q is None else df[df[ur] == q]
        r['persons'] = pers[w].sum()
        wh = pers[pers[c].isin([k for k, v in vl.items() if key(v) == 'wood'])]
        r['persons_in_wood_households'] = wh[w].sum()
        out.append(r)
with open(os.path.join(JOB, 'ephpm_cooking.csv'), 'w', newline='', encoding='utf-8') as fh:
    cw = csv.DictWriter(fh, out[0].keys()); cw.writeheader()
    for r in out: cw.writerow({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
for r in out:
    b = r['households'] - r['missing']
    print(r['year'], r['area'], round(r['households']), 'wood %.1f%% lpg %.1f ele %.1f ker %.1f other %.1f none %.1f miss %.0f | persons %.0f in wood hh %.0f' % (*[100 * r[k] / b for k in ('wood', 'lpg', 'electricity', 'kerosene', 'other', 'none')], r['missing'], r['persons'], r['persons_in_wood_households']))
