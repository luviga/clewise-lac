"""Tests for solve.py on the small model of tests/solve/ (one unique optimum, and an infeasible data file).

Each solver is chosen by a solver table written to a temporary folder, as config/execution/solver.csv chooses it
for a run. A test that needs CPLEX is skipped with a message when cplex is not on PATH; one that needs glpsol is
skipped when glpsol is not on PATH.

Run:  py test_solve.py      or      py -m pytest test_solve.py
"""
from __future__ import annotations

import csv
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # the repository root
sys.path.insert(0, str(HERE))
import clewise  # noqa: E402,F401

import solve as SV  # noqa: E402
from stage3_results import parse_glpk_output  # noqa: E402

CASE = HERE / 'tests' / 'solve'
MODEL, DATA, INFEASIBLE = CASE / 'model.txt', CASE / 'data.txt', CASE / 'data_infeasible.txt'
EXPECTED = {('P1', '2025'): 6.0, ('P1', '2030'): 5.0, ('P2', '2025'): 4.0, ('P2', '2030'): 15.0}
EXPECTED_OBJECTIVE = 52.0


class Skip(Exception):
    pass


def _need(exe):
    if shutil.which(exe) is None:
        msg = f'{exe} is not on PATH: test skipped'
        print(msg)
        try:
            import pytest
            pytest.skip(msg)
        except ImportError:
            raise Skip(msg)


