"""Steps 3.2, 4.3 and 5: compare the data files of this clone with the baseline files of baseline_files.csv.

  py -I compare_files.py compiled <baseline root>   -> compile_vs_baseline.csv (+ compile_vs_baseline_keys.csv)
  py -I compare_files.py final <baseline root>      -> final_vs_baseline.csv, final_vs_baseline_unexplained.csv
  py -I compare_files.py stage4 <baseline root>     -> stage4_vs_baseline.csv (summary only)

Per file: SHA-256 of both, identical yes or no, and for a file that differs the count of differing keys by the
suite's parser (keydiff.diff: every parameter, defaults applied, and the sets). At the final point a key is
explained when its parameter is one of stage3_patched_parameters (config/gates/thresholds.csv: the keys Stage 3
writes from the Stage 2 controller); every other differing key is unexplained.
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

from keydiff import read, diff

ROOT, JOB = M.ROOT, M.JOB
kind, base = sys.argv[1], Path(sys.argv[2])
thr = {r['key']: r['value'] for r in csv.DictReader(open(ROOT / 'config' / 'gates' / 'thresholds.csv', encoding='utf-8'))}
PATCHED = set(thr['stage3_patched_parameters'].split('|'))
models = {}
for r in csv.DictReader(open(ROOT / 'config' / 'gates' / 'models.csv', encoding='utf-8')):
    models.setdefault(r['model'], r['path'])
want = {'compiled': ('compiled',), 'final': ('final',), 'stage4': ('stage4', 'stage4_case')}[kind]
files = [r for r in csv.DictReader(open(JOB / 'baseline_files.csv', encoding='utf-8')) if r['kind'] in want]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


summary, keys = [], []
for r in files:
    a, b = base / r['file'], ROOT / r['file']
    rec = dict(model=r['model'], scenario=r['scenario'], case=r['case'], file=r['file'],
               baseline_present=r['present'], run_present='yes' if b.exists() else 'no',
               baseline_sha256=r['sha256'], run_sha256=sha(b) if b.exists() else '')
    rec['identical'] = 'yes' if rec['run_sha256'] and rec['run_sha256'] == r['sha256'] else 'no'
    rec.update(differing_keys='', explained_keys='', unexplained_keys='', parameters='')
    if rec['identical'] == 'no' and a.exists() and b.exists():
        d = diff(read(a, models[r['model']]), read(b, models[r['model']]))
        ex = [x for x in d if x[0] in PATCHED]
        un = [x for x in d if x[0] not in PATCHED]
        rec.update(differing_keys=len(d), explained_keys=len(ex) if kind == 'final' else '',
                   unexplained_keys=len(un) if kind == 'final' else '',
                   parameters='|'.join(f'{p}:{n}' for p, n in sorted(Counter(x[0] for x in d).items())))
        for p, k, x, y in d:
            keys.append(dict(model=r['model'], scenario=r['scenario'], case=r['case'], parameter=p,
                             key=','.join(map(str, k)), baseline=x, run=y,
                             explained=('yes' if p in PATCHED else 'no') if kind == 'final' else ''))
    summary.append(rec)
    print(rec['model'], rec['scenario'], rec['case'], rec['identical'], rec['differing_keys'], flush=True)


def write(name, rows, fields=None):
    if not rows and not fields:
        fields = ['model', 'scenario', 'case', 'parameter', 'key', 'baseline', 'run', 'explained']
    with open(JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=fields or list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


KF = ['model', 'scenario', 'case', 'parameter', 'key', 'baseline', 'run', 'explained']
if kind == 'compiled':
    write('compile_vs_baseline.csv', summary)
    if keys:
        write('compile_vs_baseline_keys.csv', keys, KF)
elif kind == 'final':
    write('final_vs_baseline.csv', summary)
    write('final_vs_baseline_keys.csv', keys, KF)
    write('final_vs_baseline_unexplained.csv', [k for k in keys if k['explained'] == 'no'], KF)
else:
    write('stage4_vs_baseline.csv', summary)
print(Counter(s['identical'] for s in summary))
