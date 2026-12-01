"""Step 6.11 of LAC_SECTORS_GUA_FIX (from gua_wording.py of the original job): scan the sentences and notes this job wrote into its tables and the regenerated register for the words an ASSUMPTION sentence or note must
not use (process words, file names), and every file of the job and the register for em dashes. Writes wording_scan.csv (table, row, column, finding; one summary row per table when clean).
Usage: python -I fix_wording.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import machine as M  # noqa: E402
import csv
import re

WORDS = [r'\bjobs?\b', r'\bagent\b', r'\bhub\b', r'\bbrief\b', r'pull request', r'\bregister\b', r'\breview\b',
         r'\brule\b', r'\bdecision [a-z]\b', r'LAC_', r'kept as used', r'\bretained\b', r'\bpreviously\b', r'earlier run',
         r'stay as they are', r'not found', r'not recovered', r'\bworkbook\b', r'\bsheet\b', r'\.csv\b', r'\.xlsx\b',
         r'\.py\b', r'\.yaml\b']
TABLES = [(M.ORIG_JOB / 'scenario_difference_register.csv', ['policy_measure', 'source']),
          (M.JOB / 'published_totals_comparison.csv', ['document_basis', 'model_quantity', 'document_reference']),
          (M.JOB / 'published_totals_inputs.csv', ['document_basis', 'model_quantity_definition', 'document_reference']),
          (M.JOB / 'sector_targets_check.csv', ['quantity']),
          (M.JOB / 'lts_ndc_groups.csv', ['why_these_rows_move_together'])]
rows = []
for path, cols in TABLES:
    n = 0
    for i, r in enumerate(csv.DictReader(open(path, encoding='utf-8')), start=2):
        for c in cols:
            txt = r.get(c) or ''
            for wd in WORDS:
                if re.search(wd, txt, re.I):
                    rows.append([path.name, i, c, f'word {wd}: {txt[:80]}'])
                    n += 1
    if not n:
        rows.append([path.name, '', ','.join(cols), 'clean'])
dash = 0
for p in list(M.JOB.rglob('*')) + [M.ORIG_JOB / 'scenario_difference_register.csv']:
    if p.is_file() and p.suffix in ('.md', '.csv', '.py', '.txt') and 'downloads' not in p.parts:
        if chr(0x2014) in p.read_text(encoding='utf-8', errors='replace'):
            rows.append([str(p.relative_to(M.ROOT)), '', '', 'em dash'])
            dash += 1
if not dash:
    rows.append(['all job files', '', '', 'no em dash'])
with open(M.JOB / 'wording_scan.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['table', 'row', 'column', 'finding'])
    w.writerows(rows)
for r in rows:
    print(*r)
