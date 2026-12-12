"""Stage 4 solves: every Stage 4 data file of the energy-chain models, through solve.py, in the order the run needs.

    py -I stage4_run.py                      every step below, in order
    py -I stage4_run.py --steps opt ltsopt   only the named steps (base, opt, ltsopt-limits, ltsopt, cases)
    py -I stage4_run.py --files <data> ...   only the given data files, in the given order
Options: --root DIR, --countries ..., --jobs N (solves at the same time within one step; default 1),
         --log FILE (CSV, one row per solve or limit step: step, model, scenario, case, data file, status,
         objective, seconds, note).

Each output is written beside its data file, as Stage 3 writes it: <folder>/<folder>.txt -> <folder>/<folder>_output.txt.
The solver is the one of config/execution/solver.csv (solve.py). The models are the energy-chain models of
config/gates/models.csv (kind energy or transport); the folders and the order come from the tables:

  base           the scenarios of group in_use of config/scenarios/scenario_catalogue.csv, for the models without
                 Stage 3 (models table, stage3 not yes), from their compiled <scenario>_0 files;
  opt            the scenario of role opt, every model;
  ltsopt-limits  for each country with a model of kind energy: stage4_apply.py ltsopt-limits from the solved
                 output of the scenario of role lts of the same run (the LTS-OPT emission limits, which
                 stage4_apply.py ltsopt already writes from the same output since LAC_RUN_FIX; the step writes them
                 again); the limits are written only when the solve log of the run (the file LAC_SOLVE_LOG names,
                 where solve.py records every solve) shows the last solve of that output OPTIMAL; any other country
                 gets no limits and its LTSOPT file is not solved;
  ltsopt         the scenario of role lts_optimal, every model;
  cases          every case of config/scenarios/stage4_cases.csv (in table order) on the scenarios of group in_use
                 and the scenario of role opt (never on lts_optimal), every model.

A data file that does not exist is recorded and skipped. A solve counts only when solve.py exits 0 (this solve
wrote its output and the status is OPTIMAL); any other solve is recorded FAILED with an empty objective, and an
output file is read only after the solve of this call wrote it (it is deleted before solve.py starts). The run goes
on with every solve that does not depend on a failed one; the exit code is 1 when any record of the call is not
OPTIMAL (for the ltsopt-limits step: not written), else 0.
"""
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT  # noqa: E402
import solve as SV  # noqa: E402
import stage4_apply as S4  # noqa: E402

ROOT = LT.ROOT
STEPS = ['base', 'opt', 'ltsopt-limits', 'ltsopt', 'cases']
LOG_FIELDS = ['time_utc', 'step', 'model', 'scenario', 'case', 'data', 'status', 'objective', 'seconds', 'note']
PASSED = {'OPTIMAL', 'written'}  # the record of a solve that counts and of LTS-OPT limits that were written


def output_of(data):
    return data.with_name(data.stem + '_output.txt')


def placeholders_left(data):
    """True while an LTSOPT file still holds the comment line stage4_apply.py ltsopt writes over its placeholder
    limits and ltsopt-limits removes when it writes the solved LTS emissions."""
    with open(data, encoding='utf-8', errors='replace') as fh:
        return any(ln.startswith('# LTSOPT: the AnnualEmissionLimit values') for ln in fh)


def model_file(root, m):
    return root / LT.folder_rel('areas') / m['path'] / LT.country(m['country'])['osemosys_file']


def case_names(root):
    out = []
    for r in S4._csv(root / 'config' / 'scenarios' / 'stage4_cases.csv'):
        if r['case'] not in out:
            out.append(r['case'])
    return out


def plan(root, steps, countries):
    """[(step, model row, scenario, case, data file)] in run order."""
    cat = S4.catalogue(root)
    base_scen = LT.scenarios()
    opt, ltsopt = cat['opt']['scenario'], cat['lts_optimal']['scenario']
    ms = [m for m in S4.models(root) if not countries or m['country'] in countries]
    out = []
    if 'base' in steps:
        out += [('base', m, s, '', S4.data_path(root, m, s)) for m in ms if m.get('stage3') != 'yes' for s in base_scen]
    if 'opt' in steps:
        out += [('opt', m, opt, '', S4.out_path(root, m, opt)) for m in ms]
    if 'ltsopt-limits' in steps:
        out += [('ltsopt-limits', m, ltsopt, '', S4.out_path(root, m, ltsopt)) for m in ms if m['kind'] == 'energy']
    if 'ltsopt' in steps:
        out += [('ltsopt', m, ltsopt, '', S4.out_path(root, m, ltsopt)) for m in ms]
    if 'cases' in steps:
        for case in case_names(root):
            for s in base_scen + [opt]:
                out += [('cases', m, s, case, S4.out_path(root, m, f'{s}_{case}')) for m in ms]
    return out


