"""Shared helpers of this job: keyed reading and comparison of compiled parameter tables
(<model>/<A2|B1>_Output_Params/<scenario>/*.csv, one row per key, a Scenario column that is dropped)."""
import math
from pathlib import Path

import pandas as pd

KEYS = ['REGION', 'TECHNOLOGY', 'FUEL', 'EMISSION', 'MODE_OF_OPERATION', 'YEAR', 'TIMESLICE', 'SEASON', 'DAYTYPE',
        'DAILYTIMEBRACKET', 'STORAGE']
HIST_END = 2024


def read_param(f):
    d = pd.read_csv(f, dtype=str, keep_default_na=False)
    d = d.drop(columns=[c for c in ('Scenario', 'PARAMETER') if c in d.columns])
    keys = [c for c in d.columns if c != 'Value']
    return d, keys


def keyed(f):
    """{key tuple: value string}; key = (column=value, ...) over the index columns that are present."""
    d, keys = read_param(f)
    out = {}
    for row in d.itertuples(index=False):
        r = row._asdict()
        k = tuple((c, r[c]) for c in keys)
        out.setdefault(k, []).append(r['Value'])
    return {k: (v[0] if len(v) == 1 else '|'.join(sorted(v))) for k, v in out.items()}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def same(a, b, rel=1e-9, ab=1e-12):
    x, y = num(a), num(b)
    if x is None or y is None:
        return a == b
    return abs(x - y) <= max(ab, rel * max(abs(x), abs(y)))


def year_of(k):
    for c, v in k:
        if c == 'YEAR':
            try:
                return int(float(v))
            except ValueError:
                return None
    return None


def kget(k, col):
    for c, v in k:
        if c == col:
            return v
    return ''


def diff_folders(a_dir, b_dir):
    """Cells that differ between two scenario folders: (file, key, a value or None, b value or None)."""
    a_dir, b_dir = Path(a_dir), Path(b_dir)
    names = sorted({f.name for f in a_dir.glob('*.csv')} | {f.name for f in b_dir.glob('*.csv')})
    out = []
    for n in names:
        fa, fb = a_dir / n, b_dir / n
        ka = keyed(fa) if fa.exists() else {}
        kb = keyed(fb) if fb.exists() else {}
        for k in sorted(set(ka) | set(kb)):
            va, vb = ka.get(k), kb.get(k)
            if va is None or vb is None or not same(va, vb):
                out.append((n[:-4], k, va, vb))
    return out


def fmt_key(k):
    return ';'.join(f'{c}={v}' for c, v in k if v not in ('', None))
