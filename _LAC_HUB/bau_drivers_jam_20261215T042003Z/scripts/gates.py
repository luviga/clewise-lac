# Gates 2 to 5 of the brief on the tables of the job folder. Usage: python -I scripts/gates.py  (from the job folder)
import csv, glob, os, re

rd = lambda f: list(csv.DictReader(open(f, encoding='utf8')))
P, L, S, B = rd('parameters.csv'), rd('transport_legs.csv'), rd('sources.csv'), rd('transport_bottom_up.csv')
ids = {s['source_id']: s for s in S}
OK = {'national official', 'international official', 'literature', 'no source', 'not yet sourced'}
bad = []
cnt = {}
used = set()
cited = 0
for n, T in (('parameters', P), ('transport_legs', L)):
    for i, r in enumerate(T, 2):
        c = r['source_class']
        cnt[(n, c)] = cnt.get((n, c), 0) + 1
        if c not in OK: bad.append((n, i, 'class', c))
        if c == 'literature': bad.append((n, i, 'literature not expected in a country run'))
        if not r['choice_reason']: bad.append((n, i, 'no reason'))
        if c in ('no source', 'not yet sourced'):
            if r['source_id'] or r.get('central') or r.get('candidate_value'): bad.append((n, i, 'value without source'))
            continue
        cited += 1
        if not (r['source_id'] and r['page_or_table'] and r['value_as_printed']): bad.append((n, i, 'source fields'))
        if ids.get(r['source_id'], {}).get('source_class') != c: bad.append((n, i, 'class differs from sources.csv', r['source_id']))
        used.add(r['source_id'])
        for x in ids:
            if x != r['source_id'] and re.search(r'\b' + re.escape(x) + r'\b', r['page_or_table'] + r['choice_reason']): used.add(x)
used |= {b['balance_source_id'] for b in B}
print('rows', len(P), len(L), 'cited values', cited)
for k in sorted(cnt): print(' ', *k, cnt[k])
print('chosen legs', sum(r['chosen'] == 'yes' for r in L), 'of', len(L))
print('source ids used', len(used), 'in sources.csv', len(ids), 'unused', sorted(set(ids) - used), 'missing', sorted(used - set(ids)))
for s in S:
    if not s['url'].startswith('http'): bad.append(('sources', s['source_id'], 'url'))
    if not os.path.exists('downloads/' + s['download_file']): bad.append(('sources', s['source_id'], 'file missing'))
    if re.search(r'_LAC_HUB|readthedocs|clg-admin|luviga|climateleadgroup', str(s), re.I): bad.append(('sources', s['source_id'], 'internal host'))
for f in glob.glob('*.csv') + glob.glob('*.md') + glob.glob('scripts/*.py'):
    if f.startswith('BRIEF'): continue
    t = open(f, encoding='utf8').read()
    if chr(8212) in t or chr(8211) in t: bad.append((f, 'dash'))
    if not f.startswith('scripts') and re.search(r'[A-Z]:[\\/](?!/)|/d/|/c/Users|\b[0-9a-f]{40}\b', t): bad.append((f, 'path or hash'))
print('BAD', bad)
