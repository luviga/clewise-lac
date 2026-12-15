"""Gates 2 to 4 of the brief, and a check that each cited value is in the text of its cited page.
usage: python -I gates.py <job folder>"""
import sys, os, csv, re, collections
import pymupdf
JOB = sys.argv[1]; R = lambda n: list(csv.DictReader(open(os.path.join(JOB, n), encoding='utf-8')))
src = {r['source_id']: r for r in R('sources.csv')}; par, leg = R('parameters.csv'), R('transport_legs.csv')
OK = {'national official', 'international official', 'literature', 'no source', 'not yet sourced'}
bad = []; cited = opened = 0; page_ok = collections.Counter(); docs = {}
def text(sid, p):
    f = os.path.join(JOB, 'downloads', src[sid]['download_file']); d = docs.setdefault(f, pymupdf.open(f)); return re.sub(r'[\s,]', '', d[p - 1].get_text())
for n, rows, c in (('parameters', par, 'class'), ('legs', leg, 'source_class')):
    print(n, len(rows), dict(collections.Counter(r[c] for r in rows)))
    for r in rows:
        if r[c] not in OK: bad.append(('class', r))
        if r[c] in ('no source', 'not yet sourced'):
            if r['source_id']: bad.append(('nosource with id', r))
            continue
        cited += 1
        for k in ('source_id', 'page_or_table', 'value_as_printed', 'choice_reason'):
            if not r[k]: bad.append((k, r))
        s = src.get(r['source_id'])
        if not s or not s['url'].startswith('http') or not os.path.exists(os.path.join(JOB, 'downloads', s['download_file'])): bad.append(('source', r)); continue
        opened += 1
        pg = [int(x) for x in re.findall(r'PDF p\.(\d+)', r['page_or_table'])] + [int(x) for x in re.findall(r'PDF p\.\d+-(\d+)', r['page_or_table'])]
        if not pg: page_ok['not a PDF page (workbook or database)'] += 1; continue
        if 'picture' in r['page_or_table']: page_ok['picture, read by eye'] += 1; continue
        num = [re.sub(r'[\s,]', '', x) for x in re.findall(r'\d[\d,]*(?:\.\d+)?', r['value_as_printed'])]
        num = [x for x in num if len(x) > 1]
        t = ''.join(text(r['source_id'], p) for p in pg)
        miss = [x for x in num if x not in t]
        page_ok['all numbers on the page' if not miss else 'some numbers not in page text'] += 1
        if miss: print('   check', r['source_id'], r['page_or_table'][:50], r['value_as_printed'][:90], miss)
for r in leg:
    if r['chosen'] not in ('yes', 'no'): bad.append(('chosen', r))
used = {r['source_id'] for r in par + leg if r['source_id']} | {r['balance_source_id'] for r in R('transport_bottom_up.csv')}
print('cited values', cited, 'document in downloads', opened, dict(page_ok)); print('source ids used', len(used), 'in sources.csv', len(src), 'unused', sorted(set(src) - used), 'missing', sorted(used - set(src)))
t = open(os.path.join(JOB, 'sources.csv'), encoding='utf-8').read().lower()
print('forbidden hosts', {k: t.count(k) for k in ('readthedocs', 'github', '_lac_hub', 'clg')}); print('problems', len(bad), [(a, list(b.values())[:6]) for a, b in bad[:8]])
for f in os.listdir(JOB):
    if f.endswith(('.md', '.csv')) and not f.startswith('BRIEF'):
        s = open(os.path.join(JOB, f), encoding='utf-8').read()
        if '\u2014' in s or re.search(r'[A-Z]:\\|/d/|Users\\', s): print('dash or machine path in', f)
