"""Step 5 (second part): the FINAL data files of this run, written by Stage 3 and before their solves, against the
LAC_RUN_FIX2 FINAL files (saved in <tmp>/before), key by key (gates.gmpl parser, defaults applied, relative tolerance
b1_compare_tol, start_year_diff.Reader). Each differing key group gets a category:
  step 2 rule A            power plant activity lower or upper limit in a year after anchor_year (Stages 1 and 2)
  step 2 rule 8 follows    maximum or minimum capacity investment of a scenario other than the base up to
                           scenario_start_year (rule 8 holds the solved BAU builds, which follow from the rule A limits)
  other                    anything else: a failure to find and fix before the solves
Usage: python -I final_vs_before.py <before folder> <out.csv> <summary.csv> [--scenarios S ...] [--folder-suffix _FINAL_0]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import gmpl  # noqa: E402
import start_year_diff as SYD  # noqa: E402

before, out, summ = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
scen = sys.argv[sys.argv.index('--scenarios') + 1:] if '--scenarios' in sys.argv else LT.scenarios()
root = M.ROOT
anchor = int(LT.controller('anchor_year'))
start = int(LT.controller('scenario_start_year'))
base = LT.scenario('base')
PP = tuple(LT.techs('power_plant_prefix'))
ACT = ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit')
INV = ('TotalAnnualMaxCapacityInvestment', 'TotalAnnualMinCapacityInvestment')
rows, counts = [], defaultdict(int)
for m in SYD.models(root):
    if m['kind'] != 'energy':
        continue
    dims = gmpl.model_dims(str(root / m['path'] / 'OSeMOSYS_Model.txt'))
    rd = SYD.Reader(root, m['model'])
    for sc in scen:
        fa = before / m['path'] / 'Executables' / f'{sc}_FINAL_0' / f'{sc}_FINAL_0.txt'
        fb = root / m['path'] / 'Executables' / f'{sc}_FINAL_0' / f'{sc}_FINAL_0.txt'
        if not fa.exists() or not fb.exists():
            rows.append(dict(model=m['model'], scenario=sc, parameter='(file)', key='', first_year='', last_year='',
                             n_keys=0, before='', after='', category='missing file'))
            continue
        da, db = gmpl.read_data(str(fa), dims), gmpl.read_data(str(fb), dims)
        for name, sets in dims.items():
            pa, pb = da.params.get(name), db.params.get(name)
            if pa is None and pb is None:
                continue
            yi = sets.index('YEAR') if 'YEAR' in sets else None
            ti = sets.index('TECHNOLOGY') if 'TECHNOLOGY' in sets else None
            grp = defaultdict(list)
            for k in set(pa.values if pa else {}) | set(pb.values if pb else {}):
                x, z = rd.get(pa, name, k), rd.get(pb, name, k)
                if rd.equal(name, x, z):
                    continue
                y = int(k[yi]) if yi is not None else None
                t = k[ti] if ti is not None else ''
                if name in ACT and t.startswith(PP) and y is not None and y > anchor:
                    cat = 'step 2 rule A'
                elif name in INV and sc != base and y is not None and y <= start:
                    cat = 'step 2 rule 8 follows'
                else:
                    cat = 'other'
                kk = k[:yi] + k[yi + 1:] if yi is not None else k
                grp[(kk, cat)].append((y, x, z))
            for (kk, cat), items in sorted(grp.items(), key=lambda kv: str(kv[0])):
                items.sort(key=lambda t: (t[0] or 0))
                counts[(m['model'], sc, cat)] += len(items)
                rows.append(dict(model=m['model'], scenario=sc, parameter=name, key='|'.join(kk),
                                 first_year=items[0][0], last_year=items[-1][0], n_keys=len(items),
                                 before=f'{items[0][1]:.10g}', after=f'{items[0][2]:.10g}', category=cat))
    print(m['model'], dict((k[1] + ' ' + k[2], v) for k, v in counts.items() if k[0] == m['model']), flush=True)
fields = ['model', 'scenario', 'parameter', 'key', 'first_year', 'last_year', 'n_keys', 'before', 'after', 'category']
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fields, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
with open(summ, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'scenario', 'category', 'keys'])
    for (mo, sc, cat), n in sorted(counts.items()):
        w.writerow([mo, sc, cat, n])
print('groups', len(rows), 'other keys', sum(n for (mo, sc, cat), n in counts.items() if cat == 'other'))
