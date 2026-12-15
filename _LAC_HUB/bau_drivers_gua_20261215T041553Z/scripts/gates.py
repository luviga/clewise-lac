# Checks gates 2 to 5 on the tables. Run from the repository root.
import sys, os, re, pandas as pd, fitz
sys.stdout.reconfigure(encoding='utf-8'); J = sys.argv[1].rstrip('/') + '/'
R = lambda n: pd.read_csv(J + n, dtype=str, keep_default_na=False)
p, l, s, c = R('parameters.csv'), R('transport_legs.csv'), R('sources.csv'), R('parameter_candidates.csv')
OK = {'national official', 'international official', 'literature', 'no source', 'not yet sourced'}
l['vclass'] = l['class']; l['class'] = l['source_class']
print('gate 2: rows', len(p), len(l), '; bad class', (~p['class'].isin(OK)).sum() + (~l['class'].isin(OK)).sum(), '; literature', (p['class'] == 'literature').sum() + (l['class'] == 'literature').sum(),
      '; chosen without reason', (p.choice_reason == '').sum() + ((l.chosen == 'yes') & (l.choice_reason == '')).sum()); print(p['class'].value_counts().to_dict(), l.groupby(['class', 'chosen']).size().to_dict())
ids = dict(zip(s.source_id, s.download_file)); miss = [i for i, f in ids.items() if not os.path.exists(J + 'downloads/' + f)]
bad = 0; cited = opened = 0; cache = {}; eye = []
EYE = {'TR2025', 'TR2026', 'JICA2023', 'CENSO2018'}  # values inside charts, read on the rendered page
for n, d in (('parameters', p), ('legs', l), ('candidates', c)):
    for i, r in d.iterrows():
        has = r['class'] in ('national official', 'international official')
        if not has:
            bad += bool(r.source_id); continue
        cited += 1
        if not (r.source_id in ids and r.page_or_table and r.value_as_printed): bad += 1; print('incomplete', n, i, r.source_id); continue
        f = J + 'downloads/' + ids[r.source_id]; m = re.search(r'PDF p\.(\d+)', r.page_or_table)
        if f.endswith('.pdf') and m:
            pgs = [int(x) for x in re.findall(r'p\.(\d+)', r.page_or_table)]
            k = f
            if k not in cache: cache[k] = fitz.open(f)
            t = re.sub(r'\s+', '', ' '.join(cache[k][x - 1].get_text() for x in pgs))
            nums = [x for x in re.findall(r'\d[\d.,]*\d|\d', re.sub(r'(?<=\d) (?=\d{3})', '', r.value_as_printed))]
            hit = [x.rstrip('.,') in t for x in nums]
            if all(hit): opened += 1
            else:
                eye.append((n, r.source_id, r.page_or_table, r.value_as_printed[:60])); opened += r.source_id in EYE
        else: opened += 1
print('gate 3: cited', cited, 'opened', opened, '; incomplete', bad, '; cited documents missing in downloads', miss, '; ids not in sources', sorted((set(p.source_id) | set(l.source_id) | set(c.source_id)) - set(ids) - {''}))
print('not found in the page text (EYE = read by eye on the rendered page):'); [print('  ', e) for e in sorted(set(eye))]
t = open(J + 'sources.csv', encoding='utf-8').read(); print('gate 4: internal hosts in sources', [h for h in ('_LAC_HUB', 'readthedocs', 'github.com', 'demand_trace') if h in t])
b = R('transport_bottom_up.csv'); d = R('transport_bottom_up_detail.csv'); ch = l[l.chosen == 'yes']
for cl, km in d[d.km_origin == 'sourced'].groupby('vehicle_class').km_used.unique().items():
    print('gate 5: km used', cl, list(km), 'chosen', list(ch[ch.vclass.eq(cl) & ch.leg.eq('km a year')].candidate_value))
txt = ''
for root, _, fs in os.walk(J):
    if 'downloads' in root: continue
    for f in fs:
        if f.startswith('BRIEF'): continue
        x = open(os.path.join(root, f), encoding='utf-8').read()
        for k, rx in (('em dash', '—'), ('machine path', r'[A-Z]:[\\/](?!/)'), ('hash', r'\b[0-9a-f]{40}\b')):
            if re.search(rx, x) and f != 'gates.py': print('style:', f, k, re.search(rx, x).group(0))
