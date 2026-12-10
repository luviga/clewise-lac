"""Step 6 end and step 7: after every solve, from the final state of all models (reused or not): results_tables.py into
the job folder (with the pace table of this run), the results point of the suite (X1 to X13), final_vs_before.csv (the
three comparison tables joined), solve_log.csv and stage_seconds.csv, after_values.csv and before_after.csv,
expected_values.csv, base_vs_fix3.csv, join_tables.csv, x13_after.csv (the X13 rows of the results point) and
gate_counts.csv. One JSON line per step in stage_logs/run/steps.jsonl.
Usage: python -I after_solves.py <LAC_RUN_FIX3 job folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import datetime
import json
import os
import subprocess
import sys
import time

JOB, ROOT = M.JOB, M.ROOT
fix3 = sys.argv[1]
S = JOB / 'scripts'
PY = [M.ANACONDA, '-I']
LOG = JOB / 'stage_logs' / 'run'
env = dict(os.environ, PYTHONIOENCODING='utf-8')
STEPS = [
    ('results_tables', PY + ['results_tables.py', str(JOB), '--jobs', '3', '--pace', str(JOB / 'pace_limits_by_group.csv')]),
    ('results_point', PY + ['gates', '--point', 'results', '--results-file', str(JOB / 'results_summary.csv'), '--out',
                            str(JOB / 'gates_results')]),
    ('solve_log', PY + [str(S / 'solve_log4.py')]),
    ('after_values', PY + [str(S / 'values_table.py'), str(JOB / 'results_summary.csv'), str(JOB / 'results_runs.csv'),
                           str(JOB / 'after_values.csv')]),
    ('before_after', PY + [str(S / 'before_after.py'), str(JOB)]),
    ('expected_values', PY + [str(S / 'expected_values4.py'), fix3]),
    ('gate_counts', PY + [str(S / 'gate_counts4.py'), fix3]),
]
start = sys.argv[sys.argv.index('--from') + 1] if '--from' in sys.argv else None
go = start is None
for name, cmd in STEPS:
    go = go or name == start
    if not go:
        continue
    t0 = time.time()
    su = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with open(LOG / f'after_{name}.log', 'w', encoding='utf-8', newline='\n') as fh:
        r = subprocess.run(cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
    rec = dict(step=name, start_utc=su, seconds=round(time.time() - t0, 1), exit=r.returncode)
    with open(LOG / 'steps.jsonl', 'a', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
    if name == 'results_point':
        rows = list(csv.DictReader(open(JOB / 'gates_results' / 'gate_results.csv', encoding='utf-8')))
        with open(JOB / 'x13_after.csv', 'w', newline='', encoding='utf-8') as fh:
            x = [r_ for r_ in rows if r_['check'] == 'X13']
            w = csv.DictWriter(fh, list(rows[0]) if rows else ['check'], lineterminator='\n')
            w.writeheader()
            w.writerows(x)
        print('X13 rows', len(x), flush=True)
# final_vs_before.csv: the three comparison tables joined, with the point of each
out = []
for tag, f in (('stage 3 apply', 'final_vs_before_stage3.csv'), ('after rule 8', 'final_vs_before_hold.csv'),
               ('stage 4', 'final_vs_before_stage4.csv')):
    for r in csv.DictReader(open(JOB / f, encoding='utf-8')):
        out.append(dict(point=tag, **r))
with open(JOB / 'final_vs_before.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(out[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(out)
print('final_vs_before.csv', len(out), flush=True)
