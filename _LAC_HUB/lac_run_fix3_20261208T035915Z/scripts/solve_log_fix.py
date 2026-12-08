"""solve_log.csv and stage_seconds.csv of this run. Every solve through solve.py appended a row to
stage_logs/solve_log_raw.csv; the Stage 4 rows carry their step from the stage4_run logs (stage4_solves.csv of the
final Stage 4 run, stage4_solves_stopped_run.csv of the base step and of the run stopped for the rounding fix). The
B1 solves of the runners (their own glpsol call) come from the compile logs. Column `run` says which round a solve
belongs to: final, stopped (Stage 4 stopped after two OPT infeasibilities), first LTS-OPT (written before the limit
held in every year). Usage: python -I solve_log_fix.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import re
from datetime import datetime

JOB, ROOT = M.JOB, M.ROOT
LOGS = JOB / 'stage_logs'
FIELDS = ['stage', 'step', 'run', 'model', 'scenario', 'case', 'data', 'solver', 'status', 'objective', 'seconds',
          'time_utc', 'detail']


def ts(s):
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')


def rel(p):
    p = str(p).replace('\\', '/')
    while '//' in p:
        p = p.replace('//', '/')
    r = ROOT.as_posix()
    return p[len(r) + 1:] if p.startswith(r) else p


rows = []
for f in sorted((LOGS / 'compile' / 'a2b1').glob('*/b1/solve_log.jsonl')):
    for ln in open(f, encoding='utf-8'):
        r = json.loads(ln)
        d = rel(r['data'])
        obj = re.search(r'=\s*([-0-9.eE+]+)', r.get('objective') or '')
        rows.append(dict(stage='compile B1', step='b1', run='final', model=d.split('/')[1],
                         scenario=d.split('/')[-2].replace('_0', ''), data=d, solver='glpk', status=r['status'],
                         objective=obj.group(1) if obj else '', seconds=r['seconds'], time_utc=r['time_utc']))
for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport.csv', encoding='utf-8')):
    if r['scenario'] in ('BAU', 'NDC', 'LTS'):
        rows.append(dict(stage='compile B1', step='b1', run='final', model='JAM_TRANSPORT', scenario=r['scenario'],
                         solver='glpk', status=r['status'], objective=r['objective'],
                         detail=f"seconds of the whole A2 and B1 run of the model: {r['seconds_model']}"))
s4 = list(csv.DictReader(open(LOGS / 'stage4_solves.csv', encoding='utf-8')))
s4s = list(csv.DictReader(open(LOGS / 'stage4_solves_stopped_run.csv', encoding='utf-8')))
round2 = ts(open(LOGS / 'run' / 'ltsopt_round2_start.txt').read().strip())
s4_by = {}
for r in s4s + s4:
    s4_by[(r['data'], r['time_utc'])] = r
status = [json.loads(ln) for ln in open(LOGS / 'run' / 'stage_status.jsonl', encoding='utf-8')]
s3 = [s for s in status if s['stage'] == '3' and s['name'] == 'stage3_run_all'][-1]
s3_end = ts(s3['start_utc']).timestamp() + s3['seconds']
final_s4_start = min(ts(r['time_utc']) for r in s4)
for r in csv.DictReader(open(LOGS / 'solve_log_raw.csv', encoding='utf-8')):
    d = rel(r['data'])
    folder = d.split('/')[-2]
    t = ts(r['time_utc'])
    x = s4_by.get((d, r['time_utc']))
    if '_S0_' in folder + '_':
        stage, step, run = 'stage 0', 'S0', 'final'
    elif t.timestamp() <= s3_end:
        stage, step, run = 'stage 3', 'FINAL', 'final'
    else:
        stage = 'stage 4'
        step = x['step'] if x else ('base' if folder.endswith('_0') and 'FINAL' not in folder else '')
        if step == 'base' or (x and x['step'] == 'base'):
            run = 'final'
        elif t < final_s4_start:
            run = 'stopped'
        elif step == 'ltsopt' and t < round2:
            run = 'first LTS-OPT'
        else:
            run = 'final'
    parts = d.split('/')
    model = x['model'] if x else next((p for p in parts if '_' in p and p.split('_')[0].isupper()), parts[1])
    rows.append(dict(stage=stage, step=step, run=run, model=model,
                     scenario=x['scenario'] if x else folder.split('_')[0], case=x['case'] if x else '', data=d,
                     solver=r['solver'], status=r['status'], objective=r['objective'], seconds=r['seconds'],
                     time_utc=r['time_utc'], detail=r['detail']))
with open(JOB / 'solve_log.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)

steps = [json.loads(ln) for ln in open(LOGS / 'compile' / 'run_steps.jsonl', encoding='utf-8')]
jt = sum(int(r['seconds_model']) for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport.csv',
                                                              encoding='utf-8'))) / 17
out = [dict(stage='compile A2 and B1, six energy models (final round)', seconds=steps[-1]['seconds_total'],
            note='full_run.py compile, one country after another; four rounds were compiled, see GAPS'),
       dict(stage='compile A2 and B1, JAM_TRANSPORT', seconds=round(jt, 1), note='sector_run.py, one round')]
for st in ('0', '1', '2', '3'):
    ss = [s for s in status if s['stage'] == st]
    names = {}
    for s in ss:
        names[s['name']] = s  # the last run of each step
    out.append(dict(stage=f'stage {st}', seconds=round(sum(s['seconds'] for s in names.values()), 1),
                    note='last run of each step' + ('; Stage 2 and Stage 3 apply ran twice (rule fix)' if st in '23'
                                                    else '')))


def wall(rs):
    a = min(ts(r['time_utc']).timestamp() - float(r['seconds'] or 0) for r in rs)
    b = max(ts(r['time_utc']).timestamp() for r in rs)
    return round(b - a, 1)


fin = [r for r in s4 if r['step'] != 'ltsopt-limits']
lts2 = [r for r in fin if r['step'] == 'ltsopt' and ts(r['time_utc']) >= round2]
main = [r for r in fin if not (r['step'] == 'ltsopt' and ts(r['time_utc']) >= round2)]
out.append(dict(stage='stage 4 base (JAM_TRANSPORT)', seconds=150, note='stage4_run.py --steps base'))
out.append(dict(stage='stage 4 apply and gates', seconds=290, note='stage4_apply.py opt, ltsopt, cases, pace, base-check, '
                'register, suite (last run)'))
out.append(dict(stage='stage 4 solves', seconds=wall(main), note='OPT, first LTS-OPT and 84 cases, three at a time'))
out.append(dict(stage='stage 4 LTS-OPT again', seconds=wall(lts2), note='the seven LTS-OPT files with the limit in '
                'every year'))
out.append(dict(stage='total', seconds=round(sum(float(r['seconds']) for r in out), 1),
                note='sum of the rows above; checks, result tables and the stopped Stage 4 run not counted'))
with open(JOB / 'stage_seconds.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['stage', 'seconds', 'note'], lineterminator='\n')
    w.writeheader()
    w.writerows(out)
for r in out:
    print(r)
from collections import Counter  # noqa: E402
print(Counter((r['stage'], r['run'], r['status']) for r in rows))
