"""Step 2: the two-solver test on one model, through solve.py.

The model file and data file are copied to <folder> beforehand. Each solver is chosen by a copy of
config/execution/solver.csv in <folder> whose solver cell names it. Writes two_solver_test.csv (status, objective,
seconds of each solver, the gate) and two_solver_compare.csv (variable, key, glpk, cplex, difference; every key
that either solver gives, largest differences first) in the job folder.

Usage: py -I two_solver.py <folder> <model file name> <data file name>
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import solve as SV  # noqa: E402
from stage3_results import parse_glpk_output  # noqa: E402

VARS = ['AnnualEmissions', 'TotalCapacityAnnual', 'NewCapacity', 'ProductionByTechnologyAnnual']
folder = Path(sys.argv[1])
model, data = folder / sys.argv[2], folder / sys.argv[3]
env = M.solver_env()
env['LAC_SOLVE_LOG'] = str(folder / 'solve_log.csv')
table = list(csv.DictReader(open(SV.TABLE, encoding='utf-8')))
tol = float(SV.read_table()['two_solver_objective_rel_tol'])
res = {}
for solver in ('glpk', 'cplex'):
    t = folder / f'solver_{solver}.csv'
    with open(t, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, ['key', 'value', 'basis'], lineterminator='\n')
        w.writeheader()
        for r in table:
            w.writerow(dict(r, value=solver) if r['key'] == 'solver' else r)
    out = folder / f'{data.stem}_{solver}_output.txt'
    found = shutil.which(solver if solver == 'cplex' else 'glpsol', path=env['PATH']) is not None
    t0 = time.time()
    if found:
        with open(folder / f'{solver}_stdout.txt', 'w', encoding='utf-8') as fh:
            rc = subprocess.call([sys.executable, '-I', str(M.ROOT / 'solve.py'), '-m', str(model), '-d', str(data),
                                  '-o', str(out), '--table', str(t)], stdout=fh, stderr=subprocess.STDOUT, env=env)
    else:
        rc = None
    sec = round(time.time() - t0, 1)
    status, obj = SV.header_of(out) if found else ('solver not found', '')
    res[solver] = dict(solver=solver, found='yes' if found else 'no', exit=rc, status=status, objective=obj,
                       seconds=sec, out=out)
    print(solver, res[solver], flush=True)

g, c = res['glpk'], res['cplex']
diff = ''
ok = c['found'] == 'yes' and c['status'] == 'OPTIMAL' and g['status'] == 'OPTIMAL'
if ok:
    og, oc = float(g['objective']), float(c['objective'])
    diff = abs(oc - og) / abs(og) if og else abs(oc - og)
    ok = diff <= tol
J = M.JOB
with open(J / 'two_solver_test.csv', 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['solver', 'found', 'status', 'objective', 'seconds', 'objective_rel_difference', 'tolerance', 'gate'])
    for s in ('glpk', 'cplex'):
        r = res[s]
        w.writerow([s, r['found'], r['status'], r['objective'], r['seconds'],
                    '' if diff == '' else f'{diff:.3e}', tol, 'pass' if ok else 'fail'])
print('gate', 'pass' if ok else 'fail', diff)

if g['status'] == 'OPTIMAL' and c['status'] == 'OPTIMAL':
    pg = parse_glpk_output(g['out'], VARS)
    pc = parse_glpk_output(c['out'], VARS)
    rows = []
    for v in VARS:
        a = {k: x for k, x in pg[v]}
        b = {k: x for k, x in pc[v]}
        for k in sorted(set(a) | set(b)):
            x, y = a.get(k, 0.0), b.get(k, 0.0)
            rows.append([v, ','.join(k), x, y, y - x])
    rows.sort(key=lambda r: -abs(r[4]))
    with open(J / 'two_solver_compare.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['variable', 'key', 'glpk', 'cplex', 'difference'])
        w.writerows(rows)
    n = sum(1 for r in rows if abs(r[4]) > 1e-6 * max(1.0, abs(r[2])))
    print('keys', len(rows), 'differing beyond 1e-6 relative', n)
