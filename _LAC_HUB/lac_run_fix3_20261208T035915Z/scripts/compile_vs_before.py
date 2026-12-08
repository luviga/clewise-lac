"""Step 8: the compiled files of this job against the LAC_RUN_FIX compiled files (categories of LAC_RUN_FIX2 below), key by key (gates.gmpl parser, defaults
applied, relative tolerance b1_compare_tol). Both sides with the pipeline rules of scenario_rules.py applied (the
LAC_RUN files were left that way by its Stage 0; this job's files are copied to <new folder> and the rules applied
there first by the caller). JAM_TRANSPORT, which scenario_rules.py does not process, is compared as compiled.

Each differing key gets a category:
  start year         NDC or LTS, a year after history_end_year and at or before scenario_start_year (allowed)
  line restart       NDC or LTS, a year after scenario_start_year: a measure line that now starts at the start year
                     (step 2.3); listed with the year range so the review can see it ends at the next published year
  other              anything else (BAU, history years): a failure to find and fix
Usage: python -I compile_vs_before.py <before folder> <new folder> <out.csv> <summary.csv>"""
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

before, new, out, summ = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
root = M.ROOT
s = int(LT.controller('scenario_start_year'))
last = int(LT.controller('history_end_year'))
rows, counts = [], defaultdict(int)
# LAC_RUN_FIX2: only the keys of steps 1, 3 and 4 may differ; on compiled files (after scenario_rules.py) that is the
# route rule B of step 3 (steps 1 and 4 act in Stages 0 to 2); anything else is a failure to find
ROUTES = defaultdict(set)
rf = root / 'config' / 'scenarios' / 'rules' / 'route_rules.csv'
if rf.exists():
    for r in csv.DictReader(open(rf, encoding='utf-8')):
        ROUTES[r['model']].add(r['technology'])
for m in SYD.models(root):
    dims = gmpl.model_dims(str(root / m['path'] / 'OSeMOSYS_Model.txt'))
    rd = SYD.Reader(root, m['model'])
    for sc in LT.scenarios():
        fa = before / m['path'] / 'Executables' / f'{sc}_0' / f'{sc}_0.txt'
        fb = new / m['path'] / 'Executables' / f'{sc}_0' / f'{sc}_0.txt'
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
            grp = defaultdict(list)
            for k in set(pa.values if pa else {}) | set(pb.values if pb else {}):
                x, z = rd.get(pa, name, k), rd.get(pb, name, k)
                if rd.equal(name, x, z):
                    continue
                y = int(k[yi]) if yi is not None else None
                ti = sets.index('TECHNOLOGY') if 'TECHNOLOGY' in sets else None
                t = k[ti] if ti is not None else ''
                if t in ROUTES.get(m['path'], set()) and name.startswith('TotalTechnologyAnnualActivity'):
                    cat = 'step 3 route rule B'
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
print('groups', len(rows))
