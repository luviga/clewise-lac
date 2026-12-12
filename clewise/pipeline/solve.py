"""One solve of a MathProg model and data file with the solver of config/execution/solver.csv.

    py -I solve.py -m <model> -d <data> -o <output> [--table <solver table>]

The solver is one row of the solver table (key solver, value cplex or glpk); every solve of a run uses it.

glpk:  runs glpsol -m <model> -d <data> -o <output> and nothing else.
cplex: the recipe of Climate-Lead-Group/OSTRAM. glpsol translates the model and writes the problem
       (glpsol -m <model> -d <data> --wlp <output>.lp --check); CPLEX solves it (cplex -c "set logfile
       <output>.cplex.log" "read <output>.lp" "set threads <n>" "set randomseed <seed>" "set parallel 1"
       "optimize" "write <output>.sol"); the solution is then written to <output> in the layout of a GLPK -o
       file, so every reader of GLPK output files reads it unchanged: the header (Problem, Rows, Columns,
       Non-zeros, Status and Objective with GLPK's words) and the column section, each variable under its
       MathProg name (the problem writer turns [ ] into ( ) and - into ~; the names are turned back) on one
       line and its status, activity, bounds and marginal on the next, in GLPK's columns and number format
       (6 significant digits). The columns follow CPLEX's order. The row section is not written: no reader of
       this repository takes it.
       When CPLEX finds no feasible solution, the output holds the status glpsol prints for such a problem
       (UNDEFINED, objective 0) and no columns, and CPLEX's conflict refiner writes the conflict, under the
       MathProg names, to <output>.conflict.txt. The problem file is deleted after the solve; a solution
       file over sol_keep_max_bytes is deleted after its conversion.

A solve counts only when this solve wrote its output and the status is OPTIMAL: the output and the conflict files
of an earlier solve of the same output are deleted before any solver starts, and any other status, a missing
output, a solver that cannot start or a failed step is FAILED.

Both solvers are found by name on PATH. When the environment variable LAC_SOLVE_LOG names a file, every solve
appends one row to it (time, data file, solver, status, objective, seconds, CPLEX log file, detail); a solver that
cannot start appends status FAILED.
Exit code: 0 when the solve counts (OPTIMAL output written by this solve), else 1. Standard library only.
"""
import argparse
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # the repository root
TABLE = ROOT / 'config' / 'execution' / 'solver.csv'
SOL_KEEP_MAX_BYTES = 500e6
LOG_FIELDS = ['time_utc', 'data', 'output', 'solver', 'status', 'objective', 'seconds', 'cplex_log', 'detail']

# CPLEX solution status (header solutionStatusValue of the .sol file) -> the status word glpsol prints
CPLEX_TO_GLPK = {1: 'OPTIMAL', 2: 'UNBOUNDED', 3: 'UNDEFINED', 4: 'UNDEFINED', 5: 'FEASIBLE'}
INFEASIBLE_CODES = {3, 4}
OPTIMAL = 'OPTIMAL'  # the only status glpsol prints (and the CPLEX path writes) for a solve that counts
OLD_FILE_SUFFIXES = ('', '.conflict.txt', '.conflict.log')  # the output and the conflict files of a solve
GLPK_STAT = {'BS': 'B ', 'LL': 'NL', 'UL': 'NU', 'FR': 'NF', 'ZR': 'NF', 'SB': 'B '}


def read_table(path=TABLE):
    with open(path, encoding='utf-8', newline='') as fh:
        return {r['key']: r['value'] for r in csv.DictReader(fh)}


def mathprog_name(lp_name):
    """The MathProg name of a column or row written by glpsol --wlp (glpk adjusts names for the LP format:
    '[' -> '(', ']' -> ')', '-' -> '~', ' ' -> '_'; the last cannot be undone and does not occur in the models)."""
    return lp_name.replace('(', '[').replace(')', ']').replace('~', '-')


def log_solve(**kw):
    path = os.environ.get('LAC_SOLVE_LOG')
    if not path:
        return
    kw['time_utc'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    new = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, 'a', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, LOG_FIELDS, lineterminator='\n', extrasaction='ignore')
        if new:
            w.writeheader()
        w.writerow({k: kw.get(k, '') for k in LOG_FIELDS})


def rel(p):
    """A path relative to the repository root when it lies under it (the solve log names no machine folder)."""
    try:
        return Path(os.path.abspath(p)).relative_to(ROOT).as_posix()
    except ValueError:
        return Path(p).name


def header_of(output):
    status = objective = ''
    if os.path.exists(output):
        with open(output, encoding='utf-8', errors='replace') as fh:
            for _ in range(15):
                ln = fh.readline()
                if ln.startswith('Status:'):
                    status = ln.split(':', 1)[1].strip()
                elif ln.startswith('Objective:'):
                    m = re.search(r'=\s*(\S+)', ln)
                    objective = m.group(1) if m else ''
    return status, objective


