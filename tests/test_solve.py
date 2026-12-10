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
        out, _ = _solve('glpk', INFEASIBLE, d)
        assert SV.header_of(out)[0] == 'UNDEFINED'


def test_cplex_infeasible_status_and_conflict():
    _need('glpsol')
    _need('cplex')
    with tempfile.TemporaryDirectory() as d:
        out, r = _solve('cplex', INFEASIBLE, d)
        out_g, _ = _solve('glpk', INFEASIBLE, d)
        assert SV.header_of(out) == SV.header_of(out_g) == ('UNDEFINED', '0')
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
