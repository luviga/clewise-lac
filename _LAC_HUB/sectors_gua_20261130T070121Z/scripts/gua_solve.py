"""Solve compiled data files of the Guatemala sector models one by one and read status, objective and the yearly value
of every emission label (variable AnnualEmissions) from the glpsol solution file, deleted once read. The solver runs
in a scratch folder of the job's temporary folder, with the options of each model's own runner (GUA_WASTE and
GUA_AFOLU with --nopresol). Free space on C: is checked before each solve (below 40 GB: wait 10 minutes, up to 2 hours).
Usage: python -I gua_solve.py <root> <status.csv> <emissions.csv> [--scen BAU,NDC] [--files a.txt,b.txt] [model ...]
  <root>   folder holding Guatemala/<model>; B1 models: Executables/<scenario>_0/<scenario>_0.txt,
           GUA_AFOLU: 2_Model/<scenario>/data_land.txt
  --files  solve these data files instead (model: the first one named after the options)
status.csv: model, scenario, status, objective, seconds; emissions.csv: model, scenario, emission, year, value."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MODELS = ['GUA_IPPU', 'GUA_WASTE', 'GUA_AFOLU']
OPTS = {'GUA_IPPU': [], 'GUA_WASTE': ['--nopresol'], 'GUA_AFOLU': ['--nopresol']}
NAME = re.compile(r'^\s*\d+\s+AnnualEmissions\[([^,\]]+),([^,\]]+),(\d{4})\]\s*(.*)$')
NUM = re.compile(r'^-?[0-9.]+(e[-+]?\d+)?$')


def parse(out):
    st, obj, em = '', '', []
    with open(out, encoding='utf-8', errors='replace') as fh:
        pending = None
        for line in fh:
            if line.startswith('Status:'):
                st = line.split(':', 1)[1].strip()
            elif line.startswith('Objective:'):
                obj = line.split('=', 1)[1].split('(')[0].strip()
            if pending is not None:
                em.append(pending + [line.split()])
                pending = None
                continue
            m = NAME.match(line)
            if m:
                rest = m.group(4).split()
                if rest:
                    em.append([m.group(2), m.group(3), rest])
                else:
                    pending = [m.group(2), m.group(3)]
    rows = []
    for e, y, parts in em:
        vals = [p for p in parts if NUM.match(p)]
        if vals:
            rows.append([e, int(y), float(vals[0])])
    return st, obj, rows


def wait_disk():
    t0 = time.time()
    while M.free_gb() < 40:
        if time.time() - t0 > 7200:
            raise SystemExit('free space on C: below 40 GB for two hours')
        print('free space below 40 GB, waiting 10 minutes', flush=True)
        time.sleep(600)


def model_file(model, root):
    d = root / 'Guatemala' / model
    return d / ('Long_Model.txt' if model == 'GUA_AFOLU' else 'OSeMOSYS_Model.txt')


def solve(model, root, dat, tag):
    wait_disk()
    work = Path(tempfile.mkdtemp(prefix='solve_', dir=str(M.TMP)))
    out = work / (tag + '_sol.txt')
    t0 = time.time()
    subprocess.run([M.GLPSOL, '-m', str(model_file(model, root)), '-d', str(dat), '-o', str(out)] + OPTS[model],
                   capture_output=True, cwd=work)
    secs = round(time.time() - t0, 1)
    st, obj, rows = ('NO OUTPUT', '', []) if not out.exists() else parse(out)
    shutil.rmtree(work, ignore_errors=True)
    return st, obj, rows, secs


def data_files(model, root):
    d = root / 'Guatemala' / model
    if model == 'GUA_AFOLU':
        return [(p.parent.name, p) for p in sorted((d / '2_Model').glob('*/data_land.txt'))]
    return [(p.parent.name[:-2], p) for p in sorted((d / 'Executables').glob('*_0/*_0.txt'))]


def main(argv):
    args = list(argv)
    scen = files = None
    if '--scen' in args:
        i = args.index('--scen')
        scen = args[i + 1].split(',')
        del args[i:i + 2]
    if '--files' in args:
        i = args.index('--files')
        files = args[i + 1].split(',')
        del args[i:i + 2]
    root, st_csv, em_csv = Path(args[0]), Path(args[1]), Path(args[2])
    models = args[3:] or MODELS
    srows, erows = [], []
    for m in models:
        dats = [(Path(f).stem, Path(f)) for f in files] if files else data_files(m, root)
        for s, dat in dats:
            if scen and s not in scen:
                continue
            st, obj, rows, secs = solve(m, root, dat, s)
            srows.append([m, s, st, obj, secs])
            erows += [[m, s, e, y, v] for e, y, v in rows]
            print(m, s, st, obj, secs, len(rows), flush=True)
        if files:
            break
    for path, head, rows in ((st_csv, ['model', 'scenario', 'status', 'objective', 'seconds'], srows),
                             (em_csv, ['model', 'scenario', 'emission', 'year', 'value'], erows)):
        with open(path, 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh, lineterminator='\n')
            w.writerow(head)
            w.writerows(rows)


if __name__ == '__main__':
    main(sys.argv[1:])
