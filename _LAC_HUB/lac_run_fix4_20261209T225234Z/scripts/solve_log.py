"""solve_log.csv: one row per solve of the run (B1 compile solves of the runners, Stage 0, Stage 3, Stage 4), with
repository-relative paths; stage_seconds.csv: wall seconds and solve seconds of each stage and the total.
Usage: python -I solve_log.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import re
from datetime import datetime, timedelta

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


rows = []
# B1 solves of the six energy-model runners (their own glpsol call)
for f in sorted((LOGS / 'compile' / 'a2b1').glob('*/b1/solve_log.jsonl')):
    for ln in open(f, encoding='utf-8'):
        r = json.loads(ln)
        d = rel(r['data'])
        obj = re.search(r'=\s*([-0-9.eE+]+)', r.get('objective') or '')
        rows.append(dict(stage='compile B1', step='b1', model=d.split('/')[1], scenario=d.split('/')[-2].replace('_0', ''),
                         data=d, solver='glpk', status=r['status'], objective=obj.group(1) if obj else '',
                         seconds=r['seconds'], time_utc=r['time_utc']))
for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport.csv', encoding='utf-8')):
    rows.append(dict(stage='compile B1', step='b1', model=r['model'].split('/')[-1], scenario=r['scenario'], solver='glpk',
                     status=r['status'], objective=r['objective'],
                     detail=f"seconds of the whole A2 and B1 run of the model: {r['seconds_model']}"))
# Stages 0, 3 and 4 through solve.py
s4 = {r['data']: r for r in csv.DictReader(open(LOGS / 'run' / 'stage4' / 'stage4_solves.csv', encoding='utf-8'))
      if r['step'] != 'ltsopt-limits'}
s3_end = ts('2026-12-06T04:43:55Z')
for r in csv.DictReader(open(LOGS / 'solve_log_raw.csv', encoding='utf-8')):
    d = rel(r['data'])
    folder = d.split('/')[-2]
    if '_S0_' in folder + '_':
        stage, step = 'stage 0', 'S0'
    elif d in s4 and ts(r['time_utc']) > s3_end:
        stage, step = 'stage 4', s4[d]['step']
    else:
        stage, step = 'stage 3', 'FINAL'
    x = s4.get(d) if stage == 'stage 4' else None
    parts = d.split('/')
    model = next((p for p in parts if p.isupper() or '_' in p and p.split('_')[0].isupper()), parts[1])
    rows.append(dict(stage=stage, step=step, model=x['model'] if x else model,
                     scenario=x['scenario'] if x else folder.split('_')[0], case=x['case'] if x else '', data=d,
                     solver=r['solver'], status=r['status'], objective=r['objective'], seconds=r['seconds'],
                     time_utc=r['time_utc'], detail=r['detail']))
with open(JOB / 'solve_log.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)

# stage seconds
steps = [json.loads(ln) for ln in open(LOGS / 'compile' / 'run_steps.jsonl', encoding='utf-8')]
status = [json.loads(ln) for ln in open(LOGS / 'run' / 'stage_status.jsonl', encoding='utf-8')]
out = []
c0 = ts(steps[0]['time_utc'])
c1 = ts(steps[-1]['time_utc'])
jt = sum(int(r['seconds_model']) for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport.csv', encoding='utf-8'))
         ) / 3
out.append(dict(stage='compile A2 and B1, six energy models', seconds=steps[-1]['seconds_total'],
                note='full_run.py compile, one country after another'))
out.append(dict(stage='compile A2 and B1, JAM_TRANSPORT', seconds=round(jt, 1), note='sector_run.py'))
for st in ('0', '1', '2', '3'):
    ss = [s for s in status if s['stage'] == st]
    sec = round(sum(s['seconds'] for s in ss), 1)
    note = ''
    if st == '0':
        wait = [s for s in ss if s['name'] == 'stage0_run_all'][0]
        solves = [r for r in rows if r['stage'] == 'stage 0']
        end = max(ts(r['time_utc']) for r in solves)
        solve_wall = (end - ts(wait['start_utc'])).total_seconds()
        sec = round(sec - wait['seconds'] + solve_wall, 1)
        note = (f'stage0_run_all counted to its last solve ({solve_wall:.0f} s); the batch then waited on its final '
                f'pause until stopped ({wait["seconds"] - solve_wall:.0f} s, not counted)')
    out.append(dict(stage=f'stage {st}', seconds=sec, note=note))
s4r = list(csv.DictReader(open(LOGS / 'run' / 'stage4' / 'stage4_solves.csv', encoding='utf-8')))
apply = list(csv.DictReader(open(LOGS / 'run' / 'stage4' / 'stage4_apply_log.csv', encoding='utf-8')))
start = min(ts(r['time_utc']) - timedelta(seconds=float(r['seconds'] or 0)) for r in s4r)
end = max(ts(r['time_utc']) for r in s4r)
gaps = 0.0
srt = sorted(s4r, key=lambda r: ts(r['time_utc']))
for a, b in zip(srt, srt[1:]):
    g = (ts(b['time_utc']) - timedelta(seconds=float(b['seconds'] or 0)) - ts(a['time_utc'])).total_seconds()
    if g > 600:
        gaps += g
out.append(dict(stage='stage 4 apply', seconds=8, note='stage4_apply.py opt, ltsopt, cases'))
out.append(dict(stage='stage 4 solves', seconds=round((end - start).total_seconds() - gaps, 1),
                note='stage4_run.py, three solves at a time; first solve start to last solve end'
                     + (f' less {gaps:.0f} s between launches' if gaps else '')))
total = sum(float(r['seconds']) for r in out)
out.append(dict(stage='total', seconds=round(total, 1), note='sum of the rows above; checks and result tables not counted'))
with open(JOB / 'stage_seconds.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['stage', 'seconds', 'note'], lineterminator='\n')
    w.writeheader()
    w.writerows(out)
for r in out:
    print(r)
print('solves', len(rows), {s: sum(1 for r in rows if r['stage'] == s) for s in dict.fromkeys(r['stage'] for r in rows)})
print('not optimal', [(r['stage'], r['model'], r['scenario'], r['case'], r['status']) for r in rows
                      if r['status'] != 'OPTIMAL'])
