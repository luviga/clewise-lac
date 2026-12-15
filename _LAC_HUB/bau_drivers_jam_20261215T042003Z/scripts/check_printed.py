# Looks for every number of value_as_printed in the text of the cited documents. Usage (job folder): python -I scripts/check_printed.py
import csv, gzip, html, os, re
src = {s['source_id']: s['download_file'] for s in csv.DictReader(open('sources.csv', encoding='utf8'))}
C = {}
def text(i):
    if i not in C:
        f = src[i]
        if f.endswith('.pdf'): t = open('downloads/txt/' + f[:-4] + '.txt', encoding='utf8').read()
        elif f.endswith('.gz'): t = '\n'.join(l for l in gzip.open('downloads/' + f, 'rt', encoding='utf8') if ',Jamaica,' in l)
        else: t = html.unescape(re.sub('<[^>]+>', ' ', open('downloads/' + f, encoding='utf8').read()))
        C[i] = re.sub(r'(?<=\d)[ ,  ](?=\d{3}\b)', '', t)
    return C[i]
miss = n = 0
for fn in ('parameters.csv', 'transport_legs.csv'):
    for k, r in enumerate(csv.DictReader(open(fn, encoding='utf8')), 2):
        if not r['source_id']: continue
        ids = [r['source_id']] + [x for x in src if x != r['source_id'] and x in r['page_or_table'] + r['value_as_printed']]
        T = ' '.join(text(i) for i in ids)
        v = re.sub(r'(?<=\d)[ ,](?=\d{3}\b)', '', r['value_as_printed'])
        nums = re.findall(r'\d+(?:\.\d+)?', v)
        bad = [x for x in nums if not re.search(r'(?<![\d.])' + re.escape(x) + r'(?![\d]|\.\d)', T)]
        n += len(nums)
        if bad: miss += 1; print(fn, k, r['source_id'], bad, '|', r['value_as_printed'][:90])
print('numbers looked for', n, 'rows with a number not found in the text', miss)
