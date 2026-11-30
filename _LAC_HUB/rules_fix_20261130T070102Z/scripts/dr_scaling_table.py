"""inputs/scenarios/sector_scaling_dr.csv (one row per sector model and target year) and scaling_cells.csv (every
workbook cell the scaling changed) from the final solve of this job.
Usage: python -I dr_scaling_table.py <final run tag> RD_AFOLU=<f> RD_IPPU=<f> RD_WASTE=<f>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import csv
import sys

tag = sys.argv[1]
fac = dict(a.split('=') for a in sys.argv[2:])
TARGET = {'RD_AFOLU': ('DR-SF-AFOLU (DR-T038 + DR-SF-AGR)', 'AFOLU', 2039.24),
          'RD_IPPU': ('DR-SF-IPPU', 'IPPU', 191.71),
          'RD_WASTE': ('DR-SF-WASTE (DR-T040 + DR-T042)', 'Waste', 289.2)}
em = {}
with open(M.JOB / 'runs' / tag / 'emissions.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        if r['main_label'] == 'yes' and r['year'] == '2030':
            em[(r['model'], r['scenario'])] = float(r['value']) * 1000
rows = []
for m, (vid, sector, pub) in TARGET.items():
    f = float(fac[m])
    cut = em[(m, 'BAU')] - em[(m, 'NDC')]
    gap = (cut - pub) / pub * 100
    sent = (f'ASSUMPTION: the NDC measures of {m} are scaled by {f:g} in every year from 2025 to 2050 (one factor, as the '
            f'only published {sector} figure is dated 2030), so that the solved 2030 cut of {M.MODELS[m][4]} against BAU, '
            f'{cut:.2f} kt CO2e, matches the published {pub:g} kt CO2e of the NDC 3.0 (2025, Tabla 5 p.40 to 42) within '
            f'{abs(gap):.2f} percent.')
    rows.append(['Dominican Republic', m, sector, 'NDC', 2030, f, vid, round(cut, 2), pub, round(gap, 3), sent])
out = M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_dr.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['country', 'model', 'sector', 'scenario', 'target_year', 'factor', 'value_id_matched',
                'solved_value_kt_CO2e', 'published_value_kt_CO2e', 'gap_percent', 'assumption'])
    w.writerows(rows)
cells = []
for m in M.MODELS:
    for suffix in ('', '_lts'):
        p = M.JOB / 'work' / f'scaled_{m}{suffix}.csv'
        if p.exists():
            with open(p, encoding='utf-8') as fh:
                for r in csv.DictReader(fh):
                    cells.append([m, r['workbook'], r['sheet'], r['cell'], r['scenario'], r['parameter'], r['set'],
                                  r['year'], r['BAU_value'], r['old_NDC_value'], r['factor'], r['new_value'], r['rule']])
with open(M.JOB / 'scaling_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'workbook', 'sheet', 'cell', 'scenario', 'parameter', 'item', 'year', 'BAU_value',
                'old_NDC_value', 'factor', 'new_value', 'rule'])
    w.writerows(cells)
print(rows)
print(len(cells), 'cells')
