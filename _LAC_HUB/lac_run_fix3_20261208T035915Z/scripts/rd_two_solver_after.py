"""rd_two_solver_after.csv: Dominican Republic BAU FINAL, GLPK against CPLEX (two_solver_compare.csv of two_solver.py),
every emission label and year of AnnualEmissions (Mt), difference in kt against x3_tolerance (kt).
Usage: python -I rd_two_solver_after.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

sys.path.insert(0, str(M.ROOT))
from gates import config as GC  # noqa: E402

tol = float(GC.thresholds(M.ROOT)['x3_tolerance'])
rows = []
for r in csv.DictReader(open(M.JOB / 'two_solver_compare.csv', encoding='utf-8')):
    if r['variable'] != 'AnnualEmissions':
        continue
    reg, lab, y = r['key'].split(',')
    g, c = float(r['glpk']), float(r['cplex'])
    d = (c - g) * 1000.0
    rows.append(dict(model='RD_ENERGY', scenario='BAU', label=lab, year=int(y), glpk_mt=g, cplex_mt=c,
                     difference_kt=round(d, 6), x3_tolerance_kt=tol, result='pass' if abs(d) <= tol else 'fail'))
rows.sort(key=lambda r: (r['label'], r['year']))
with open(M.JOB / 'rd_two_solver_after.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows,', sum(r['result'] == 'fail' for r in rows), 'fail, largest kt',
      max(abs(r['difference_kt']) for r in rows))
