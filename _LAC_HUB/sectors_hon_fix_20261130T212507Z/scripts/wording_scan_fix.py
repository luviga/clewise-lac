"""Step 8.8: wording scan. Every ASSUMPTION sentence in the tables this job wrote (the CSV files of the fix folder and the
regenerated scenario_difference_register.csv of the original job folder) is checked against the word list of the brief (section 2); every file this
job wrote is checked for the em dash. Writes wording_scan.csv (file, row, column, words found, text).
Usage: python -I wording_scan_fix.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re

import hon_lib as L

WORDS = [r'\bjobs?\b', r'\bagents?\b', r'\bhub\b', r'\bbrief\b', r'pull request', r'\bregister\b', r'\breview\b',
         r'\brules?\b', r'\bdecision [a-z]\b', r'\bLAC_', 'kept as used', r'\bretained\b', r'\bpreviously\b',
         'earlier run', 'stay as they are', 'not found', 'not recovered', r'\bworkbook\b', r'\bsheet\b', r'\.csv\b',
         r'\.xlsx\b', r'\.py\b', r'\.yaml\b']
DASH = chr(0x2014)
REG = M.JOB.parent / 'sectors_hon_20261130T070115Z' / 'scenario_difference_register.csv'
files = sorted(M.JOB.glob('*.csv')) + [REG]
rows, n_ass = [], 0
for f in files:
    with open(f, encoding='utf-8', newline='') as fh:
        for i, r in enumerate(csv.reader(fh)):
            for j, cell in enumerate(r):
                if 'ASSUMPTION' not in cell:
                    continue
                n_ass += 1
                hits = [w for w in WORDS if re.search(w, cell, flags=re.I)]
                rows.append([f.relative_to(M.ROOT).as_posix(), i + 1, j + 1, '; '.join(hits) or 'none', cell])
dash = []
for f in list(M.JOB.rglob('*')) + [REG, M.JOB.parent / 'sectors_hon_20261130T070115Z' / 'REPORT_LAC_SECTORS_HON_20261130T070115Z.md']:
    if f.is_file() and f.suffix in ('.md', '.csv', '.py', '.json') and 'downloads' not in f.parts:
        if DASH in f.read_text(encoding='utf-8', errors='replace'):
            dash.append(f.relative_to(M.ROOT).as_posix())
for d in dash:
    rows.append([d, '', '', 'em dash', ''])
L.write_csv(M.JOB / 'wording_scan.csv', ['file', 'row', 'column', 'words_found', 'text'], rows)
bad = [r for r in rows if r[3] != 'none']
print(n_ass, 'ASSUMPTION sentences;', len(bad), 'with a listed word or an em dash')
for r in bad:
    print(r[:4])