def _table(folder, solver):
    rows = list(csv.DictReader(open(SV.TABLE, encoding='utf-8')))
    p = Path(folder) / f'solver_{solver}.csv'
    with open(p, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, ['key', 'value', 'basis'], lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow(dict(r, value=solver) if r['key'] == 'solver' else r)
    return p


def _solve(solver, data, folder):
    out = Path(folder) / f'{solver}_{data.stem}_output.txt'
    env = dict(os.environ)
    env['LAC_SOLVE_LOG'] = str(Path(folder) / 'solve_log.csv')
    r = subprocess.run([sys.executable, '-I', str(HERE / 'clewise' / 'pipeline' / 'solve.py'), '-m', str(MODEL), '-d', str(data), '-o', str(out),
                        '--table', str(_table(folder, solver))], capture_output=True, text=True, env=env)
    return out, r


def _rel_tol():
    return float(SV.read_table()['two_solver_objective_rel_tol'])


def _check_optimum(out):
    status, objective = SV.header_of(out)
    assert status == 'OPTIMAL', status
    assert abs(float(objective) - EXPECTED_OBJECTIVE) <= _rel_tol() * EXPECTED_OBJECTIVE, objective
    got = {idx: v for idx, v in parse_glpk_output(out, ['Activity'])['Activity']}
    assert set(got) == set(EXPECTED), got
    for k, v in EXPECTED.items():
        assert abs(got[k] - v) <= _rel_tol() * max(1.0, abs(v)), (k, got[k], v)
    return float(objective), got


def test_glpk_optimum_read_by_parse_glpk_output():
    _need('glpsol')
    with tempfile.TemporaryDirectory() as d:
        out, r = _solve('glpk', DATA, d)
        assert r.returncode == 0, r.stderr
        _check_optimum(out)
        log = list(csv.DictReader(open(Path(d) / 'solve_log.csv', encoding='utf-8')))
        assert len(log) == 1 and log[0]['solver'] == 'glpk' and log[0]['status'] == 'OPTIMAL', log


def test_cplex_optimum_equals_glpk():
    _need('glpsol')
    _need('cplex')
    with tempfile.TemporaryDirectory() as d:
        out_c, r = _solve('cplex', DATA, d)
        assert r.returncode == 0, r.stderr
        obj_c, got_c = _check_optimum(out_c)
        out_g, _ = _solve('glpk', DATA, d)
        obj_g, got_g = _check_optimum(out_g)
        assert abs(obj_c - obj_g) <= _rel_tol() * abs(obj_g)
        assert got_c == got_g
        assert not Path(str(out_c) + '.lp').exists()  # the problem file is deleted after the solve
        log = list(csv.DictReader(open(Path(d) / 'solve_log.csv', encoding='utf-8')))
        assert log[0]['solver'] == 'cplex' and log[0]['cplex_log'], log


def test_name_with_indices_maps_back():
    assert SV.mathprog_name('Activity(P1,2025)') == 'Activity[P1,2025]'
    assert SV.mathprog_name('AnnualEmissions(RE1,CO2e~x,2030)') == 'AnnualEmissions[RE1,CO2e-x,2030]'
    assert SV.mathprog_name('TotalCost') == 'TotalCost'


def test_converter_layout_read_by_parse_glpk_output():
    """Every name stands on its own line and the values follow on the next (glpsol's layout for a long name; a
    short name first in the CPLEX order must not break the pairs parse_glpk_output reads)."""
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / 'out.txt'
        counts = {'rows': 3, 'columns': 3, 'nz': 4}
        cols = [(0, 'TotalCost', 'BS', 52.0, 0.0), (1, 'AnnualEmissions(RE1,CO2e~x,2030)', 'BS', 1234567.891, 0.0),
                (2, 'NewCapacity(RE1,PP,2030)', 'LL', 0.0, 2.5)]
        bounds = {'NewCapacity(RE1,PP,2030)': (0.0, 10.0)}
        SV.write_output(str(out), 'model', counts, 'OPTIMAL', 52.0, 'cost', cols, bounds)
        text = out.read_text(encoding='utf-8')
        assert 'Status:     OPTIMAL\n' in text and 'Objective:  cost = 52 (MINimum)\n' in text
        assert '     1 TotalCost\n                    B             52             0' in text
        assert '     2 AnnualEmissions[RE1,CO2e-x,2030]\n                    B    1.23457e+06' in text
        assert '     3 NewCapacity[RE1,PP,2030]\n                    NL             0             0            10' in text
        got = parse_glpk_output(out, ['AnnualEmissions'])['AnnualEmissions']
        assert got == [(('RE1', 'CO2e-x', '2030'), 1234570.0)], got


def test_lp_bounds_read():
    with tempfile.TemporaryDirectory() as d:
        lp = Path(d) / 'p.lp'
        lp.write_text('Minimize\n obj: + x\nSubject To\n c: + x + y >= 1\nBounds\n 0 <= a(1) <= 4\n b(2) >= 3\n'
                      ' -inf <= c(3) <= 5\n d(4) = 7\n e(5) free\nEnd\n', encoding='latin-1')
        b = SV.read_lp_bounds(lp)
        assert b == {'a(1)': (0.0, 4.0), 'b(2)': (3.0, None), 'c(3)': (None, 5.0), 'd(4)': (7.0, 7.0),
                     'e(5)': (None, None)}, b


def test_glpk_infeasible_status():
    _need('glpsol')
    with tempfile.TemporaryDirectory() as d:
        out, r = _solve('glpk', INFEASIBLE, d)
        assert SV.header_of(out)[0] == 'UNDEFINED'
        assert r.returncode == 1, (r.returncode, r.stderr)  # (b) an infeasible model does not count


OLD_OPTIMAL = 'Problem:    model\nRows:       1\nColumns:    1\nNon-zeros:  1\nStatus:     OPTIMAL\n' \
              'Objective:  cost = 52 (MINimum)\n\nEnd of output\n'


def test_old_optimal_output_is_not_read_when_the_solver_cannot_start():
    """(a) An OPTIMAL output and a conflict file left by an earlier solve sit beside a call of solve.py whose solver
    is not on PATH: the call is reported FAILED in the solve log, exits 1, and the old files are gone."""
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / 'glpk_data_output.txt'
        out.write_text(OLD_OPTIMAL, encoding='utf-8')
        Path(str(out) + '.conflict.txt').write_text('old conflict\n', encoding='utf-8')
        env = dict(os.environ, PATH=os.path.dirname(sys.executable), LAC_SOLVE_LOG=str(Path(d) / 'solve_log.csv'))
        r = subprocess.run([sys.executable, '-I', str(HERE / 'clewise' / 'pipeline' / 'solve.py'), '-m', str(MODEL),
                            '-d', str(DATA), '-o', str(out), '--table', str(_table(d, 'glpk'))],
                           capture_output=True, text=True, env=env)
        assert r.returncode == 1, (r.returncode, r.stderr)
        assert not out.exists() and not Path(str(out) + '.conflict.txt').exists()
        log = list(csv.DictReader(open(Path(d) / 'solve_log.csv', encoding='utf-8')))
        assert [x['status'] for x in log] == ['FAILED'], log


def stage4_with_one_failed_solve(folder):
    """stage4_run.py's main on two solves of the small model (one feasible, one infeasible beside an OPTIMAL output
    left by an earlier solve), with the plan and the model file of the tables replaced by these. Returns main's exit
    code and the rows of its log."""
    import stage4_run as R4
    items = []
    for name, src in (('OK', DATA), ('BAD', INFEASIBLE)):
        f = Path(folder) / name / f'{name}.txt'
        f.parent.mkdir(parents=True)
        shutil.copy(src, f)
        items.append(('opt', dict(model='SMALL', kind='transport', country='', path=''), name, '', f))
    R4.output_of(items[1][4]).write_text(OLD_OPTIMAL, encoding='utf-8')
    R4.plan = lambda root, steps, countries: items
    R4.model_file = lambda root, m: MODEL
    log = Path(folder) / 'stage4_log.csv'
    rc = R4.main(['--root', str(folder), '--log', str(log)])
    return rc, list(csv.DictReader(open(log, encoding='utf-8')))


def test_stage4_run_exits_1_when_one_solve_fails():
    """(c) The infeasible solve is recorded FAILED with an empty objective (the OPTIMAL output an earlier solve left
    is not read), the feasible one OPTIMAL, and main exits 1."""
    _need('glpsol')
    _need('cplex')
    with tempfile.TemporaryDirectory() as d:
        rc, log = stage4_with_one_failed_solve(d)
        got = {r['scenario']: (r['status'], r['objective']) for r in log}
        assert rc == 1, (rc, log)
        assert got['BAD'] == ('FAILED', '') and got['OK'][0] == 'OPTIMAL', got


def test_run_stops_when_stage4_run_exits_1():
    """(d) The Stage 4 step of run.py stops the run when stage4_run.py exits 1: run.py calls, in place of
    stage4_run.py, a file that runs stage4_run.py's main on the solves of test (c) and exits with its code."""
    _need('glpsol')
    _need('cplex')
    import importlib.util
    from types import SimpleNamespace
    spec = importlib.util.spec_from_file_location('lac_run_command', HERE / 'run.py')
    RUN = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(RUN)
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'stage4_run.py').write_text(
            'import sys\n'
            f'sys.path.insert(0, {str(HERE / "tests")!r})\n'
            'import test_solve as T\n'
            f'sys.exit(T.stage4_with_one_failed_solve({str(Path(d) / "solves")!r})[0])\n', encoding='utf-8')
        RUN.PIPE, RUN.PY = Path(d), sys.executable
        r = RUN.Run.__new__(RUN.Run)
        ws = RUN.LT.folder('workspace') / 'test_run_stops_when_stage4_run_exits_1'  # run.py names logs under the root
        r.a, r.ws, r.env, r.jobs, r.ref_rows = SimpleNamespace(reference=''), ws, dict(os.environ), 1, []
        ws.mkdir(parents=True, exist_ok=True)
        r.stage4_files = lambda steps: [str(Path(d) / 'any.txt')]
        try:
            r.stage4_solve('stage4_solves', ['opt'])
        except RUN.Stop as e:
            assert 'stage4_solves exit 1' in str(e), e
        else:
            raise AssertionError('the run went on after stage4_run.py exit 1')
        finally:
            shutil.rmtree(ws, ignore_errors=True)


def test_cplex_infeasible_status_and_conflict():
    _need('glpsol')
    _need('cplex')
    with tempfile.TemporaryDirectory() as d:
        out, r = _solve('cplex', INFEASIBLE, d)
        out_g, _ = _solve('glpk', INFEASIBLE, d)
        assert SV.header_of(out) == SV.header_of(out_g) == ('UNDEFINED', '0')
        assert r.returncode == 1, (r.returncode, r.stderr)  # (b) an infeasible model does not count
        conflict = Path(str(out) + '.conflict.txt')
        assert conflict.exists()
        text = conflict.read_text(encoding='utf-8')
        assert 'MeetDemand[2025]' in text and 'Activity[P1,2025]' in text, text


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]

if __name__ == '__main__':
    failed = 0
    for t in TESTS:
        try:
            t()
            print(f'PASS {t.__name__}')
        except Skip as exc:
            print(f'SKIP {t.__name__}: {exc}')
        except Exception as exc:  # report every test, then fail
            failed += 1
            print(f'FAIL {t.__name__}: {exc!r}'[:600])
    sys.exit(1 if failed else 0)
