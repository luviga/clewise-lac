# Checks the tables: every printed value stands on its cited page, every row has one class, every source is listed and downloaded.
# Run from the job folder: python -I scripts/check_values.py
import csv, os, re, sys, pymupdf, openpyxl
sys.stdout.reconfigure(encoding='utf-8')
J = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(J, 'downloads')
rd = lambda n: list(csv.DictReader(open(os.path.join(J, n), encoding='utf-8')))
S = {r['source_id']: r for r in rd('sources.csv')}
OK = {'national official', 'international official', 'literature', 'no source', 'not yet sourced'}
docs, cache = {}, {}
def text(sid, n):
    f = S[sid]['download_file_name']
    if (f, n) not in cache:
        if f not in docs: docs[f] = pymupdf.open(os.path.join(D, f))
        t = docs[f][n - 1].get_text() + ' ' + docs[f][n - 1].get_text(sort=True)
        cache[(f, n)] = re.sub(r'\s+', ' ', t.replace(' ', ' ').replace(' ', ' '))
    return cache[(f, n)]
def found(tok, t):
    if re.search(r'(?<![\d.,])' + re.escape(tok) + r'(?![\d])', t): return True
    q = tok.replace(' ', '')
    return len(q) >= 5 and q in t.replace(' ', '')
out, errs = [], []
def check(tab, i, cls, sid, page, printed, chosen, reason, cv):
    if cls not in OK: errs.append((tab, i, 'class', cls))
    if chosen == 'yes' and not reason: errs.append((tab, i, 'no reason'))
    if cls in ('no source', 'not yet sourced'):
        if sid: errs.append((tab, i, 'source on an unsourced row'))
        return
    if not (sid and page and printed): errs.append((tab, i, 'missing source, page or printed value')); return
    ss, pp, vv = [[x.strip() for x in z.split(' | ')] for z in (sid, page, printed)]
    if not len(ss) == len(pp) == len(vv): errs.append((tab, i, 'parts differ', sid, page, printed)); return
    for s, p, v in zip(ss, pp, vv):
        if s not in S: errs.append((tab, i, 'unlisted source', s)); continue
        if not os.path.exists(os.path.join(D, S[s]['download_file_name'])): errs.append((tab, i, 'file missing', s)); continue
        for tok in v.split('; '):
            if S[s]['download_file_name'].endswith('.xlsx'):
                c = openpyxl.load_workbook(os.path.join(D, S[s]['download_file_name']), data_only=True).active[re.search(r'cell (\w+)', p).group(1)].value
                ok = abs(c - float(tok)) < 0.006
            else:
                ok = any(found(tok, text(s, int(n))) for n in re.findall(r'p\.(\d+)', p))
            out.append(dict(table=tab, row=i, source_id=s, page=p, printed=tok, found='yes' if ok else 'NO'))
for i, r in enumerate(rd('parameters.csv'), 2): check('parameters.csv', i, r['class'], r['source_id'], r['page_or_table'], r['value_as_printed'], 'yes', r['choice_reason'], r['central'])
for i, r in enumerate(rd('transport_legs.csv'), 2): check('transport_legs.csv', i, r['source_class'], r['source_id'], r['page_or_table'], r['value_as_printed'], r['chosen'], r['choice_reason'], r['candidate_value'])
for i, r in enumerate(rd('transport_bottom_up.csv'), 2): check('transport_bottom_up.csv', i, r['balance_class'], r['balance_source_id'], r['balance_page'], r['balance_as_printed'], 'no', '', '')
# one chosen value per class, fuel, leg and year
seen = {}
for r in rd('transport_legs.csv'):
    if r['chosen'] == 'yes': k = (r['class'], r['technology_or_fuel'], r['leg'], r['year']); seen[k] = seen.get(k, 0) + 1
errs += [('transport_legs.csv', k, 'chosen twice') for k, n in seen.items() if n > 1]
used = {x['source_id'] for x in out}
errs += [('sources.csv', s, 'not cited') for s in S if s not in used]
bad = [s for s in S if re.search(r'readthedocs|github|_LAC_HUB|[A-Z]:\\', ' '.join(S[s].values()))]
with open(os.path.join(J, 'value_check.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(out[0]), lineterminator='\n'); w.writeheader(); w.writerows(out)
print('printed values cited', len(out), 'found on the cited page', sum(x['found'] == 'yes' for x in out), '| sources', len(S), 'cited', len(used), '| internal hosts', bad)
for x in out:
    if x['found'] == 'NO': print('NOT FOUND', x)
for e in errs: print('ERROR', e)
for t, k in (('parameters.csv', 'class'), ('transport_legs.csv', 'source_class')):
    c = {}
    for r in rd(t): c[r[k]] = c.get(r[k], 0) + 1
    print(t, len(rd(t)), c)
print('chosen legs', sum(r['chosen'] == 'yes' for r in rd('transport_legs.csv')))
