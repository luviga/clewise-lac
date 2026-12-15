"""Gates 2, 3, 4 and 5. Every cited printed value is looked for on its cited page or cell in the downloaded document."""
import csv, re, os, html, sys, gzip
import pandas as pd
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
src = {q['source_id']: q for q in rd('sources.csv')}
OKC = {'national official', 'international official', 'literature', 'no source', 'not yet sourced'}
txt = {}
def page(f, n):
    if f not in txt:
        t = open('downloads/txt/' + f[:-4] + '.txt', encoding='utf-8').read()
        txt[f] = {int(p.split('=====')[0]): p for p in t.split('=====PDF p.')[1:]}
    return txt[f].get(n, '')
def web(f):
    t = open('downloads/' + f, encoding='utf-8', errors='replace').read()
    return html.unescape(re.sub(r'<[^>]+>', ' ', t))
norm = lambda s: re.sub(r'(?<=\d)[\s\u00a0](?=\d{3}\b)', '', s.replace(',', '').replace('\u2009', ''))
num = lambda s: re.findall(r'-?\d[\d.,]*\d|\d', norm(s.replace('%', '')))
bad, cited, opened, use = [], 0, 0, set()
for f in ('transport_legs.csv', 'parameters.csv'):
    for i, q in enumerate(rd(f), 2):
        if q['class'] not in OKC: bad.append((f, i, 'class'))
        if q['chosen'] == 'yes' and not q['choice_reason']: bad.append((f, i, 'reason'))
        if q['class'] in ('no source', 'not yet sourced'):
            if q['source_id'] or q['chosen'] == 'yes': bad.append((f, i, 'source on an unsourced row'))
            continue
        cited += 1
        if not (q['source_id'] and q['page_or_table'] and q['value_as_printed']): bad.append((f, i, 'missing')); continue
        body = ''
        for s in q['source_id'].split(';'):
            use.add(s); d = src[s]['download_file_name']
            if not src[s]['url'].startswith('http') or not os.path.exists('downloads/' + d): bad.append((f, i, 'file ' + s)); continue
            if d.endswith('.pdf'): body += ' '.join(page(d, int(n)) for n in re.findall(r'(?:PDF )?p\.(\d+)', q['page_or_table']))
            elif d.endswith('.html'): body += web(d)
            elif d.endswith('.gz'):
                w = globals().setdefault('WPP', pd.read_csv('downloads/' + d, low_memory=False, dtype=str)); y = re.search(r'Time (\d+)', q['page_or_table'])[1]
                body += ' '.join(w[(w.Location == 'Dominican Republic') & (w.Variant == 'Medium') & (w.Time == y)].PopTotal)
            else:
                sh = 'PIBK_Trim_Acum' if 'PIBK' in q['page_or_table'] else 0
                x = globals().setdefault('X' + d, pd.read_excel('downloads/' + d, sheet_name=sh, header=None)); n = int(re.search(r'row (\d+)', q['page_or_table'])[1]) - 1
                body += ' '.join(f'{v:.3f} {v:.6f} {round(v, 6)!r}' for v in x.iloc[n] if isinstance(v, (int, float)))
        b = norm(body)
        if q['source_id'] == 'DR-DGII-2018': pass
        miss = [k for k in num(q['value_as_printed']) if k not in b and k.replace('.', ',') not in body and k not in body]
        miss = [k for k in miss if k not in ('2018', '2019', '2026', '2027', '2030', '2038', '2050', '2025')]
        if miss: bad.append((f, i, q['source_id'], q['page_or_table'], q['value_as_printed'], miss))
        else: opened += 1
for q in rd('transport_bottom_up.csv'):
    if not q['balance_source_id']: continue
    s = q['balance_source_id']; use.add(s); cited += 1
    b = norm(page(src[s]['download_file_name'], int(re.search(r'p\.(\d+)', q['page_or_table'])[1])))
    if 'ktep' in q['balance_factor']: k = [q['balance_factor'].split()[0]]
    elif 'printed' in q['note']: k = num(q['note'].split('printed:')[1])
    else: k = [str(round(float(q['PJ_balance']) * 1000))]
    if all(z in b for z in k): opened += 1
    else: bad.append(('bottom_up', q['fuel'], q['year'], k))
print('cited values', cited, 'values found on their page', opened)
for f in ('transport_legs.csv', 'parameters.csv'):
    print(f, len(rd(f)), pd.Series([q['class'] for q in rd(f)]).value_counts().to_dict(), 'chosen', sum(q['chosen'] == 'yes' for q in rd(f)))
print('sources used', len(use), 'listed', len(src), 'listed but used only in text', sorted(set(src) - use))
t = open('sources.csv', encoding='utf-8').read()
print('gate 4 hits', [k for k in ('_LAC_HUB', 'readthedocs', 'github', 'clg-', 'demand_trace') if k in t] + re.findall(r'\b[A-Z]:\\\\', t))
print('PROBLEMS', len(bad)); [print(' ', z) for z in bad]
