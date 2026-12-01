"""Step 6.5: lts_ndc_sector_cells.csv, every workbook cell step 6 changed (model, sheet, cell, scenario, parameter, set,
set2, year, before, after, NDC value, rule): the difference between the snapshot taken after step 5 and the working
workbook; the NDC value and the rule come from the logs of step6_lts.py. Also lts_ndc_emissions_check.csv (model,
label, year, NDC, LTS before step 6, LTS after, action) from the solved emissions before and after step 6.
Usage: python -I step6_table.py <after step 5 snapshot dir> <before emissions.csv> <after emissions.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402

snap, em_before, em_after = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
S = M.JOB / 'scripts'
MODELS = {'RD_AFOLU': ('DominicanRepublic/RD_AFOLU', 'equal to NDC'), 'RD_IPPU': ('DominicanRepublic/RD_IPPU', 'values'), 'RD_WASTE': ('DominicanRepublic/RD_WASTE', 'values'),
          'ECU_AGR': ('Ecuador/ECU_AGR', 'equal to NDC')}
UNTIL = int(float(LT.controller('lts_equals_ndc_until', '1')))
TOL = GC.thresholds(M.ROOT)['rel_tol']
rules = {}
for f in sorted((M.JOB / 'work').glob('step6_*.csv')):
    if f.name.endswith('_dry.csv'):
        continue
    m = f.stem.replace('step6_', '').replace('_equal_2', '').replace('_equal', '')
    for r in csv.DictReader(open(f, encoding='utf-8')):
        rules[(m, r['sheet'], r['cell'])] = (r['ndc'], r['reason'])
rows = []
for m, (path, action) in MODELS.items():
    now = M.GATES_TMP / f'step6_now_{m}.csv'
    subprocess.run([sys.executable, '-I', str(S / 'wb_snapshot.py'), 'snapshot', str(M.ROOT / path / 'B1_Scenario_Config.xlsx'),
                    str(now)], check=True, capture_output=True)
    d = M.GATES_TMP / f'step6_diff_{m}.csv'
    subprocess.run([sys.executable, '-I', str(S / 'wb_snapshot.py'), 'diff', str(snap / f'{m}.csv'), str(now), str(d), m],
                   check=True, capture_output=True)
    for r in csv.DictReader(open(d, encoding='utf-8')):
        ndc, why = rules.get((m, r['sheet'], r['cell']), ('', ''))
        if not why and MODELS[m][1] == 'equal to NDC':
            # ECU_AGR: rule 6.3 changed no cell, so every step 6 cell of the model is rule 6.4 (the first log of it
            # was overwritten by a dry run; the workbook difference is the record)
            ndc, why = r['after'], 'equal to NDC (6.4)'
        rows.append([m, r['sheet'], r['cell'], r['scenario'], r['parameter'], r['set'].strip(), r['set2'], r['year'],
                     r['before'], r['after'], ndc, why])
with open(M.JOB / 'lts_ndc_sector_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'before', 'after', 'ndc',
                'rule'])
    w.writerows(rows)


def load(f):
    e = defaultdict(float)
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if r['emission'].upper().startswith('CO2E'):
            e[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value'])
    return e


eb, ea = load(em_before), load(em_after)
out = []
for (m, s, lab, y), v in sorted(eb.items()):
    if s != LT.scenario('lts') or y <= UNTIL:
        continue
    n = eb.get((m, LT.scenario('ndc'), lab, y))
    if n is None:
        continue
    after = ea.get((m, s, lab, y), v)
    n_after = ea.get((m, LT.scenario('ndc'), lab, y), n)
    # the action of the model (step 6 acts on a whole model, not on one label)
    act = MODELS[m][1] if m in MODELS else 'none'
    out.append([m, lab, y, n_after, v, after, act])
with open(M.JOB / 'lts_ndc_emissions_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'label', 'year', 'NDC', 'LTS_before_step6', 'LTS_after', 'action'])
    w.writerows(out)
print(len(rows), 'cells;', len(out), 'label-year rows;', sum(1 for r in out if r[5] > r[3] + TOL * abs(r[3])),
      'still above NDC')
