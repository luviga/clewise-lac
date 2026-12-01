"""Compile and solve the Costa Rica sector models with their own scripts: A2 compiler, B1 runner (which
solves every activated scenario with glpsol). The B2 results creators need Executables/local_dataset_creator_0.py,
which is not in the repository, so they are not run: solved emissions are read from the per-scenario output tables
the B1 runners write (Executables/<scenario>_0/<scenario>_0_Output.csv, column AnnualEmissions). The solver is reached through LAC_INPUT_GATES'
glpsol wrapper (scripts/gates/glpsol_wrap.py) first on PATH, which logs the status and objective of every solve;
with --check the wrapper translates only (glpsol --check) and nothing is solved.

The tracked side files the A2 compilers rewrite (A1_Outputs, A2_Extra_Inputs, A2_Structure_Lists.xlsx) are copied
aside before A2 and put back after it, so edits made to them by this job survive. Dated copies of CROutput/CRInput
are not written. Solver output files are deleted by the runners after their results are read.

Usage: python -I cr_run.py <root> <tag> [--check] [--b1-only] [model ...]
Writes <job>/runs/<tag>/solve_status.csv (model, scenario, status, objective, seconds), emissions.csv (model,
scenario, emission, year, value, main_label) and the logs there."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith('--')]
check = '--check' in sys.argv
b1_only = '--b1-only' in sys.argv   # the A2 outputs do not depend on the workbook cells: skip A2
root, tag = Path(args[0]).resolve(), args[1]
only = args[2:] or list(M.MODELS)
out = M.JOB / 'runs' / tag
out.mkdir(parents=True, exist_ok=True)
wrapdir = M.TMP / 'glpsol_wrap'
wrapdir.mkdir(parents=True, exist_ok=True)
(wrapdir / 'glpsol.bat').write_text('@echo off\r\n"' + M.ANACONDA + '" -I "' + str(M.HERE / 'gates' / 'glpsol_wrap.py')
                                    + '" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
wraplog = out / 'solve_log.jsonl'
env = dict(os.environ)
env['PATH'] = str(wrapdir) + os.pathsep + env.get('PATH', '')
env['PYTHONIOENCODING'] = 'utf-8'
env['GLPSOL_WRAP_LOG'] = str(wraplog)
env['GLPSOL_CHECK_LOG'] = str(out / 'check_log.jsonl')
env['TMP'] = env['TEMP'] = str(M.TMP)
if check:
    env['GLPSOL_CHECK'] = '1'
SIDES = ('A1_Outputs', 'A2_Extra_Inputs', 'A2_Structure_Lists.xlsx')


def run(cmd, cwd, log, timeout=7200):
    t0 = time.time()
    with open(log, 'w', encoding='utf-8', newline='\n') as fh:
        try:
            rc = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=env, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            rc = 'timeout'
    return rc, round(time.time() - t0, 1)


def scenarios(d):
    import openpyxl
    wb = openpyxl.load_workbook(d / 'B1_Scenario_Config.xlsx', read_only=True)
    rows = list(wb['Scenarios'].iter_rows(values_only=True))
    wb.close()
    h = rows[0]
    return [r[h.index('Name')] for r in rows[1:] if r[h.index('Name')] and str(r[h.index('Activated')]).upper() == 'YES']


rows, ems = [], []
for name in only:
    rel, a2, b1, b2, label = M.MODELS[name]
    d = root / rel
    if not check:
        while M.free_gb(d) < 40:
            print('free space below 40 GB, waiting 10 minutes', flush=True)
            time.sleep(600)
    (d / 'Executables').mkdir(exist_ok=True)
    steps, t0 = [], time.time()
    keep = M.TMP / 'sides' / name
    if keep.exists():
        shutil.rmtree(keep)
    keep.mkdir(parents=True)
    for s in SIDES:
        p = d / s
        if p.is_dir():
            shutil.copytree(p, keep / s)
        elif p.exists():
            shutil.copy2(p, keep / s)
    if b1_only:
        rc, sec = 0, 0
        steps.append('a2 skipped')
    else:
        rc, sec = run([M.ANACONDA, a2], d, out / f'{name}_a2.log')
        steps.append(f'a2 exit {rc} ({sec}s)')
    for s in SIDES:
        p, k = d / s, keep / s
        if k.is_dir():
            shutil.rmtree(p, ignore_errors=True)
            shutil.copytree(k, p)
        elif k.exists():
            shutil.copy2(k, p)
    if rc == 0:
        n0 = sum(1 for _ in open(wraplog)) if wraplog.exists() else 0
        rc, sec = run([M.ANACONDA, b1], d, out / f'{name}_b1.log')
        steps.append(f'b1 exit {rc} ({sec}s)')
    for o in (d / 'Executables').glob('*_0/*_output.txt'):   # solver outputs (several GB for the larger models): results are read
        o.unlink()
    scen = scenarios(d)
    recs = {}
    logf = out / ('check_log.jsonl' if check else 'solve_log.jsonl')
    if logf.exists():
        for ln in open(logf, encoding='utf-8'):
            r = json.loads(ln)
            p = Path(r['data']) if r.get('data') else None
            if p is not None and not p.is_absolute():
                p = d / p
            if p is not None and str(p.resolve()).lower().startswith(str(d.resolve()).lower()):
                recs[p.parent.name[:-2]] = r
    for s in scen:
        r = recs.get(s, {})
        st = r.get('status') or 'no solve logged'
        obj = ((r.get('objective') or '').split('(')[0].replace('=', ' ').split() or [''])[-1]
        rows.append(dict(model=name, scenario=s, status=st, objective=obj, seconds=r.get('seconds', ''),
                         steps='; '.join(steps)))
        print(json.dumps(rows[-1]), flush=True)
        f = d / 'Executables' / f'{s}_0' / f'{s}_0_Output.csv'
        if not check and f.exists() and st == 'OPTIMAL':
            with open(f, encoding='utf-8') as fh:
                for r2 in csv.DictReader(fh):
                    if r2.get('AnnualEmissions') not in (None, ''):
                        ems.append(dict(model=name, scenario=s, emission=r2['Emission'], year=r2['Year'],
                                        value=r2['AnnualEmissions'], main_label='yes' if (r2['Emission'] == label or (label.endswith('_') and r2['Emission'].startswith(label))) else 'no'))
with open(out / 'emissions.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'emission', 'year', 'value', 'main_label'],
                       lineterminator='\n')
    w.writeheader()
    w.writerows(ems)
with open(out / 'solve_status.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['model', 'scenario', 'status', 'objective', 'seconds', 'steps'],
                       lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
