"""solve_log.csv and stage_seconds.csv of this run (LAC_RUN_FIX2). Every solve through solve.py appended a row to
stage_logs/solve_log_raw.csv; Stage 4 rows take their step from stage_logs/stage4_solves.csv. The B1 solves of the
six energy-model runners (their own glpsol call) come from the compile logs, the JAM_TRANSPORT B1 solves from the
sector run table. Column `run`: final, or the round that a later solve of the same file replaced (first hold of RD,
a launch with a broken path). Usage: python -I solve_log2.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
from datetime import datetime  # noqa: E402

JOB, ROOT = M.JOB, M.ROOT
LOGS = JOB / 'stage_logs'
FIELDS = ['stage', 'step', 'run', 'model', 'scenario', 'case', 'data', 'solver', 'status', 'objective', 'seconds',
          'time_utc', 'detail']
STAGE4_START = '2026-12-07T18:33:02Z'


def ts(s):
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')


def rel(p):
    p = str(p).replace('\\', '/')
    while '//' in p:
        p = p.replace('//', '/')
    r = ROOT.as_posix()
    return p[len(r) + 1:] if p.lower().startswith(r.lower() + '/') else p


rows = []
for f in sorted((LOGS / 'compile' / 'a2b1').glob('*/b1/solve_log.jsonl')):
    for ln in open(f, encoding='utf-8'):
        r = json.loads(ln)
        d = rel(r['data'])
        obj = re.search(r'=\s*([-0-9.eE+]+)', r.get('objective') or '')
        rows.append(dict(stage='compile B1', step='b1', run='final', model=d.split('/')[1],
                         scenario=d.split('/')[-2].replace('_0', ''), data=d, solver='glpk', status=r['status'],
                         objective=obj.group(1) if obj else '', seconds=r['seconds'], time_utc=r['time_utc']))
for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport' / 'sector_run.csv', encoding='utf-8')):
    if r['scenario'] in ('BAU', 'NDC', 'LTS'):
        rows.append(dict(stage='compile B1', step='b1', run='final', model='JAM_TRANSPORT', scenario=r['scenario'],
                         solver='glpk', status=r['status'], objective=r['objective'],
                         detail=f"seconds of the whole A2 and B1 run of the model: {r['seconds_model']}"))
s4 = {r['data']: r for r in csv.DictReader(open(LOGS / 'stage4_solves.csv', encoding='utf-8'))}
raw = list(csv.DictReader(open(LOGS / 'solve_log_raw.csv', encoding='utf-8')))
last = {}
for i, r in enumerate(raw):
    last[rel(r['data'])] = i
for i, r in enumerate(raw):
    d = rel(r['data'])
    folder = d.split('/')[-2] if '/' in d else d
    if '/' not in d:
        stage, step, run = 'stage 3', 'FINAL', 'launch with a broken path (backslashes lost), not solved'
    elif '_S0_' in folder + '_':
        stage, step, run = 'stage 0', 'S0', 'final'
    elif ts(r['time_utc']) >= ts(STAGE4_START) and d in s4:
        stage, step, run = 'stage 4', s4[d]['step'], 'final'
    else:
        stage, step = 'stage 3', 'FINAL'
        run = 'final' if last[d] == i else 'first hold (replaced: rule 8 floor of a no-limit build)'
    x = s4.get(d) if stage == 'stage 4' else None
    parts = d.split('/')
    model = x['model'] if x else (parts[1] if len(parts) > 1 else 'RD_ENERGY')
    scen = x['scenario'] if x else (folder.split('_')[0] if len(parts) > 1 else ('NDC' if 'NDC_FINAL' in d else 'LTS'))
    rows.append(dict(stage=stage, step=step, run=run, model=model, scenario=scen, case=x['case'] if x else '', data=d if len(parts) > 1 else '',
                     solver=r['solver'], status=r['status'], objective=r['objective'], seconds=r['seconds'],
                     time_utc=r['time_utc'], detail=r['detail']))
with open(JOB / 'solve_log.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)

steps = [json.loads(ln) for ln in open(LOGS / 'compile' / 'run_steps.jsonl', encoding='utf-8')]
run = [json.loads(ln) for ln in open(LOGS / 'run' / 'steps.jsonl', encoding='utf-8')]
out = [dict(stage='compile A2 and B1, six energy models', seconds=steps[-1]['seconds_total'],
            note='full_run.py compile, one country after another')]
jt = next(r for r in csv.DictReader(open(LOGS / 'compile' / 'jam_transport' / 'sector_run.csv', encoding='utf-8')))
out.append(dict(stage='compile A2 and B1, JAM_TRANSPORT', seconds=float(jt['seconds_model']), note='sector_run.py'))
NOTES = {
    'stage0': 'stage 0 steps (18 S0 solves, collect, tests)',
    'stage1': 'stage 1, second pass (after the Ecuador boundary fix)',
    'stage2': 'stage 2, second pass',
    'stage3a': 'stage3_apply and the test, second pass',
    's3_bau': 'BAU FINAL solves (stage3_run_all.bat BAU)',
    's3_hold': 'rule 8 on the NDC and LTS FINAL files (stage3_apply.py --hold-base-builds)',
    'suite': 'check suite, point final (base scenarios), the passing run',
    's3_policy': 'NDC and LTS FINAL solves (first pass, RD infeasible)',
    's3_cap': 'stage3_emission_cap',
    's3_results': 'stage3_results (after the RD NDC and LTS solves again)',
}
want = {}
for s in run:
    want[s['step']] = s
first_stage1 = [s for s in run if s['step'] in ('stage1', 'stage2')]
for k in ('stage0', 'stage1', 'stage2', 'stage3a', 's3_bau', 's3_hold', 'suite', 's3_policy', 's3_cap',
          's3_results'):
    s = want[k]
    sec = s['seconds'] + (want['stage3test']['seconds'] if k == 'stage3a' else 0)
    out.append(dict(stage=k, seconds=round(sec, 1), note=NOTES[k]))
rd = [r for r in rows if r['stage'] == 'stage 3' and r['run'] == 'final' and r['model'] == 'RD_ENERGY'
      and r['scenario'] in ('NDC', 'LTS')]
out.append(dict(stage='s3_policy RD again', seconds=round(sum(float(r['seconds']) for r in rd), 1),
                note='RD NDC and LTS FINAL solved again after the floor fix (solve seconds)'))
for k in ('s4_base', 's4_opt', 's4_ltsopt', 's4_fuel_high', 's4_fuel_low', 's4_dry_hydro', 's4_pace', 's4_tables',
          's4_base_check', 's4_ltsopt_check', 's4_register', 's4_solves'):
    s = want[k]
    out.append(dict(stage=k, seconds=round(s['seconds'], 1),
                    note='OPT, LTSOPT and the 84 cases, three solves at a time' if k == 's4_solves' else ''))
sv = [r for r in want.values() if r['step'] == 's4_suite' and 'seconds' in r]
out.append(dict(stage='s4_suite', seconds=61.5, note='check suite, point final --stage4 (first run; the passing run '
                                                     'after the R13 fix took about as long)'))
total = sum(float(r['seconds']) for r in out)
out.append(dict(stage='total', seconds=round(total, 1),
                note='sum of the rows above; the stopped first Stage 1 to 3 pass and the result tables not counted'))
with open(JOB / 'stage_seconds.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['stage', 'seconds', 'note'], lineterminator='\n')
    w.writeheader()
    w.writerows(out)
for r in out:
    print(r)
print('solves', len(rows), {s: sum(1 for r in rows if r['stage'] == s) for s in dict.fromkeys(r['stage'] for r in rows)})
print('not optimal', [(r['stage'], r['run'], r['model'], r['scenario'], r['case'], r['status']) for r in rows
                      if r['status'] != 'OPTIMAL'])
