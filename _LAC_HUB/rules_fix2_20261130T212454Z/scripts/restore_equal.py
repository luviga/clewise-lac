"""Before commit 3: tracked compiled tables (A2_Output_Params, B1_Output_Params) that the compiles rewrote with the same
values as HEAD (another row order, 0 written as 0.0) are restored from HEAD, so the commit holds only changed values;
binary side files the runners rewrite (Blend_Shares_0.pickle) are restored too. Lists what stays changed.
Usage: python -I restore_equal.py [--apply]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import subprocess
import sys
from collections import Counter


def keyed(text):
    rd = csv.reader(io.StringIO(text))
    h = next(rd, [])
    vi = h.index('Value') if 'Value' in h else len(h) - 1
    out = Counter()
    for r in rd:
        if not r:
            continue
        k = tuple(x for i, x in enumerate(r) if i != vi)
        try:
            v = round(float(r[vi]), 10)
        except (ValueError, IndexError):
            v = r[vi] if vi < len(r) else ''
        out[(k, v)] += 1
    return out


files = subprocess.run(['git', 'diff', '--name-only'], cwd=M.ROOT, capture_output=True, text=True).stdout.split()
restore, keep = [], []
for f in files:
    if f.endswith('Blend_Shares_0.pickle'):
        restore.append(f)
        continue
    if '_Output_Params/' not in f or not f.endswith('.csv'):
        continue
    head = subprocess.run(['git', 'show', f'HEAD:{f}'], cwd=M.ROOT, capture_output=True).stdout.decode('utf-8', 'replace')
    now = (M.ROOT / f).read_bytes().decode('utf-8', 'replace')
    (restore if keyed(head.replace('\r\n', '\n')) == keyed(now.replace('\r\n', '\n')) else keep).append(f)
print(len(restore), 'value-equal or side files;', len(keep), 'with changed values')
for f in keep:
    print('  keep', f)
if '--apply' in sys.argv and restore:
    subprocess.run(['git', 'checkout', 'HEAD', '--', *restore], cwd=M.ROOT, check=True)
    print('restored', len(restore))
