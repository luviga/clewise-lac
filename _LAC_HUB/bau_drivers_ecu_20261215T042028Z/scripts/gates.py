"""Gates 2 to 4 of the brief: classes, reasons, source ids, and every printed value found again on its cited page, row or chart.
Usage: python -I gates.py <job folder>"""
import sys, os, re, csv, json, collections, openpyxl, pymupdf, warnings
warnings.filterwarnings('ignore')
J = sys.argv[1]
D = os.path.join(J, 'downloads')
rd = lambda n: list(csv.DictReader(open(os.path.join(J, n), encoding='utf-8')))
P, L, S, B, C = rd('parameters.csv'), rd('transport_legs.csv'), {r['source_id']: r for r in rd('sources.csv')}, rd('transport_bottom_up.csv'), rd('transport_class_check.csv')
OK = {'national official', 'international official', 'literature', 'no source', 'not yet sourced'}
bad = []
for nm, R in (('parameters', P), ('legs', L)):
    print(nm, len(R), dict(collections.Counter(r['class'] for r in R)))
    for i, r in enumerate(R, 2):
        if r['class'] not in OK: bad.append((nm, i, 'class'))
        if r['class'] == 'literature' and nm == 'legs': bad.append((nm, i, 'literature not allowed'))
        if not r['choice_reason']: bad.append((nm, i, 'reason'))
        src = r['class'].endswith('official')
        if src != bool(r['source_id'] and r['page_or_table'] and r['value_as_printed'] != ''): bad.append((nm, i, 'source fields'))
        if r['source_id'] and r['source_id'] not in S: bad.append((nm, i, 'unknown source'))
        if src and S[r['source_id']]['class'] != r['class']: bad.append((nm, i, 'class differs from source'))
print('legs chosen', sum(r['chosen'] == 'yes' for r in L), 'not chosen', sum(r['chosen'] == 'no' for r in L))
for k, s in S.items():
    if not s['url'].startswith('http'): bad.append((k, 'url'))
    if not os.path.exists(os.path.join(D, s['download_file'])): bad.append((k, 'download missing'))
    if re.search(r'_LAC_HUB|readthedocs|github|clg|^[A-Z]:', s['url'] + s['title'], re.I): bad.append((k, 'internal source'))
used = {r['source_id'] for r in P + L + B + C if r['source_id']}
print('sources', len(S), 'used', len(used), 'unused', set(S) - used)

# every printed value again
pdf, xl, cache = {}, {}, {}
def page(f, p):
    if f not in pdf: pdf[f] = pymupdf.open(os.path.join(D, f))
    if (f, p) not in cache: cache[(f, p)] = re.sub(r'\s+', ' ', pdf[f][p - 1].get_text())
    return cache[(f, p)]
def sheet(f, s):
    if f not in xl: xl[f] = openpyxl.load_workbook(os.path.join(D, f), read_only=True, data_only=True)
    if (f, s) not in cache:
        names = {re.sub(r'[^\x00-\x7f]', '', n): n for n in xl[f].sheetnames}
        n = s if s in xl[f].sheetnames else next(v for k, v in names.items() if k == re.sub('Variacion', 'Variacin', s))
        cache[(f, s)] = {i: [x for x in r if x is not None] for i, r in enumerate(xl[f][n].iter_rows(values_only=True, max_row=120), 1)}
    return cache[(f, s)]
html = open(os.path.join(D, 'CENSO2022_boletin.html'), encoding='utf-8').read()
def found(tok, text): return re.search(r'(?<![\d.,])' + re.escape(tok) + r'(?![\d]|[.,]\d)', text) is not None
n_ok = n_img = 0; miss = []
for nm, R in (('parameters', P), ('legs', L)):
    for i, r in enumerate(R, 2):
        if not r['source_id']: continue
        f, pg, pr = S[r['source_id']]['download_file'], r['page_or_table'], r['value_as_printed']
        toks = [t.strip() for t in re.split(r';| \+ ', pr) if t.strip()]
        if f.endswith('.pdf'):
            if 'read from the image' in pg: n_img += 1; continue
            text = ' '.join(page(f, int(p)) for p in re.findall(r'p\.(\d+)', pg))
            good = all(found(t.lstrip('-'), text) or t in text for t in toks)
        elif f.endswith('.xlsx'):
            s = re.search(r'sheet ([^,]+),', pg).group(1); row = sheet(f, s)[int(re.search(r'row (\d+)', pg).group(1))]
            nums = [x for x in row if isinstance(x, (int, float))]
            good = all(any(abs(float(t) - x) < 0.006 for x in nums) for t in toks)
        else:
            good = all(re.search(r'(Num|%|hogar)":' + re.escape(t) + r'(?!\d)', html) for t in toks)
        if good: n_ok += 1
        else: miss.append((nm, i, r.get('parameter') or r.get('leg'), pg, pr))
tot = sum(1 for r in P + L if r['source_id'])
print('cited values', tot, '| found again by script', n_ok, '| read from a page image', n_img, '| missing', len(miss))
for m in miss[:20]: print('  ', m)
# class check figures
for r in C:
    t = page(S[r['source_id']]['download_file'], 33); sh = float(r['balance_share_pct'])
    v = [f'{sh:g}'.replace('.', ','), f'{sh:.1f}'.replace('.', ','), f'{sh:.2f}'.replace('.', ',')]
    if not any(x in t for x in v): bad.append(('class check', r['year'], r['vehicle_class']))
print('problems', len(bad), bad[:20])
for n in os.listdir(J):
    if n.endswith(('.md', '.csv')) and not n.startswith('BRIEF'):
        t = open(os.path.join(J, n), encoding='utf-8').read()
        if chr(0x2014) in t or chr(0x2013) in t: print('dash in', n)
        if re.search(r'[CD]:[\\/]', t): print('machine path in', n)
