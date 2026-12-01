"""Compile (and optionally solve) the Guatemala sector models with their own scripts.
GUA_IPPU, GUA_WASTE: the A2 compiler (through run_with_append_shim.py, since the compilers use DataFrame.append of
pandas 1.x), then the B1 runner, which writes B1_Output_Params/<scenario>, Executables/<scenario>_0/<scenario>_0.txt
and solves each data file with glpsol. With --check a glpsol wrapper (gates job, check mode) stands first on PATH so
the runner compiles without solving.
GUA_AFOLU: 1_csv_generation.py (parameter tables of 1_Parameters/<scenario> and the data files
2_Model/<scenario>/data_land.txt from the workbooks 2_Model/<scenario>/ModeloSuelo_<scenario>.xlsx); without --check
7_run_model_mathprog.py then solves them and 3_append.py gathers the results.
When the model folder is inside a git work tree, the tracked side files the A2 compilers rewrite (A1_Outputs,
A2_Extra_Inputs, A2_Structure_Lists.xlsx) are restored from the index after A2.
Status and objective are not read here (parallel solves interleave the logs): gua_solve.py solves each data file.
Usage: python -I gua_run.py <root> <log dir> [--check] [model ...]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import os
import subprocess
import sys
import time
from pathlib import Path

SIDES = ('A1_Outputs', 'A2_Extra_Inputs', 'A2_Structure_Lists.xlsx')
SHIM = M.HERE / 'run_with_append_shim.py'


def in_git(d):
    r = subprocess.run(['git', 'rev-parse', '--is-inside-work-tree'], cwd=d, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == 'true'


def main(argv):
    check = '--check' in argv
    argv = [a for a in argv if a != '--check']
    root, logdir = Path(argv[0]), Path(argv[1])
    only = argv[2:]
    logdir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env['PYTHONIOENCODING'] = 'utf-8'
    env['TMP'] = env['TEMP'] = str(M.TMP)
    env['PATH'] = str(Path(M.GLPSOL).parent) + os.pathsep + env['PATH']
    if check:
        wrap = M.TMP / 'glpsol_wrap'
        wrap.mkdir(parents=True, exist_ok=True)
        (wrap / 'glpsol.bat').write_text('@echo off\r\n"' + M.ANACONDA + '" -I "' + str(M.HERE / 'gates' / 'glpsol_wrap.py')
                                         + '" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
        env['PATH'] = str(wrap) + os.pathsep + env['PATH']
        env['GLPSOL_CHECK'] = '1'
        env['GLPSOL_CHECK_LOG'] = str(logdir / 'check_log.jsonl')
    jobs = []
    for m, (path, a2, b1) in M.B1_MODELS.items():
        jobs.append((m, root / path, [('a2', [M.ANACONDA, str(SHIM), a2]), ('b1', [M.ANACONDA, b1])]))
    steps = [('gen', [M.ANACONDA, str(SHIM), '1_csv_generation.py'])]
    if not check:
        steps += [('run', [M.ANACONDA, str(SHIM), '7_run_model_mathprog.py']), ('append', [M.ANACONDA, str(SHIM), '3_append.py'])]
    jobs.append(('GUA_AFOLU', root / M.AFOLU, steps))
    for m, d, st in jobs:
        if only and m not in only:
            continue
        (d / 'Executables').mkdir(exist_ok=True) if m != 'GUA_AFOLU' else None
        git = in_git(d)
        t0 = time.time()
        done = []
        for name, cmd in st:
            lf = logdir / f'{m}_{name}.log'
            with open(lf, 'w', encoding='utf-8', newline='\n') as fh:
                r = subprocess.run(cmd, cwd=d, stdout=fh, stderr=subprocess.STDOUT, env=env, timeout=10800)
            done.append(f'{name}: exit {r.returncode}')
            if name == 'a2' and git:
                sides = [s for s in SIDES if (d / s).exists()]
                subprocess.run(['git', 'checkout', '--', *sides], cwd=d, capture_output=True)
            if r.returncode != 0:
                break
        print(m, '; '.join(done), round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
