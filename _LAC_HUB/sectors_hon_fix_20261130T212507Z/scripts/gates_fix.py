"""Step 6 gates of the fix read from the compiled inputs and tables: 6.1 names, 6.2 history, 6.3 LTS equals NDC
through 2035, 6.4 EmissionsPenalty 0 and the same capital, fixed and variable cost in every scenario, 6.6 rule N1
(unscaled_cells.csv all at the model value; no scaling table in inputs/). Writes work/gates_fix.csv
(gate, model, count, note). Usage: python -I gates_fix.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

import pandas as pd

import hon_lib as L

rows = []
for m in L.MODELS:
    d = L.mdir(M.ROOT, m)
    sc = pd.read_excel(d / 'B1_Scenario_Config.xlsx', sheet_name='Scenarios')
    act = sorted(str(x) for x, a in zip(sc['Reference'], sc['Activated']) if str(a).strip().upper() == 'YES')
    folders = sorted(p.name for p in (d / 'B1_Output_Params').iterdir() if p.is_dir())
    bad = [x for x in set(act) | set(folders) | set(sc['Reference'].astype(str)) if x not in ('BAU', 'NDC', 'LTS')]
    rows.append(['6.1 names', m, len(bad), f'activated {act}; compiled folders {folders}'])
    t = {s: L.read_folder(d / 'B1_Output_Params' / s) for s in ('BAU', 'NDC', 'LTS')}
    hist = [k for s in ('NDC', 'LTS') for k, a, b in L.diff(t['BAU'], t[s])
            if (L.year_of(k) or 9999) <= L.HISTORY_END and a is not None]
    rows.append(['6.2 history', m, len(hist), 'keys up to 2024 that BAU holds and NDC or LTS sets differently'])
    hist2 = [k for s in ('NDC', 'LTS') for k, a, b in L.diff(t['BAU'], t[s])
             if (L.year_of(k) or 9999) <= L.HISTORY_END and a is None]
    rows.append(['6.2 history (keys only in a policy scenario)', m, len(hist2),
                 'keys BAU lacks, at the declared default (as at the head)'])
    lts = [k for k, a, b in L.diff(t['NDC'], t['LTS']) if (L.year_of(k) or 0) <= 2035]
    rows.append(['6.3 LTS equals NDC through 2035', m, len(lts), 'differing keys'])
    pen = [(s, k) for s in t for k, v in t[s].items() if k[0] == 'EmissionsPenalty' and v != 0]
    rows.append(['6.4 EmissionsPenalty 0', m, len(pen), 'non-zero values'])
    cost = [k for s in ('NDC', 'LTS') for k, a, b in L.diff(t['BAU'], t[s])
            if k[0] in ('CapitalCost', 'FixedCost', 'VariableCost')]
    rows.append(['6.4 same cost in every scenario', m, len(cost), 'cost keys differing from BAU'])
uc = list(csv.DictReader(open(M.JOB / 'unscaled_cells.csv', encoding='utf-8')))
rows.append(['6.6 rule N1, unscaled cells', 'all', sum(1 for r in uc if 'differs from the model value' in r['check']),
             f'{len(uc)} cells; every one at the value the model held before any factor'])
left = [str(p.relative_to(M.ROOT)) for p in (M.ROOT / 'inputs').rglob('*') if 'scaling' in p.name.lower() and 'hon' in p.name.lower()]
rows.append(['6.6 rule N1, scaling tables in inputs/', 'all', len(left), '; '.join(left)])
L.write_csv(M.JOB / 'work' / 'gates_fix.csv', ['gate', 'model', 'count', 'note'], rows)
for r in rows:
    print(r)
