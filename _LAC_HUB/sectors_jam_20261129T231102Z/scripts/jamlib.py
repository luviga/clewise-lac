"""Shared helpers of the LAC_SECTORS_JAM job scripts: paths, the two Jamaica sector models, keyed reading of the
compiled inputs (B1_Output_Params/<scenario>/*.csv, Scenario column dropped) and CSV writing with LF endings."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import machine as M  # noqa: E402

ROOT, JOB = M.ROOT, M.JOB
MODELS = {'JAM_AFOLU': 'Jamaica/JAM_AFOLU', 'JAM_WASTE': 'Jamaica/JAM_WASTE'}
SCEN = ['BAU', 'NDC', 'LTS']
HIST_END = 2024


def read_param(path):
    """Rows of one compiled parameter file as {key tuple: value string}; key = every column except Scenario and
    Value, in file order. Duplicate keys keep a list of values."""
    out, cols = {}, None
    with open(path, encoding='utf-8-sig', newline='') as fh:
        r = csv.reader(fh)
        hdr = next(r, None)
        if hdr is None:
            return {}, []
        idx = [i for i, c in enumerate(hdr) if c not in ('Scenario', 'Value')]
        vi = hdr.index('Value') if 'Value' in hdr else None
        cols = [hdr[i] for i in idx]
        for row in r:
            if not row:
                continue
            k = tuple(row[i] for i in idx)
            v = row[vi] if vi is not None else ''
            if k in out:
                out[k] = (out[k] if isinstance(out[k], list) else [out[k]]) + [v]
            else:
                out[k] = v
    return out, cols


def read_scenario(root, model, scen, folder='B1_Output_Params'):
    """{parameter: ({key: value}, columns)} of one scenario of one model."""
    d = Path(root) / MODELS[model] / folder / scen
    res = {}
    if not d.exists():
        return res
    for f in sorted(d.glob('*.csv')):
        res[f.stem] = read_param(f)
    return res


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return v


def same(a, b, tol=1e-9):
    if isinstance(a, list) or isinstance(b, list):
        if not (isinstance(a, list) and isinstance(b, list)) or len(a) != len(b):
            return False
        return all(same(x, y, tol) for x, y in zip(sorted(a), sorted(b)))
    x, y = num(a), num(b)
    if isinstance(x, float) and isinstance(y, float):
        return abs(x - y) <= tol * max(1.0, abs(x), abs(y))
    return a == b


def year_of(key, cols):
    if 'YEAR' in cols:
        try:
            return int(key[cols.index('YEAR')])
        except ValueError:
            return None
    return None


def write_csv(path, header, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
    return path
