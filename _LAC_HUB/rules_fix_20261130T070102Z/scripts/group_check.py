"""Step 3.3: the class shares of a fleet group still respect the group in every year. For each model, scenario, group
(A1_Outputs/A-O_Fleet_Groups.pickle) and year: the sum of the shares of the classes whose Tech_Adoption row carries a
minimum (Min or Min/Max) is at most 1 (plus 1e-6); when every class of the group carries a maximum (Max or Min/Max),
the sum of their shares is at least 1. Shares from a ta_dump.py file of the compile to check.
Usage: python -I group_check.py <dump folder> <out.csv> [model ...]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import pickle
import sys
from pathlib import Path

import openpyxl

dump_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
only = sys.argv[3:]
MODELS = {'CR_ENERGY': 'CostaRica/CR_ENERGY/t1_confection', 'RD_ENERGY': 'DominicanRepublic/RD_ENERGY',
          'GUA_ENERGY': 'Guatemala/GUA_ENERGY', 'HON_ENERGY': 'Honduras/HON_ENERGY', 'JAM_TRANSPORT': 'Jamaica/JAM_TRANSPORT'}
rows = []
for name, path in MODELS.items():
    if only and name not in only:
        continue
    groups = pickle.load(open(M.ROOT / path / 'A1_Outputs' / 'A-O_Fleet_Groups.pickle', 'rb'))
    wb = openpyxl.load_workbook(M.ROOT / path / 'B1_Scenario_Config.xlsx', read_only=True, data_only=True)
    it = wb['Tech_Adoption'].iter_rows(values_only=True)
    h = list(next(it))
    restr = {}
    for r in it:
        if r[h.index('Scenario')] in ('NDC', 'LTS'):
            restr.setdefault((r[h.index('Scenario')], str(r[h.index('Tech_Set')])), str(r[h.index('Restriction_Type')]))
    wb.close()
    shares = {}
    for ln in open(dump_dir / f'{name}.jsonl', encoding='utf-8'):
        d = json.loads(ln)
        shares[(d['scenario'], d['set'])] = dict(zip(d['years'], d['shift']))
    for sc in ('NDC', 'LTS'):
        for g, classes in groups.items():
            mins = [c for c in classes if restr.get((sc, c), '') in ('Min', 'Min/Max') and (sc, c) in shares]
            maxs = [c for c in classes if restr.get((sc, c), '') in ('Max', 'Min/Max') and (sc, c) in shares]
            years = sorted({y for c in mins + maxs for y in shares[(sc, c)]})
            for y in years:
                smin = sum(shares[(sc, c)][y] for c in mins)
                if smin > 1 + 1e-6:
                    rows.append(dict(model=name, scenario=sc, group=g, year=y, check='sum of minimum shares above 1',
                                     value=round(smin, 6), classes='|'.join(mins)))
                if maxs and len(maxs) == len(classes):
                    smax = sum(shares[(sc, c)][y] for c in maxs)
                    if smax < 1 - 1e-6:
                        rows.append(dict(model=name, scenario=sc, group=g, year=y, check='sum of maximum shares below 1',
                                         value=round(smax, 6), classes='|'.join(maxs)))
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'group', 'year', 'check', 'value', 'classes'],
                       lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'group-years outside the limits ->', out)
