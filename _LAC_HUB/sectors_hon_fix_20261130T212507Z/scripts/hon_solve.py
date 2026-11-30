"""Solve the compiled data files of the Honduras sector models one by one and read status, objective and the yearly
value of every emission label (variable AnnualEmissions) from the glpsol solution file, which is deleted after it is
read. The solver runs in a scratch folder so the model's own SelectedResults.csv is not touched.
Usage: python -I ecu_solve.py <root> <status.csv> <emissions.csv> [--scen BAU,NDC] [--files a.txt,b.txt] [model ...]
  <root>     folder holding <model folder>/Executables/<scenario>_0/<scenario>_0.txt
  --files    solve these data files instead (model taken from the first name given after the options)
status.csv: model, scenario, status, objective, seconds; emissions.csv: model, scenario, emission, year, value."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import hon_lib as HL
MODELS = list(HL.MODELS)
NAME = re.compile(r'^\s*\d+\s+AnnualEmissions\[([^,\]]+),([^,\]]+),(\d{4})\]\s*(.*)$')
# per-technology emission of the labels in TECH_LABELS, written as label@technology (CO2e_LULUCF of HON_AFOLU
# mixes land use and the rice paddies of AG_RIC)
TECH_LABELS = {'CO2e_LULUCF'}
NAME_T = re.compile(r'^\s*\d+\s+AnnualTechnologyEmission\[([^,\]]+),([^,\]]+),([^,\]]+),(\d{4})\]\s*(.*)$')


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
                parts = line.split()
                pending.append(parts)
                em.append(pending[:3] + [parts])
                pending = None
                continue
            mt = NAME_T.match(line)
            if mt and mt.group(3) in TECH_LABELS:
                rest = mt.group(5).split()
                lab = mt.group(3) + '@' + mt.group(2)
                if rest:
                    em.append([lab, mt.group(4), None, rest])
                else:
                    pending = [lab, mt.group(4), None]
                continue
            m = NAME.match(line)
            if m:
                rest = m.group(4).split()
                if rest:
                    em.append([m.group(2), m.group(3), None, rest])
                else:
                    pending = [m.group(2), m.group(3), None]
    rows = []
    for e in em:
        parts = e[3]
        # columns after the name: [St] Activity [Lower] [Upper] [Marginal]; St is a status word for non-basic columns
        vals = [p for p in parts if re.match(r'^-?[0-9.]+(e[-+]?\d+)?$', p)]
        if vals:
            rows.append([e[0], int(e[1]), float(vals[0])])
    return st, obj, rows


def solve(model_file, dat, tag):
    work = Path(tempfile.mkdtemp(prefix='solve_', dir=str(M.TMP)))
    out = work / (tag + '_sol.txt')
    t0 = time.time()
    subprocess.run([M.GLPSOL, '-m', str(model_file), '-d', str(dat), '-o', str(out)], capture_output=True, cwd=work)
    secs = round(time.time() - t0, 1)
    st, obj, rows = ('NO OUTPUT', '', []) if not out.exists() else parse(out)
    shutil.rmtree(work, ignore_errors=True)
    return st, obj, rows, secs


def main(argv):
    args = list(argv)
    scen = None
    files = None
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
        d = HL.mdir(root, m)
        dats = [Path(f) for f in files] if files else sorted((d / 'Executables').glob('*_0/*_0.txt'))
        for dat in dats:
            s = dat.stem[:-2] if dat.stem.endswith('_0') else dat.stem
            if scen and s not in scen:
                continue
            st, obj, rows, secs = solve(d / 'OSeMOSYS_Model.txt', dat, s)
            srows.append([m, s, st, obj, secs])
            erows += [[m, s, e, y, v] for e, y, v in rows]
            print(m, s, st, obj, secs, len(rows), flush=True)
        if files:
            break
    with open(st_csv, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'status', 'objective', 'seconds'])
        w.writerows(srows)
    with open(em_csv, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'emission', 'year', 'value'])
        w.writerows(erows)


if __name__ == '__main__':
    main(sys.argv[1:])