# ------------------------------------------------------------------------------------------------ glpk
def solve_glpk(model, data, output):
    t0 = time.time()
    rc = subprocess.call(['glpsol', '-m', model, '-d', data, '-o', output])
    status, objective = header_of(output)
    log_solve(data=rel(data), output=rel(output), solver='glpk', status=status or 'no output', objective=objective,
              seconds=round(time.time() - t0, 1), detail=f'glpsol exit {rc}')
    return rc


# ------------------------------------------------------------------------------------------------ cplex
def read_lp_bounds(lp_path):
    """{lp column name: (lower, upper)} of the Bounds section of a problem file written by glpsol --wlp; a column
    absent from it has the bounds 0 and +inf. None stands for no bound."""
    num = r'([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|[-+]?[Ii]nf(?:inity)?)'
    pats = [(re.compile(r'^\s*(\S+)\s+free\s*$'), lambda m: (m.group(1), None, None)),
            (re.compile(rf'^\s*{num}\s*<=\s*(\S+)\s*<=\s*{num}\s*$'),
             lambda m: (m.group(2), _bound(m.group(1)), _bound(m.group(3)))),
            (re.compile(rf'^\s*(\S+)\s*>=\s*{num}\s*$'), lambda m: (m.group(1), _bound(m.group(2)), None)),
            (re.compile(rf'^\s*(\S+)\s*<=\s*{num}\s*$'), lambda m: (m.group(1), 0.0, _bound(m.group(2)))),
            (re.compile(rf'^\s*(\S+)\s*=\s*{num}\s*$'), lambda m: (m.group(1), _bound(m.group(2)), _bound(m.group(2))))]
    out = {}
    with open(lp_path, encoding='latin-1') as fh:
        in_bounds = False
        for ln in fh:
            s = ln.strip()
            if not in_bounds:
                if s.lower() == 'bounds':
                    in_bounds = True
                continue
            if s.lower() in ('end', 'generals', 'general', 'binaries', 'binary', 'integers'):
                break
            for pat, fn in pats:
                m = pat.match(ln)
                if m:
                    name, lo, up = fn(m)
                    out[name] = (lo, up)
                    break
    return out


def _bound(text):
    v = float(text.replace('Infinity', 'inf').replace('infinity', 'inf'))
    return None if v in (float('inf'), float('-inf')) else v


def g13(v):
    """GLPK's %13.6g with values of magnitude at most 1e-9 printed as 0."""
    return '%13.6g' % (0.0 if abs(v) <= 1e-9 else v)


def column_line(j, name, stat, value, lo, up, dual):
    """One column of the GLPK -o column section: the name stands alone on its line and the values follow on the
    next, as glpsol prints a name longer than 12 characters. A short name is written the same way (glpsol would
    keep it on the values line), since parse_glpk_output reads the section as pairs of lines and the CPLEX column
    order can put a short name before long ones."""
    head = f'{j:6d} ' + name + '\n' + ' ' * 20
    fixed = lo is not None and up is not None and lo == up
    if stat != 'B ' and fixed:
        stat = 'NS'
    lb = g13(lo) if lo is not None else '%13s' % ''
    ub = '%13s' % '=' if fixed else (g13(up) if up is not None else '%13s' % '')
    marg = ''
    if stat != 'B ' and dual:
        marg = ('%13s' % '< eps' if abs(dual) < 1e-9 else '%13.6g' % dual) + ' '
    return f'{head}{stat} {g13(value)} {lb} {ub} {marg}' + '\n'


_VAR = re.compile(r'^\s*<variable name="([^"]*)" index="(\d+)" status="(\w*)" value="([^"]*)"'
                  r'(?: reducedCost="([^"]*)")?')


def read_sol(sol_path):
    """Header attributes and [(index, lp name, status, value, reduced cost)] of a CPLEX .sol file. CPLEX writes one
    variable element per line; those lines are read with a pattern (fast), any other layout with the XML parser."""
    head, cols = {}, []
    with open(sol_path, encoding='utf-8') as fh:
        text_head = []
        fast = True
        state = 'before'  # the header element: before, in, after
        for ln in fh:
            if state != 'after':
                if '<header' in ln:
                    state = 'in'
                if state == 'in':
                    text_head.append(ln)
                    if '/>' in ln:
                        state = 'after'
                continue
            if '<variable ' in ln:
                m = _VAR.match(ln)
                if not m or '&' in ln:
                    fast = False
                    break
                cols.append((int(m.group(2)), m.group(1), m.group(3), float(m.group(4)), float(m.group(5) or 0)))
        if fast:
            m = re.search(r'<header\s(.*?)/>', ''.join(text_head), re.S)
            head = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))) if m else {}
            if head:
                cols.sort()
                return head, cols
    head, cols = {}, []
    for _, el in ET.iterparse(sol_path, events=('end',)):
        if el.tag == 'header':
            head = dict(el.attrib)
        elif el.tag == 'variable':
            a = el.attrib
            cols.append((int(a.get('index', len(cols))), a['name'], a.get('status', ''), float(a.get('value', 0)),
                         float(a.get('reducedCost', 0) or 0)))
            el.clear()
        elif el.tag == 'constraint':
            el.clear()
    cols.sort()
    return head, cols


