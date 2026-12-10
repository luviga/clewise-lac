"""solve_log.csv: one row per solve of this run (B1 compile solves of the runners, JAM_TRANSPORT, Stage 0, Stage 3 first
pass and second pass, Stage 4), repository-relative paths; stage_seconds.csv: wall seconds of each stage from the step
logs of this job (stage_logs/compile/run_steps.jsonl, stage_logs/run/steps.jsonl).
Usage: python -I solve_log3.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import re
from datetime import datetime

ROOT, JOB = M.ROOT, M.JOB
LOGS = JOB / 'stage_logs'
FIELDS = ['stage', 'step', 'model', 'scenario', 'case', 'data', 'solver', 'status', 'objective', 'seconds', 'time_utc',
          'detail']


def rel(p):
    p = re.sub('/+', '/', str(p).replace('\\', '/'))
    root = str(ROOT).replace('\\', '/')
    return p[len(root) + 1:] if p.lower().startswith(root.lower() + '/') else p


def ts(s):
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')


steps = [json.loads(ln) for ln in open(LOGS / 'run' / 'steps.jsonl', encoding='utf-8')]
s3a = [ts(s['start_utc']) for s in steps if s['step'] == 'stage3a']
second_start = s3a[1] if len(s3a) > 1 else s3a[0]
s4_start = min(ts(s['start_utc']) for s in steps if s['step'].startswith('s4_'))

rows = []
for f in sorted((LOGS / 'compile' / 'a2b1').glob('*/b1/solve_log.jsonl')):
    for ln in open(f, encoding='utf-8'):
        r = json.loads(ln)
        d = rel(r['data'])
        obj = re.search(r'=\s*([-0-9.eE+]+)', r.get('objective') or '')
        rows.append(dict(stage='compile B1', step='b1', model=d.split('/')[1], scenario=d.split('/')[-2].replace('_0', ''),
                         data=d, solver='glpk', status=r['status'], objective=obj.group(1) if obj else '',
                         seconds=r['seconds'], time_utc=r['time_utc']))
for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport_compile.csv', encoding='utf-8')):
    rows.append(dict(stage='compile B1', step='b1', model=r['model'].split('/')[-1], scenario=r['scenario'], solver='glpk',
                     status=r['status'], objective=r['objective'],
                     detail=f"seconds of the whole A2 and B1 run of the model: {r['seconds_model']}"))
s4 = {r['data']: r for r in csv.DictReader(open(LOGS / 'stage4_solves.csv', encoding='utf-8'))}
for r in csv.DictReader(open(LOGS / 'solve_log_raw.csv', encoding='utf-8')):
    d = rel(r['data'])
    folder = d.split('/')[-2]
    t = ts(r['time_utc'])
    x = None
    if '_S0_' in folder + '_':
        stage, step = 'stage 0', 'S0'
    elif t > s4_start and d in s4:
        stage, step = 'stage 4', s4[d]['step']
        x = s4[d]
    elif t < second_start:
        stage, step = 'stage 3', 'FINAL first pass (replaced after the rule fix)'
    else:
        stage, step = 'stage 3', 'FINAL'
    parts = d.split('/')
    rows.append(dict(stage=stage, step=step, model=x['model'] if x else parts[1],
                     scenario=x['scenario'] if x else folder.split('_')[0], case=x['case'] if x else '', data=d,
                     solver=r['solver'], status=r['status'], objective=r['objective'], seconds=r['seconds'],
                     time_utc=r['time_utc'], detail=r['detail']))
with open(JOB / 'solve_log.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)

comp = [json.loads(ln) for ln in open(LOGS / 'compile' / 'run_steps.jsonl', encoding='utf-8')]
jt = [r for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport_compile.csv', encoding='utf-8'))]
out = [dict(stage='compile A2 and B1, six energy models', seconds=comp[-1]['seconds_total'],
            note='full_run.py compile, one country after another'),
       dict(stage='compile A2 and B1, JAM_TRANSPORT', seconds=max(int(r['seconds_model']) for r in jt),
            note='sector_run.py, longest of its runs')]


def total(name, which=None):
    ss = [s for s in steps if s['step'] == name]
    if which is not None:
        ss = [ss[which]]
    return round(sum(s['seconds'] for s in ss), 1)


out.append(dict(stage='stage 0', seconds=total('stage0'), note='clean to test, solves included'))
out.append(dict(stage='stage 1 and 2, first pass', seconds=round(total('stage1') + total('stage2'), 1), note=''))
out.append(dict(stage='stage 3 BAU FINAL, first pass', seconds=total('s3_bau', 0), note='replaced after the rule fix'))
out.append(dict(stage='stage 3 NDC and LTS FINAL, first pass', seconds=total('s3_policy', 0), note='replaced after the rule fix'))
out.append(dict(stage='stage 3 BAU FINAL', seconds=total('s3_bau', -1), note='after the rule fix'))
out.append(dict(stage='stage 3 hold (rule 8)', seconds=total('s3_hold', -1), note=''))
out.append(dict(stage='stage 3 NDC and LTS FINAL', seconds=total('s3_policy', -1), note='after the rule fix'))
out.append(dict(stage='stage 3 results', seconds=total('s3_results', -1), note=''))
for n in ('s4_base', 's4_opt', 's4_ltsopt', 's4_fuel_high', 's4_fuel_low', 's4_dry_hydro', 's4_base_check',
          's4_ltsopt_check', 's4_suite'):
    out.append(dict(stage=n.replace('s4_', 'stage 4 '), seconds=total(n), note='apply and prepare' if n in (
        's4_opt', 's4_ltsopt', 's4_fuel_high', 's4_fuel_low', 's4_dry_hydro') else ''))
out.append(dict(stage='stage 4 solves', seconds=total('s4_solves'), note='stage4_run.py, three solves at a time, wall'))
with open(JOB / 'stage_seconds.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['stage', 'seconds', 'note'], lineterminator='\n')
    w.writeheader()
    w.writerows(out)
for r in out:
    print(r)
print('solves', len(rows), {s: sum(1 for r in rows if r['stage'] == s) for s in dict.fromkeys(r['stage'] for r in rows)})
print('not optimal', [(r['stage'], r['model'], r['scenario'], r['case'], r['status']) for r in rows
                      if r['status'] != 'OPTIMAL'])
