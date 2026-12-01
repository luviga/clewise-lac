"""fx_wording.py: cr_wording.py of the original job over the tables of this job folder (the deleted scaling table
left out; the document_basis column scanned as well). The original docstring follows.

Step 8.8: scan of the ASSUMPTION sentences and notes this job wrote against the word list of the standard (section 2
of the brief): words that name our process or history, file names, and em dashes. Columns scanned: every column named
assumption or note (and any cell starting with ASSUMPTION) of the CSV tables of this job folder and of
inputs/scenarios/sector_scaling_cr.csv; the markdown files of this folder are scanned for em dashes only.
Writes wording_scan.csv (file, row, column, word, text) and prints the number of hits (must be 0).
Usage: python -I cr_wording.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import re

WORDS = [r'\bjobs?\b', r'\bagent\b', r'\bhub\b', r'\bbrief\b', r'pull request', r'\bregister\b', r'\breview\b',
         r'\brule\b', r'\bdecision [a-z]\b', r'\bLAC_', r'kept as used', r'\bretained\b', r'\bpreviously\b',
         r'earlier run', r'stay as they are', r'not found', r'not recovered', r'\bworkbook\b', r'\bsheet\b',
         r'\.csv\b', r'\.xlsx\b', r'\.py\b', r'\.yaml\b', chr(0x2014)]
PAT = [(w, re.compile(w, re.I)) for w in WORDS]
files = sorted(M.JOB.glob('*.csv'))   # the scaling table is deleted by this job
hits, scanned = [], 0
for f in files:
    if f.name == 'wording_scan.csv':
        continue
    with open(f, encoding='utf-8') as fh:
        rd = csv.reader(fh)
        head = next(rd, [])
        cols = [i for i, c in enumerate(head) if c.lower() in ('assumption', 'note', 'notes', 'document_basis')]
        for n, row in enumerate(rd, start=2):
            for i, v in enumerate(row):
                if i in cols or v.startswith('ASSUMPTION'):
                    scanned += 1
                    for w, p in PAT:
                        if p.search(v):
                            hits.append([f.name, n, head[i] if i < len(head) else i, w, v[:200]])
for f in sorted(M.JOB.glob('*.md')):
    for n, line in enumerate(open(f, encoding='utf-8'), start=1):
        if chr(0x2014) in line:
            hits.append([f.name, n, 'text', 'em dash', line.strip()[:200]])
with open(M.JOB / 'wording_scan.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['file', 'row', 'column', 'word', 'text'])
    w.writerows(hits)
print(scanned, 'cells scanned,', len(hits), 'hits')
for h in hits[:20]:
    print(h)
