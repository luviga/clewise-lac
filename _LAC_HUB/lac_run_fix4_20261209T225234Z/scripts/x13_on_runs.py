"""Step 4.5 and step 7: check X13 on the solved base runs of the clone (the base scenario of every energy-chain model,
no case): capacity_use.csv written with results_tables.capacity_use_rows (results_tables.extract, so the extract
cache beside each output is read again when it lacks a variable), then gates.results.capacity_bought_without_use.
Writes <folder>/capacity_use.csv and <out.csv> (the X13 rows).
Usage: python -I x13_on_runs.py <folder> <out.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
import results_tables as RT  # noqa: E402
import stage4_apply as S4  # noqa: E402
import stage4_run as R4  # noqa: E402
from gates import config as GC  # noqa: E402
from gates.findings import FIELDS  # noqa: E402
from gates.results import capacity_bought_without_use  # noqa: E402

folder, out = Path(sys.argv[1]), Path(sys.argv[2])
folder.mkdir(parents=True, exist_ok=True)
root = M.ROOT
ctx = dict(last=int(LT.controller('history_end_year')), start=int(LT.controller('scenario_start_year')))
base = LT.scenario('base')
rows = []
for m in S4.models(root):
    data = S4.data_path(root, m, base)
    o = R4.output_of(data)
    if not o.exists():
        print('no output', m['model'], flush=True)
        continue
    ex = RT.extract((str(o), str(data)))
    rows += RT.capacity_use_rows(root, m, base, '', ex, ctx)
    print(m['model'], ex['status'], flush=True)
RT.write(folder / 'capacity_use.csv', rows, ['country', 'model', 'scenario', 'case', 'technology', 'cost_group', 'year',
                                             'total_capacity', 'new_capacity', 'activity_pj', 'capital_cost',
                                             'min_capacity_investment'])
thr = GC.thresholds(root)
x = list(capacity_bought_without_use(root, folder / 'results_summary.csv', dict(point='results', thr=thr, root=root)))
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, FIELDS, lineterminator='\n')
    w.writeheader()
    w.writerows(x)
for r in x:
    print(r['model'], r['technology'], r['year'], r['parameter'], r['values'])
print(len(x), 'X13 rows')
