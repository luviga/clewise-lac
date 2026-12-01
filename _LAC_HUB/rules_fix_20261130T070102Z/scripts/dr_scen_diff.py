"""Compiled inputs that differ between BAU and each other scenario folder of the Dominican Republic sector models.
Usage: python -I dr_scen_diff.py <root> <out.csv> [B1|A2] [model ...]
One row per differing cell: model, folder, scenario, parameter, technology, fuel, emission, year, key, BAU, value."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import csv
import sys
from pathlib import Path

root, out = Path(sys.argv[1]), Path(sys.argv[2])
folder = (sys.argv[3] if len(sys.argv) > 3 else 'B1') + '_Output_Params'
only = sys.argv[4:] or list(M.MODELS)
rows = []
for name in only:
    base = root / M.MODELS[name][0] / folder
    for sd in sorted(p for p in base.iterdir() if p.is_dir() and p.name not in ('BAU', 'Default')):
        for par, k, va, vb in L.diff_folders(base / 'BAU', sd):
            rows.append([name, folder, sd.name, par, L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION'),
                         L.year_of(k), L.fmt_key(k), va, vb])
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'folder', 'scenario', 'parameter', 'technology', 'fuel', 'emission', 'year', 'key', 'BAU',
                'value'])
    w.writerows(rows)
print(len(rows), 'cells ->', out)
