"""REPORT helper: compiled LTS class shares (activity lower limit of the class over lower_security_factor x the lower
limit of its group, gates.targets.ta_share) in 2030, 2035, 2040 and 2050, baseline against this job, for every class
whose LTS Tech_Adoption row this job changed (lts_ndc_cells.csv), with the NDC share of the same years.
Writes work/lts_shares_report.csv and prints a Markdown table.
Usage: py -I share_table.py <baseline root>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402
from gates.targets import _lsf, ta_share  # noqa: E402
from gates.view import View  # noqa: E402

base = Path(sys.argv[1])
thr = GC.thresholds(M.ROOT)
lsf = _lsf()
PATH = {'CR_ENERGY': 'CostaRica/CR_ENERGY/t1_confection', 'RD_ENERGY': 'DominicanRepublic/RD_ENERGY',
        'GUA_ENERGY': 'Guatemala/GUA_ENERGY', 'HON_ENERGY': 'Honduras/HON_ENERGY', 'JAM_TRANSPORT': 'Jamaica/JAM_TRANSPORT'}
classes = {}
for r in csv.DictReader(open(M.JOB / 'lts_ndc_cells.csv', encoding='utf-8')):
    if r['sheet'] == 'Tech_Adoption' and r['model'] in PATH:
        classes.setdefault(r['model'], set()).add(r['tech'])
YEARS = ('2030', '2035', '2040', '2050')
rows = []
for name, cls in classes.items():
    p = PATH[name]
    dims = gmpl.model_dims(str(M.ROOT / p / 'OSeMOSYS_Model.txt'))

    def view(root, s):
        d = gmpl.read_data(str(root / p / 'Executables' / f'{s}_0' / f'{s}_0.txt'), dims)
        return View(d, d.sets['REGION'][0], thr)
    vb, va, vn = view(base, 'LTS'), view(M.ROOT, 'LTS'), view(M.ROOT, 'NDC')
    for c in sorted(cls):
        def sh(v):
            out = []
            for y in YEARS:
                x = ta_share(v, c, y, lsf)
                out.append('' if x is None else round(x, 4))
            return out
        b, a, n = sh(vb), sh(va), sh(vn)
        rows.append(dict(model=name, technology=c, **{f'before_{y}': x for y, x in zip(YEARS, b)},
                         **{f'after_{y}': x for y, x in zip(YEARS, a)}, **{f'ndc_{y}': x for y, x in zip(YEARS, n)}))
with open(M.JOB / 'work' / 'lts_shares_report.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('| Model | Class | LTS before 2030 / 2035 / 2040 / 2050 | LTS after 2030 / 2035 / 2040 / 2050 | NDC 2030 / 2035 / 2040 / 2050 |')
print('|---|---|---|---|---|')
for r in rows:
    f = lambda k: ' / '.join(str(r[f'{k}_{y}']) for y in YEARS)  # noqa: E731
    print(f"| {r['model']} | {r['technology']} | {f('before')} | {f('after')} | {f('ndc')} |")
