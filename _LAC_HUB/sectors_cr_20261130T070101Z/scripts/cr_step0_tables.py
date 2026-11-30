"""Step 0 tables: sector_baseline.csv (status and objective per scenario of the base snapshot, beside LAC_ALIGN's
sector_baseline.csv), emissions_baseline.csv (solved emissions of the CO2e label of each model, or of each CO2e category
label of CR_AFOLU, in kt CO2e: model unit times M.KT_PER_UNIT) and
gate_counts.csv (counts per check of the suite at b1, beside the #20 counts).
Usage: python -I cr_step0_tables.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv

J = M.JOB
UNIT = M.KT_PER_UNIT
align = {}
with open(M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'sector_baseline.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        align[(r['model'].split('/')[-1], r['scenario'])] = r
rows = []
with open(J / 'runs' / 'base' / 'solve_status.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        a = align.get((r['model'], r['scenario']), {})
        same = ''
        if a:
            try:
                same = 'yes' if a['status'] == r['status'] and abs(float(a['objective']) - float(r['objective'])) <= 1e-6 * max(1, abs(float(a['objective']))) else 'no'
            except ValueError:
                same = 'no'
        rows.append([r['model'], r['scenario'], r['status'], r['objective'], a.get('status', 'not run'),
                     a.get('objective', ''), same])
with open(J / 'sector_baseline.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'scenario', 'status', 'objective', 'align_status', 'align_objective', 'same_as_align'])
    w.writerows(rows)
with open(J / 'runs' / 'base' / 'emissions.csv', encoding='utf-8') as fh, \
        open(J / 'emissions_baseline.csv', 'w', newline='', encoding='utf-8') as out:
    w = csv.writer(out, lineterminator='\n')
    w.writerow(['model', 'scenario', 'emission', 'year', 'kt_CO2e'])
    for r in csv.DictReader(fh):
        if r['main_label'] == 'yes':
            w.writerow([r['model'], r['scenario'], r['emission'], r['year'], round(float(r['value']) * UNIT[r['model']], 3)])
REF = {('CR_AFOLU', 'R4'): 187, ('CR_AFOLU', 'R5'): 471, ('CR_IPPU', 'R5'): 96, ('CR_WASTE', 'R5'): 77}
got = {}
with open(J / 'gates_base' / 'gate_summary.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        got[(r['model'], r['check'], r['class'])] = int(r['count'])
with open(J / 'gate_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['point', 'stage', 'model', 'check', 'class', 'count', 'count_in_pr20_run', 'equal'])
    for (m, c, k), n in sorted(got.items()):
        ref = REF.get((m, c), '') if k == 'FAIL' else ''
        w.writerow(['b1', 'baseline', m, c, k, n, ref, ('yes' if ref == n else 'no') if ref != '' else ''])
print('written')