class Run:
    def __init__(self, root, log, jobs):
        self.root, self.log, self.jobs = root, log, jobs
        self.blocked = set()  # countries whose LTSOPT limits were not written
        self.not_passed = []  # records of this call that are not OPTIMAL (or limits not written)

    def record(self, **kw):
        kw['time_utc'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        print(' '.join(f'{k}={kw.get(k, "")}' for k in LOG_FIELDS[1:]), flush=True)
        if kw.get('status') not in PASSED:
            self.not_passed.append(kw)
        if not self.log:
            return
        new = not os.path.exists(self.log) or os.path.getsize(self.log) == 0
        with open(self.log, 'a', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, LOG_FIELDS, lineterminator='\n', extrasaction='ignore')
            if new:
                w.writeheader()
            w.writerow({k: kw.get(k, '') for k in LOG_FIELDS})

    def rel(self, p):
        try:
            return Path(p).resolve().relative_to(self.root).as_posix()
        except ValueError:
            return str(p)

    def solve(self, item):
        step, m, s, case, data = item
        base = dict(step=step, model=m['model'], scenario=s, case=case, data=self.rel(data))
        if step == 'ltsopt' and m['kind'] == 'energy' and m['country'] in self.blocked:
            self.record(**base, status='not solved', note='no LTS-OPT limits for this country')
            return
        if not data.exists():
            self.record(**base, status='no data file')
            return
        if step == 'ltsopt' and m['kind'] == 'energy' and placeholders_left(data):
            self.record(**base, status='not solved', note='the LTS-OPT limits are still placeholders')
            return
        out = output_of(data)
        SV.clear_old(str(out))  # an output of an earlier solve is never read as the result of this one
        t0 = time.time()
        r = subprocess.run([sys.executable, '-I', str(Path(__file__).parent / 'solve.py'), '-m', str(model_file(self.root, m)),
                            '-d', str(data), '-o', str(out)], cwd=str(data.parent), capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        if r.returncode == 0:
            status, obj = SV.header_of(out)
            self.record(**base, status=status, objective=obj, seconds=round(time.time() - t0, 1))
            return
        shown = SV.header_of(out)[0] if out.exists() else 'no output'
        note = f'solve.py exit {r.returncode}, output status {shown}: ' + (r.stderr or r.stdout)[-300:].strip()
        conflict = Path(str(out) + '.conflict.txt')
        if conflict.exists():
            note += f'; conflict in {conflict.name}'
        self.record(**base, status='FAILED', objective='', seconds=round(time.time() - t0, 1), note=note)

    def limits(self, item):
        _, m, s, _, data = item
        cat = S4.catalogue(self.root)
        lts = S4.data_path(self.root, m, cat['lts']['scenario'])
        out = output_of(lts)
        base = dict(step='ltsopt-limits', model=m['model'], scenario=s, data=self.rel(data))
        status = solved_in_this_run(out)
        if status != SV.OPTIMAL:
            self.blocked.add(m['country'])
            self.record(**base, status='not written', note=f'LTS output {self.rel(out)}: {status}')
            return
        t0 = time.time()
        r = subprocess.run([sys.executable, '-I', str(Path(__file__).parent / 'stage4_apply.py'), 'ltsopt-limits', '--lts-output',
                            str(out), '--country', m['country'], '--root', str(self.root)], cwd=str(self.root),
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode != 0:
            self.blocked.add(m['country'])
        self.record(**base, status='written' if r.returncode == 0 else 'failed', seconds=round(time.time() - t0, 1),
                    note=f'from {self.rel(out)}' + ('' if r.returncode == 0 else '; ' + r.stderr[-300:].strip()))

    def run(self, items):
        step_order = []
        for it in items:
            if it[0] not in step_order:
                step_order.append(it[0])
        for step in step_order:
            group = [it for it in items if it[0] == step]
            if step == 'ltsopt-limits':
                for it in group:
                    self.limits(it)
            elif self.jobs > 1:
                with ThreadPoolExecutor(self.jobs) as ex:
                    list(ex.map(self.solve, group))
            else:
                for it in group:
                    self.solve(it)
        return len(self.not_passed)


def solved_in_this_run(out):
    """The status of the last solve of output file out in the solve log of the run (the file LAC_SOLVE_LOG names,
    one row per solve.py call), 'not in the solve log of the run' when no row names it."""
    log = os.environ.get('LAC_SOLVE_LOG')
    rows = S4._csv(Path(log)) if log and os.path.exists(log) else []
    mine = [r for r in rows if (SV.ROOT / r['output']).resolve() == Path(out).resolve()]
    return mine[-1]['status'] if mine else 'not in the solve log of the run'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', default=str(ROOT))
    ap.add_argument('--steps', nargs='*', default=STEPS, choices=STEPS)
    ap.add_argument('--files', nargs='*', default=[])
    ap.add_argument('--countries', nargs='*', default=[])
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--log', default='')
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    items = plan(root, STEPS if a.files else a.steps, a.countries)
    if a.files:
        want = [Path(f).resolve() for f in a.files]
        by = {it[4].resolve(): it for it in items if it[0] != 'ltsopt-limits'}
        missing = [f for f in want if f not in by]
        if missing:
            raise SystemExit('not a Stage 4 data file of the tables: ' + ', '.join(map(str, missing)))
        items = [by[f] for f in want]
    run = Run(root, a.log, a.jobs)
    run.run(items)
    for r in run.not_passed:
        print(f"not OPTIMAL: {r.get('step')} {r.get('model')} {r.get('scenario')} {r.get('case')}: {r.get('status')}",
              file=sys.stderr)
    return 1 if run.not_passed else 0


if __name__ == '__main__':
    sys.exit(main())
