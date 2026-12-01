"""Compile and solve the Ecuador sector models with their own scripts: the A2 compiler, then the B1 runner (which
writes Executables/<scenario>_0/<scenario>_0.txt and solves each with glpsol), then the B2 results creator. Status
and objective of each solve come from the solver messages in the B1 log (the runners delete their solver output).
When the model folder is inside a git work tree, the tracked side files the A2 compilers rewrite (A1_Outputs,
A2_Extra_Inputs, A2_Structure_Lists.xlsx) are restored from the index after A2, as LAC_ALIGN's sector_run.py did.
With --check the glpsol wrapper of the gates job runs first on PATH in check mode (compile only, nothing solved).
Usage: python -I ecu_run.py <root> <out.csv> [--check] [model ...]
Writes <out>.csv (model, scenario, status, objective, seconds, steps) and the logs in <out>/ (folder named after it)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import os
import re
import subprocess
import sys
import time
from pathlib import Path

MODELS = {'ECU_AGR': ('A2_Compiler.py', 'B1_Base_Scenarios_Adj_Parallel_SIMPLE.py', 'B2_Results_Creator_f0.py'),
          'ECU_IPPU': ('A2_Compiler_IPPU.py', 'B1_Base_Scenarios_Adj_Parallel_IPPU.py', 'B2_Results_Creator_f0_IPPU.py'),
          'ECU_USCUSS': ('A2_Compiler.py', 'B1_Base_Scenarios_Adj_Parallel_SIMPLE.py', 'B2_Results_Creator_f0.py'),
          'ECU_WASTE': ('A2_Compiler_Waste.py', 'B1_Base_Scenarios_Adj_Parallel_Waste.py', 'B2_Results_Creator_f0_Waste.py')}
SIDES = ('A1_Outputs', 'A2_Extra_Inputs', 'A2_Structure_Lists.xlsx')

args = sys.argv[1:]
check = '--check' in args
args = [a for a in args if a != '--check']
root, out = Path(args[0]), Path(args[1])
only = args[2:]
logdir = out.with_suffix('')
logdir.mkdir(parents=True, exist_ok=True)
env = dict(os.environ)
env['PYTHONIOENCODING'] = 'utf-8'
if check:
    wrap = M.JOB / 'scripts' / 'glpsol_wrap'
    wrap.mkdir(exist_ok=True)
    (wrap / 'glpsol.bat').write_text('@echo off\r\n"' + M.ANACONDA + '" -I "' + str(M.JOB / 'scripts' / 'glpsol_wrap.py')
                                     + '" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
    env['PATH'] = str(wrap) + os.pathsep + env['PATH']
    env['GLPSOL_CHECK'] = '1'
    env['GLPSOL_CHECK_LOG'] = str(logdir / 'check_log.jsonl')
else:
    env['PATH'] = str(Path(M.GLPSOL).parent) + os.pathsep + env['PATH']
if M.TMP:
    env['TMP'] = env['TEMP'] = str(M.TMP)


def in_git(d):
    r = subprocess.run(['git', 'rev-parse', '--is-inside-work-tree'], cwd=d, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == 'true'


def from_log(m, lf, secs, steps):
    res, st, obj = [], '', ''
    for line in open(lf, encoding='utf-8', errors='replace'):
        if 'SOLUTION FOUND' in line or 'NO PRIMAL FEASIBLE' in line or 'NO DUAL FEASIBLE' in line \
                or 'PROBLEM HAS NO' in line or 'UNDEFINED' in line:
            st = 'OPTIMAL' if 'OPTIMAL' in line else line.strip()
        mm = re.search(r'obj =\s+([-0-9.eE+]+)', line)
        if mm:
            obj = mm.group(1)
        mw = re.search(r"Writing basic solution to '(.*)'", line)
        if mw:
            scen = re.split(r'[\\/]', mw.group(1))[-1].replace('_0_output.txt', '')
            res.append([m, scen, st or 'unknown', obj, secs, steps])
            st, obj = '', ''
    return res or [[m, '', 'no solver output', '', secs, steps]]


rows = []
for m, (a2, b1, b2) in MODELS.items():
    if only and m not in only:
        continue
    d = root / 'Ecuador' / m
    (d / 'Executables').mkdir(exist_ok=True)
    git = in_git(d)
    t0 = time.time()
    steps = []
    for name, script in (('a2', a2), ('b1', b1), ('b2', b2)):
        if check and name == 'b2':
            continue
        if not (d / script).exists():
            steps.append(f'{name}: no script')
            continue
        lf = logdir / f'{m}_{name}.log'
        with open(lf, 'w', encoding='utf-8', newline='\n') as fh:
            r = subprocess.run([M.ANACONDA, script], cwd=d, stdout=fh, stderr=subprocess.STDOUT, env=env, timeout=7200)
        steps.append(f'{name}: exit {r.returncode}')
        if name == 'a2' and git:
            sides = [s for s in SIDES if (d / s).exists()]
            subprocess.run(['git', 'checkout', '--', *sides], cwd=d, capture_output=True)
        if r.returncode != 0 and name != 'b2':
            break
    secs = round(time.time() - t0)
    if check:
        for f in sorted((d / 'Executables').glob('*_0/*_0.txt')):
            rows.append([m, f.parent.name[:-2], 'compiled', '', secs, '; '.join(steps)])
    else:
        rows += from_log(m, logdir / f'{m}_b1.log', secs, '; '.join(steps))
    print(m, '; '.join(steps), secs, 's', flush=True)
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'scenario', 'status', 'objective', 'seconds_model', 'steps'])
    w.writerows(rows)
print(len(rows), 'rows ->', out)
