"""Step 5.5: before LTSOPT is solved, each LTSOPT file holds the solved LTS emissions of its label and year in every
year after scenario_start_year (AnnualEmissionLimit of the energy_cap labels, rounded up at the sixth significant
digit; LAC_RUN_FIX), read from the solved LTS output of this
run with stage4_apply.lts_emissions (the reader ltsopt-limits uses). A model of kind transport has no energy_cap
label: its LTSOPT file keeps the no-limit value, recorded as such.
Writes ltsopt_limits_check.csv (model, country, label, year, solved LTS emissions, LTSOPT limit, difference, result).
Usage: python -I ltsopt_check.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

last = int(LT.controller('scenario_start_year'))  # LAC_RUN_FIX: limits after the start year
cat = S4.catalogue(ROOT)
rows = []
for m in S4.models(ROOT):
    f = S4.out_path(ROOT, m, cat['lts_optimal']['scenario'])
    df = S4.DataFile(f)
    cells = df.cells('AnnualEmissionLimit')
    if m['kind'] != 'energy':
        for (r, lab, y), (_, _, v) in sorted(cells.items()):
            if int(y) > last:
                rows.append(dict(model=m['model'], country=m['country'], label=lab, year=y, solved_lts='',
                                 ltsopt_limit=v, difference='', result='no energy_cap label: no-limit value kept'))
        if not any(int(k[2]) > last for k in cells):
            rows.append(dict(model=m['model'], country=m['country'], label='', year='', solved_lts='',
                             ltsopt_limit=f'default {df.default("AnnualEmissionLimit")}', difference='',
                             result='no energy_cap label: no limit row, the no-limit default applies'))
        continue
    lts = S4.data_path(ROOT, m, cat['lts']['scenario'])
    out = lts.with_name(lts.stem + '_output.txt')
    labels = S4.ltsopt_labels(m['country'])
    em = S4.lts_emissions(out, df.region, labels)
    for lab in labels:
        for y in df.years:
            if int(y) <= last:
                continue
            solved = em.get((lab, int(y)), 0.0)
            want = S4.solved_ceiling(solved)
            got = cells.get((df.region, lab, y), (None, None, None))[2]
            d = None if got is None else got - want
            rows.append(dict(model=m['model'], country=m['country'], label=lab, year=y, solved_lts=solved,
                             ltsopt_limit='' if got is None else got, difference='' if d is None else round(d, 9),
                             result='equal, rounded up' if d is not None and abs(got - want) <= 1e-9 and got >= solved else 'differs'))
with open(JOB / 'ltsopt_limits_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
from collections import Counter  # noqa: E402
print(Counter((r['model'], r['result']) for r in rows))
