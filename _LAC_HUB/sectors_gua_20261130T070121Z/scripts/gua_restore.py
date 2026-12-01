"""Restore run side files the compiles rewrote without a content change: compiled parameter tables (1_Parameters,
A2_Output_Params, B1_Output_Params) whose keyed values equal the tracked version within 1e-12 relative (row order and
the last digits Excel writes differ), and SelectedResults.csv (summary of whichever solve ran last). Every restored
file is a row of work/restored_files.csv.
Usage: python -I gua_restore.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import subprocess

import gua_lib as L


def keyed(text):
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        key = tuple((c, L._norm(r.get(c))) for c in L.INDEX + ['Scenario', 'PARAMETER'] if c in r and L._norm(r.get(c)) != '')
        try:
            v = float(r.get('Value', ''))
        except ValueError:
            v = r.get('Value')
        out.setdefault(key, []).append(v)
    return out


def same(a, b):
    if set(a) != set(b):
        return False
    for k in a:
        x, y = sorted(map(str, a[k])) if any(isinstance(v, str) for v in a[k]) else sorted(a[k]), \
            sorted(map(str, b[k])) if any(isinstance(v, str) for v in b[k]) else sorted(b[k])
        if len(x) != len(y):
            return False
        for p, q in zip(x, y):
            if isinstance(p, float) and isinstance(q, float):
                if abs(p - q) > 1e-12 * max(abs(p), abs(q)) + 1e-15:
                    return False
            elif p != q:
                return False
    return True


st = subprocess.run(['git', 'status', '--porcelain', '--', 'Guatemala'], cwd=M.ROOT, capture_output=True, text=True).stdout
rows = []
for ln in st.splitlines():
    if not ln.startswith(' M'):
        continue
    path = ln[3:].strip()
    name = path.split('/')[-1]
    if name == 'SelectedResults.csv':
        subprocess.run(['git', 'checkout', '--', path], cwd=M.ROOT)
        rows.append([path, 'run summary of the last solve'])
        continue
    if not path.endswith('.csv') or not any(x in path for x in ('/1_Parameters/', '/A2_Output_Params/', '/B1_Output_Params/')):
        continue
    head = subprocess.run(['git', 'show', 'HEAD:' + path], cwd=M.ROOT, capture_output=True, text=True, encoding='utf-8').stdout
    cur = open(M.ROOT / path, encoding='utf-8').read()
    if same(keyed(head), keyed(cur)):
        subprocess.run(['git', 'checkout', '--', path], cwd=M.ROOT)
        rows.append([path, 'same keyed values within 1e-12 relative'])
with open(M.JOB / 'work' / 'restored_files.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['file', 'why'])
    w.writerows(rows)
print(len(rows), 'restored')
