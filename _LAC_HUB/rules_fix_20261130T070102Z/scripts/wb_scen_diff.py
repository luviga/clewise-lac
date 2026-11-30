"""Step 3.1 (origins): every sheet of a model's B1_Scenario_Config.xlsx with a Scenario column; rows of NDC and LTS
matched by their other identifying columns (every text column that is not a value column) and the occurrence order;
a cell that differs between the NDC row and the LTS row is listed (sheet, key, column, ndc, lts).
Also lists rows present in one scenario only.
Usage: python -I wb_scen_diff.py <model path> [<model path> ...] --out <csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import sys
from collections import defaultdict

import openpyxl

args = sys.argv[1:]
out = args[args.index('--out') + 1]
paths = [a for a in args if a != '--out' and a != out]
VALUE_COL = re.compile(r'^(v_\d{4}|\d{4}|y_ini|R20\d\d|L|C|M|Restriction_Type|Logistic|Linear|Value|Values|'
                       r'Exact_Values|Built-in Parameter-Set|Method|Unit|Comment|Comments|Note|Notes|Source|Ref)$', re.I)
rows = []
for p in paths:
    wb = openpyxl.load_workbook(M.ROOT / p / 'B1_Scenario_Config.xlsx', read_only=True, data_only=True)
    for ws in wb.worksheets:
        it = ws.iter_rows(values_only=True)
        try:
            hdr = [str(h).strip() if h is not None else '' for h in next(it)]
        except StopIteration:
            continue
        if 'Scenario' not in hdr:
            continue
        si = hdr.index('Scenario')
        recs = defaultdict(lambda: defaultdict(list))
        for r in it:
            if r is None or all(v is None for v in r):
                continue
            sc = str(r[si]).strip()
            if sc not in ('NDC', 'LTS'):
                continue
            key = tuple((h, str(r[i]).strip()) for i, h in enumerate(hdr)
                        if h and i != si and not VALUE_COL.match(h) and i < len(r)
                        and not isinstance(r[i], (int, float)))
            recs[key][sc].append(r)
        for key, d in recs.items():
            n, l = d.get('NDC', []), d.get('LTS', [])
            ks = '; '.join(f'{h}={v}' for h, v in key if v not in ('None', ''))
            for i in range(max(len(n), len(l))):
                if i >= len(n) or i >= len(l):
                    rows.append(dict(model=p, sheet=ws.title, key=ks, occurrence=i, column='(row)',
                                     ndc='present' if i < len(n) else 'absent', lts='present' if i < len(l) else 'absent'))
                    continue
                for j, h in enumerate(hdr):
                    if j == si or j >= len(n[i]) or j >= len(l[i]):
                        continue
                    a, b = n[i][j], l[i][j]
                    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                        if abs(a - b) <= 1e-12 * max(1, abs(a), abs(b)):
                            continue
                    elif str(a).strip() == str(b).strip():
                        continue
                    rows.append(dict(model=p, sheet=ws.title, key=ks, occurrence=i, column=h, ndc=a, lts=b))
    wb.close()
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'sheet', 'key', 'occurrence', 'column', 'ndc', 'lts'], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
from collections import Counter  # noqa: E402
for k, v in sorted(Counter((r['model'], r['sheet'], r['column']) for r in rows).items()):
    print(k, v)
