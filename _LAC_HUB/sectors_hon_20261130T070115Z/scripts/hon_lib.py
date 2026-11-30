"""Shared helpers of the LAC_SECTORS_HON job scripts: model folders, keyed reading of a compiled parameter folder
(A2_Output_Params/<scenario> or B1_Output_Params/<scenario>) with the Scenario column dropped, and comparison of two
such tables. A key is (parameter file stem, index columns in file order with empty cells dropped). Values compare to
1e-9 relative. Adapted from the Ecuador wave 1 helpers."""
import csv
import math
from pathlib import Path

MODELS = {'HON_AFOLU': 'Honduras/HON_AFOLU/HON_AFOLU', 'HON_IPPU': 'Honduras/HON_IPPU',
          'HON_WASTE': 'Honduras/HON_WASTE'}
SCRIPTS = {'HON_AFOLU': ('A2_Compiler.py', 'B1_Base_Scenarios_Adj_Parallel.py', 'B2_Results_Creator_f0.py'),
           'HON_IPPU': ('A2_Compiler_IPPU.py', 'B1_Base_Scenarios_Adj_Parallel_IPPU.py', 'B2_Results_Creator_f0_IPPU.py'),
           'HON_WASTE': ('A2_Compiler_Waste.py', 'B1_Base_Scenarios_Adj_Parallel_Waste.py',
                         'B2_Results_Creator_f0_Waste.py')}
INDEX = ['REGION', 'TECHNOLOGY', 'FUEL', 'EMISSION', 'MODE_OF_OPERATION', 'YEAR', 'TIMESLICE', 'SEASON', 'DAYTYPE',
         'DAILYTIMEBRACKET', 'STORAGE']
HISTORY_END = 2024


def mdir(root, model):
    return Path(root) / MODELS[model]


def _norm(v):
    v = (v or '').strip()
    if v.endswith('.0') and v[:-2].lstrip('-').isdigit():
        v = v[:-2]
    return v


def read_folder(folder):
    """{(file stem, key tuple): value}; key tuple holds (column, value) pairs of the non-empty index cells."""
    out = {}
    folder = Path(folder)
    if not folder.exists():
        return out
    for f in sorted(folder.glob('*.csv')):
        with open(f, encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh):
                key = tuple((c, _norm(r.get(c))) for c in INDEX if c in r and _norm(r.get(c)) != '')
                try:
                    v = float(r.get('Value', ''))
                except ValueError:
                    v = r.get('Value')
                k = (f.stem, key)
                if k in out:
                    prev = out[k]
                    out[k] = (prev if isinstance(prev, list) else [prev]) + [v]
                else:
                    out[k] = v
    return out


def year_of(key):
    for c, v in key[1]:
        if c == 'YEAR':
            try:
                return int(float(v))
            except ValueError:
                return None
    return None


def same(a, b, rel=1e-9):
    if isinstance(a, list) or isinstance(b, list):
        return sorted(map(str, a if isinstance(a, list) else [a])) == sorted(map(str, b if isinstance(b, list) else [b]))
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b):
            return True
        return abs(a - b) <= rel * max(abs(a), abs(b)) + 1e-12
    return a == b


def diff(a, b):
    """Rows (key, value in a, value in b) for keys whose values differ or that one side lacks."""
    rows = []
    for k in sorted(set(a) | set(b), key=lambda k: (k[0], str(k[1]))):
        va, vb = a.get(k), b.get(k)
        if va is None or vb is None or not same(va, vb):
            rows.append((k, va, vb))
    return rows


def key_text(key):
    return ';'.join(f'{c}={v}' for c, v in key[1] if c not in ('YEAR', 'REGION'))


def tech_of(key):
    d = dict(key[1])
    return d.get('TECHNOLOGY') or d.get('FUEL') or d.get('EMISSION') or ''


def write_csv(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