def glpk_counts(text):
    """Rows, columns and non-zeros glpsol reports when it writes the problem."""
    c = {}
    for key, pat in (('rows', r'Number of rows\s*=\s*(\d+)'), ('columns', r'Number of columns\s*=\s*(\d+)'),
                     ('nz', r'Number of non-zeros \(matrix\)\s*=\s*(\d+)'),
                     ('nzobj', r'Number of non-zeros \(objrow\)\s*=\s*(\d+)')):
        m = re.search(pat, text)
        c[key] = int(m.group(1)) if m else 0
    return c


def objective_name(lp_path):
    with open(lp_path, encoding='latin-1') as fh:
        for ln in fh:
            m = re.match(r'^\s*(\S+):', ln)
            if m and not ln.lstrip().startswith('\\'):
                return mathprog_name(m.group(1))
    return ''


def write_output(output, problem, counts, status, objective, obj_name, columns, bounds):
    with open(output, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(f'Problem:    {problem}\n')
        fh.write(f'Rows:       {counts["rows"]}\n')
        fh.write(f'Columns:    {counts["columns"]}\n')
        fh.write(f'Non-zeros:  {counts["nz"]}\n')
        fh.write(f'Status:     {status}\n')
        fh.write(f'Objective:  {obj_name} = {objective:.10g} (MINimum)\n\n')
        fh.write('   No. Column name  St   Activity     Lower bound   Upper bound    Marginal\n')
        fh.write('------ ------------ -- ------------- ------------- ------------- -------------\n')
        for j, (_, lp_name, st, value, dual) in enumerate(columns, start=1):
            lo, up = bounds.get(lp_name, (0.0, None))
            fh.write(column_line(j, mathprog_name(lp_name), GLPK_STAT.get(st, 'B '), value, lo, up, dual))
        fh.write('\nEnd of output\n')


def run_cplex(commands, workdir):
    """cplex -c <commands> from a scratch folder (CPLEX opens cplex.log in its working folder before the
    logfile command moves it)."""
    return subprocess.run(['cplex', '-c'] + commands, cwd=workdir, capture_output=True, text=True,
                          encoding='utf-8', errors='replace')


def cplex_status_from_log(text):
    t = text.lower()
    if 'infeasible' in t:
        return 3
    if 'unbounded' in t:
        return 2
    return None


def conflict(lp, output, threads, workdir):
    clp = output + '.clp'
    if os.path.exists(clp):
        os.remove(clp)
    r = run_cplex([f'set logfile {output}.conflict.log', f'read {lp}', f'set threads {threads}', 'tools conflict',
                   f'write {clp}'], workdir)
    txt = output + '.conflict.txt'
    with open(txt, 'w', encoding='utf-8', newline='\n') as fh:
        if os.path.exists(clp):
            fh.write('Conflict of CPLEX\'s conflict refiner, under the MathProg names\n')
            with open(clp, encoding='latin-1') as g:
                for ln in g:
                    if ln.startswith('\\Problem name:'):
                        ln = '\\Problem name: ' + Path(lp).name + '\n'
                    fh.write(re.sub(r'\S+', lambda m: mathprog_name(m.group(0)) if '(' in m.group(0) else m.group(0),
                                    ln))
            os.remove(clp)
        else:
            fh.write('CPLEX\'s conflict refiner wrote no conflict.\n' + r.stdout[-4000:])
    return txt


def solve_cplex(model, data, output, table):
    threads = int(table.get('cplex_threads', 8))
    seed = int(table.get('cplex_random_seed', 12345))
    t0 = time.time()
    lp, sol, clog = output + '.lp', output + '.sol', output + '.cplex.log'
    for p in (lp, sol, output):
        if os.path.exists(p):
            os.remove(p)
    for p in (lp, sol, clog):
        if ' ' in os.path.abspath(p):
            sys.stderr.write(f'solve.py: CPLEX commands take no space in a path: {p}\n')
            return 1
    g = subprocess.run(['glpsol', '-m', model, '-d', data, '--wlp', lp, '--check'], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    sys.stdout.write(g.stdout)
    sys.stderr.write(g.stderr)
    counts = glpk_counts(g.stdout)
    if g.returncode != 0 or not os.path.exists(lp):
        log_solve(data=rel(data), output=rel(output), solver='cplex', status='no output',
                  seconds=round(time.time() - t0, 1), detail=f'glpsol --check exit {g.returncode}')
        return g.returncode or 1
    t_lp = time.time() - t0
    work = tempfile.mkdtemp(prefix='solve_')
    try:
        a_lp, a_sol, a_log = (os.path.abspath(p) for p in (lp, sol, clog))
        r = run_cplex([f'set logfile {a_log}', f'read {a_lp}', f'set threads {threads}', f'set randomseed {seed}',
                       'set parallel 1', 'optimize', f'write {a_sol}'], work)
        sys.stdout.write(r.stdout[-3000:])
        if 'Error  1016' in r.stdout or 'size limits exceeded' in r.stdout.lower():
            detail = 'CPLEX licence size limit'
            log_solve(data=rel(data), output=rel(output), solver='cplex', status='no output',
                      seconds=round(time.time() - t0, 1), cplex_log=rel(clog), detail=detail)
            return 1
        problem = Path(model).stem
        obj_name = objective_name(a_lp)
        if os.path.exists(a_sol):
            head, cols = read_sol(a_sol)
            code = int(head.get('solutionStatusValue', 0))
            objective = float(head.get('objectiveValue', 0))
            status = CPLEX_TO_GLPK.get(code, 'UNDEFINED')
            bounds = read_lp_bounds(a_lp)
            write_output(output, problem, counts, status, objective, obj_name, cols, bounds)
            detail = f'cplex {head.get("solutionStatusString", "")}; columns {len(cols)} of {counts["columns"]}'
            if os.path.getsize(a_sol) > SOL_KEEP_MAX_BYTES:
                os.remove(a_sol)
        else:
            code = cplex_status_from_log(r.stdout) or 0
            status = 'UNDEFINED'
            write_output(output, problem, counts, status, 0.0, obj_name, [], {})
            detail = 'cplex wrote no solution' + ('; infeasible' if code in INFEASIBLE_CODES else
                                                 '; unbounded' if code == 2 else '')
        if code in INFEASIBLE_CODES:
            txt = conflict(a_lp, os.path.abspath(output), threads, work)
            detail += f'; conflict in {Path(txt).name}'
        os.remove(a_lp)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    s_status, s_obj = header_of(output)
    log_solve(data=rel(data), output=rel(output), solver='cplex', status=s_status, objective=s_obj,
              seconds=round(time.time() - t0, 1), cplex_log=rel(clog),
              detail=f'{detail}; translation {t_lp:.1f} s')
    return 0 if r.returncode == 0 else r.returncode


def clear_old(output):
    """Delete the output and the conflict files an earlier solve of the same output left, so that no reader takes
    them for the result of this solve."""
    for suffix in OLD_FILE_SUFFIXES:
        if os.path.exists(output + suffix):
            os.remove(output + suffix)


def failed(data, output, solver, why):
    sys.stderr.write(f'solve.py: FAILED, {why}\n')
    log_solve(data=rel(data), output=rel(output), solver=solver, status='FAILED', detail=why)
    return 1


def counts(rc, output):
    """0 when the solver ended and this solve's output holds the status OPTIMAL, else 1 (FAILED)."""
    status = header_of(output)[0] if os.path.exists(output) else ''
    if rc == 0 and status == OPTIMAL:
        return 0
    sys.stderr.write(f'solve.py: FAILED, solver exit {rc}, status {status or "no output"} in {output}\n')
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('-m', required=True, help='MathProg model file')
    ap.add_argument('-d', required=True, help='data file')
    ap.add_argument('-o', required=True, help='output file (GLPK -o layout)')
    ap.add_argument('--table', default=str(TABLE), help='solver table (default config/execution/solver.csv)')
    a = ap.parse_args(argv)
    clear_old(a.o)
    table = read_table(a.table)
    solver = table.get('solver', '').strip().lower()
    if solver not in ('glpk', 'cplex'):
        return failed(a.d, a.o, solver, f'unknown solver {solver!r} in {a.table}')
    for exe in ['glpsol'] + (['cplex'] if solver == 'cplex' else []):
        if shutil.which(exe) is None:
            return failed(a.d, a.o, solver, f'{exe} is not on PATH')
    rc = solve_glpk(a.m, a.d, a.o) if solver == 'glpk' else solve_cplex(a.m, a.d, a.o, table)
    return counts(rc, a.o)


if __name__ == '__main__':
    sys.exit(main())
