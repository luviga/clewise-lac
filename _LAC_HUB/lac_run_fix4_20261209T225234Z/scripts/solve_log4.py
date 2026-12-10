"""solve_log.csv: one row per Stage 3 and Stage 4 run of this job: the solves (stage_logs/solve_log_raw.csv, written by
solve.py) and the runs reused from LAC_RUN_FIX3 (stage_logs/reused.csv, data file byte for byte the file that run
solved, output in place; status reused), repository-relative paths. A run solved after a first solve of the same data
file is marked in the detail column; the Guatemala solves before the second pass (gua_chain.py, steps g2_*) are marked
as the first pass, replaced after the rule K fix. stage_seconds.csv: wall seconds of each step from stage_logs/run/steps.jsonl.
Usage: python -I solve_log4.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import re
from collections import Counter

ROOT, JOB = M.ROOT, M.JOB
LOGS = JOB / 'stage_logs'
FIELDS = ['stage', 'step', 'model', 'scenario', 'case', 'data', 'solver', 'status', 'objective', 'seconds', 'time_utc',
          'detail']
STAGE3 = {'BAU', 'NDC', 'LTS'}
CASES = ('fuel_high', 'fuel_low', 'dry_hydro')
MODEL = {'CR_ENERGY': 'CR_ENERGY', 'RD_ENERGY': 'RD_ENERGY', 'ECU_Energy': 'ECU_Energy', 'GUA_ENERGY': 'GUA_ENERGY',
         'HON_ENERGY': 'HON_ENERGY', 'JAM_ENERGY': 'JAM_ENERGY', 'JAM_TRANSPORT': 'JAM_TRANSPORT'}


def rel(p):
    p = re.sub('/+', '/', str(p).replace('\\', '/'))
    root = str(ROOT).replace('\\', '/')
    return p[len(root) + 1:] if p.lower().startswith(root.lower() + '/') else p


def parse(d):
    """(stage, model, scenario, case) of a repository-relative data file path."""
    parts = d.split('/')
    model = next((x for x in parts if x in MODEL), parts[1])
    folder = parts[-2]
    name = folder[:-len('_FINAL_0')] if folder.endswith('_FINAL_0') else folder[:-len('_0')]
    case = next((c for c in CASES if name.endswith('_' + c)), '')
    scen = name[:-len(case) - 1] if case else name
    stage = 'stage 3' if (scen in STAGE3 and not case and folder.endswith('_FINAL_0')) else \
        ('stage 4 base' if not folder.endswith('_FINAL_0') else 'stage 4')
    return stage, model, scen, case


steps0 = [json.loads(ln) for ln in open(LOGS / 'run' / 'steps.jsonl', encoding='utf-8')]
second = min((s['start_utc'] for s in steps0 if s['step'].startswith('g2_')), default='9999')
rows = []
seen = Counter()
raw = list(csv.DictReader(open(LOGS / 'solve_log_raw.csv', encoding='utf-8'))) if (LOGS / 'solve_log_raw.csv').exists() \
    else []
for r in raw:
    d = rel(r['data'])
    st, mo, sc, case = parse(d)
    seen[d] += 1
    first = mo == 'GUA_ENERGY' and r.get('time_utc', '') < second
    rows.append(dict(stage=st, step='first pass, replaced after the rule K fix' if first else 'solve', model=mo,
                     scenario=sc, case=case, data=d, solver=r.get('solver', ''),
                     status=r.get('status', ''), objective=r.get('objective', ''), seconds=r.get('seconds', ''),
                     time_utc=r.get('time_utc', ''),
                     detail=(r.get('detail') or '') + ('; solved again' if seen[d] > 1 else '')))
if (LOGS / 'reused.csv').exists():
    for r in csv.DictReader(open(LOGS / 'reused.csv', encoding='utf-8')):
        st, mo, sc, case = parse(r['data_file'])
        rows.append(dict(stage=st, step='reused', model=mo, scenario=sc, case=case, data=r['data_file'], solver='',
                         status='reused', objective='', seconds='', time_utc=r['time_utc'],
                         detail='data file byte for byte the LAC_RUN_FIX3 file; output of LAC_RUN_FIX3 in place'))
rows.sort(key=lambda r: (r['time_utc'], r['data']))
with open(JOB / 'solve_log.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)

steps = [json.loads(ln) for ln in open(LOGS / 'run' / 'steps.jsonl', encoding='utf-8')]
out = []
for s in steps:
    out.append(dict(step=s['step'], start_utc=s['start_utc'], seconds=s['seconds'], exit=s['exit']))
with open(JOB / 'stage_seconds.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['step', 'start_utc', 'seconds', 'exit'], lineterminator='\n')
    w.writeheader()
    w.writerows(out)
print('solve_log.csv', len(rows), dict(Counter((r['stage'], r['status']) for r in rows)))
print('not optimal or reused', [(r['stage'], r['model'], r['scenario'], r['case'], r['status']) for r in rows
                                if r['status'] not in ('OPTIMAL', 'reused')])
