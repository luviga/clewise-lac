"""Steps 2, 5 and 6: writes the scenario rows of the two Jamaica sector workbooks (B1_Scenario_Config.xlsx) through
ao_safe_save.py, under the shared Excel lock. Every number comes from the compiled BAU inputs of the same run
(B1_Output_Params/BAU), from the published values of measures.csv (job folder) or from a rule stated here; formula
cells are never overwritten (they follow the cells they read).

JAM_AFOLU
  history   every constant cell of an NDC or LTS row in a year up to history_end_year takes the compiled BAU value.
  NDC       measures of measures.csv (scenario NDC) replace the NDC demand of their forest class:
            demand(y) = BAU(y) + delta(y), delta linear from 0 in the last history year to each dated value, held
            after the last date; the activity band of the land-use technology of that class is scaled by the ratio
            new demand / old demand (the LU_FOR band is a sum formula of the class bands and follows).
  LTS       every LTS row takes the NDC row values in every year (LTS equals NDC through 2035); after 2035 the LTS
            measures of measures.csv apply on top of the NDC values (delta from 2035 on, as above), bands scaled the
            same way; the LTS-only row (EmissionActivityRatio LU_CROP) keeps its values after 2035.
JAM_WASTE
  NDC       a new NDC scenario row (Scenarios sheet) and a copy of every BAU row of the Waste sheet (NDC equals BAU).
  LTS       history and 2025 to 2035 cells take the compiled BAU value (LTS equals NDC equals BAU through 2035);
            the LTS waste demand row E5TSWTSW (a constant 2.56 percent above BAU in every year, history included,
            not a measure) is switched off (Built-in Parameter-Set NO), so LTS takes the BAU demand.
Writes work/scaling_cells.csv, work/history_cells.csv and work/structure_cells.csv in the job folder.
Usage: python -I edit_workbooks.py [--dry]"""
import csv
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402

sys.path.insert(0, str(J.ROOT))
import lac_tables as LT  # noqa: E402
from ao_safe_save import save_ao_safely  # noqa: E402

DRY = '--dry' in sys.argv
HIST = int(LT.controller('history_end_year'))
NDC_END = 2035
LOCK = Path(J.M._cfg['excel_lock'])   # shared lock folder of the parallel jobs, from machine.json
WORK = J.JOB / 'work'
WORK.mkdir(exist_ok=True)
scaling, history, structure = [], [], []
DUPS = []
CUR = ['']


def lock():
    t0 = time.time()
    while True:
        try:
            LOCK.mkdir()
            (LOCK / 'owner.txt').write_text(f'LAC_SECTORS_JAM {datetime.now(timezone.utc).isoformat()}\n')
            return
        except FileExistsError:
            ow = LOCK / 'owner.txt'
            if ow.exists() and time.time() - ow.stat().st_mtime > 1800:
                print('stale lock removed:', ow.read_text().strip())
                structure.append(['lock', '', '', '', 'stale lock removed', ow.read_text().strip()])
                for f in LOCK.iterdir():
                    f.unlink()
                LOCK.rmdir()
                continue
            if time.time() - t0 > 7200:
                raise SystemExit('Excel lock held for two hours')
            time.sleep(30)


def unlock():
    for f in LOCK.iterdir():
        f.unlink()
    LOCK.rmdir()


def bau_lookup(model):
    """{(parameter, set item): {year: value}} of the compiled BAU inputs (TECHNOLOGY or FUEL as set item)."""
    res = {}
    for p, (rows, cols) in J.read_scenario(J.ROOT, model, 'BAU').items():
        for k, v in rows.items():
            y = J.year_of(k, cols)
            if y is None:
                continue
            item = k[cols.index('TECHNOLOGY')] if 'TECHNOLOGY' in cols and k[cols.index('TECHNOLOGY')] else \
                (k[cols.index('FUEL')] if 'FUEL' in cols and k[cols.index('FUEL')] else
                 (k[cols.index('EMISSION')] if 'EMISSION' in cols else ''))
            res.setdefault((p, item), {})[y] = float(v if not isinstance(v, list) else v[0])
    return res


def measures():
    rows = list(csv.DictReader(open(J.JOB / 'measures.csv', encoding='utf-8')))
    out = {}
    for r in rows:
        if r['loaded'] != 'yes':
            continue
        out.setdefault((r['scenario'], r['demand']), []).append(r)
    return out


def delta_path(points, y):
    """Linear path through (year, delta) points, 0 before the first, held after the last."""
    if y <= points[0][0]:
        return points[0][1] if y == points[0][0] else (0.0 if points[0][1] == 0 else None)
    for (y0, d0), (y1, d1) in zip(points, points[1:]):
        if y0 <= y <= y1:
            return d0 + (d1 - d0) * (y - y0) / (y1 - y0)
    return points[-1][1]


def is_formula(c):
    return isinstance(c.value, str) and c.value.startswith('=')


def rows_of(ws):
    hdr = [c.value for c in ws[1]]
    years = {h: i for i, h in enumerate(hdr) if isinstance(h, int)}
    out, seen = [], set()
    pi = hdr.index('Parameter')
    si = hdr.index('Tech_Set') if 'Tech_Set' in hdr else (hdr.index('Set') if 'Set' in hdr else None)
    for r in ws.iter_rows(min_row=2):
        if not r[0].value:
            continue
        k = (r[0].value, r[pi].value, r[si].value if si is not None else None)
        if k in seen:
            DUPS.append([CUR[0], ws.title, r[0].row, *k])
            continue   # the B1 runner applies only the first row of a scenario, parameter and set
        seen.add(k)
        out.append(r)
    return hdr, years, out


def setc(model, ws, cell, new, log, kind, extra):
    old = cell.value
    if isinstance(old, (int, float)) and abs(float(old) - new) <= 1e-12 * max(1, abs(new)):
        return
    if kind in ('history', 'LTS equals NDC') and isinstance(old, (int, float)) and round(float(old), 4) == round(new, 4):
        return   # the runner writes both rounded to 4 decimals: the compiled value is already the same
    log.append([model, 'B1_Scenario_Config.xlsx', ws.title, cell.coordinate, *extra, old, new, kind])
    cell.value = new


def afolu():
    m = 'JAM_AFOLU'
    CUR[0] = m
    path = J.ROOT / J.MODELS[m] / 'B1_Scenario_Config.xlsx'
    wbf = load_workbook(path)
    wbv = load_workbook(path, data_only=True)
    bau = bau_lookup(m)
    meas = measures()
    # values of the NDC rows before this job, from the cached values (formulas included)
    old = {}
    for s in ('SmartGrid', 'Efficiency'):
        hdr, years, rows = rows_of(wbv[s])
        for r in rows:
            old[(s, r[0].value, r[1].value, r[2].value)] = {y: r[i].value for y, i in years.items()}
    # 1) history of NDC and LTS rows
    for s in ('SmartGrid', 'Efficiency'):
        hdr, years, rows = rows_of(wbf[s])
        for r in rows:
            sc, par, item = r[0].value, r[1].value, r[2].value
            if sc not in ('NDC', 'LTS'):
                continue
            b = bau.get((par, item), {})
            for y, i in years.items():
                if y <= HIST and y in b and not is_formula(r[i]):
                    setc(m, wbf[s], r[i], b[y], history, 'history', [sc, par, item, y, b[y]])
    # 2) NDC measures on the demand rows and the land-use bands
    new_dem = {}
    band_of = {'E5BOSDEN': 'LU_DEN', 'E5BOSMAN': 'LU_MAN', 'E5BOSSEC': 'LU_SEC', 'E5BOSDRY': 'LU_DRY'}
    for sc in ('NDC', 'LTS'):
        for (msc, dem), mrows in meas.items():
            if msc != sc:
                continue
            pts = sorted({(int(r['year']), float(r['delta (Mha of land; Mt CO2e per year for JAM-T100)'])) for r in mrows})
            start = HIST if sc == 'NDC' else NDC_END
            base_kind = mrows[0]['delta_against']
            pts = [(start, 0.0 if sc == 'NDC' else None)] + pts
            new_dem[(sc, dem)] = (pts, base_kind, [r['value_id'] for r in mrows])
    # NDC first, then LTS (copy of NDC, plus LTS measures after 2035)
    for sc in ('NDC', 'LTS'):
        hdr, years, rows = rows_of(wbf['Efficiency'])
        ndc_vals = {}
        for r in rows:
            if r[0].value == 'NDC':
                ndc_vals[r[2].value] = {y: (r[i].value if not is_formula(r[i]) else old[('Efficiency', 'NDC', r[1].value, r[2].value)][y]) for y, i in years.items()}
        for r in rows:
            if r[0].value != sc or r[1].value != 'SpecifiedAnnualDemand':
                continue
            dem = r[2].value
            b = bau.get(('SpecifiedAnnualDemand', dem), {})
            for y, i in years.items():
                if y <= HIST:
                    continue
                target = None
                if sc == 'LTS':
                    target = ndc_vals[dem][y]
                if (sc, dem) in new_dem:
                    pts, against, vids = new_dem[(sc, dem)]
                    if sc == 'NDC':
                        target = b[y] + delta_path(pts, y)
                    elif y > NDC_END:
                        first = ndc_vals[dem][NDC_END] - b[NDC_END] if against == 'BAU' else 0.0
                        pts2 = [(NDC_END, first)] + [p for p in pts if p[1] is not None]
                        if against == 'BAU':
                            target = b[y] + delta_path(pts2, y)
                        else:   # against NDC: delta added on top of the NDC value of the year
                            pts2 = [(NDC_END, 0.0)] + [p for p in pts if p[1] is not None]
                            target = ndc_vals[dem][y] + delta_path(pts2, y)
                if target is None:
                    continue
                kind = 'measure ' + '+'.join(new_dem[(sc, dem)][2]) if (sc, dem) in new_dem and (sc == 'NDC' or y > NDC_END) else 'LTS equals NDC'
                setc(m, wbf['Efficiency'], r[i], target, scaling, kind, [sc, 'SpecifiedAnnualDemand', dem, y, b.get(y)])
        # bands of the land-use technologies: scaled by new demand / old demand of the same scenario and year
        dem_now = {r[2].value: {y: r[i].value for y, i in years.items()} for r in rows if r[0].value == sc}
        hdr, years_s, rows_s = rows_of(wbf['SmartGrid'])
        for r in rows_s:
            if r[0].value != sc:
                continue
            par, tech = r[1].value, r[2].value
            if sc == 'LTS':
                src = old[('SmartGrid', 'NDC', par, tech)] if ('SmartGrid', 'NDC', par, tech) in old else None
                ndc_row = [x for x in rows_s if x[0].value == 'NDC' and x[1].value == par and x[2].value == tech]
            for y, i in years_s.items():
                if y <= HIST or is_formula(r[i]):
                    continue
                b = bau.get((par, tech), {}).get(y)
                if sc == 'LTS' and par == 'EmissionActivityRatio' and y > NDC_END:
                    key = ('LTS', 'EAR:' + tech)
                    if key in new_dem:
                        # sequestration measure on a land-use technology: EAR = BAU - sequestration / area, the area
                        # being the middle of the compiled BAU activity band of the technology in the measure year
                        pts, against, vids = new_dem[key]
                        ys = [p for p in pts if p[1] is not None]
                        area = {yy: (bau[('TotalTechnologyAnnualActivityLowerLimit', tech)][yy] +
                                     bau[('TotalTechnologyAnnualActivityUpperLimit', tech)][yy]) / 2 for yy, _ in ys}
                        pts2 = [(NDC_END, 0.0)] + [(yy, -q / area[yy]) for yy, q in ys]
                        setc(m, wbf['SmartGrid'], r[i], b + delta_path(pts2, y), scaling,
                             'measure ' + '+'.join(vids), [sc, par, tech, y, b])
                    continue   # other emission factors of the LTS keep their values after 2035 (model's own measures)
                if sc == 'LTS':
                    if not ndc_row:
                        # LTS row without an NDC row: through 2035 it takes the BAU value (LTS equals NDC equals BAU)
                        if y <= NDC_END and b is not None:
                            setc(m, wbf['SmartGrid'], r[i], b, scaling, 'LTS equals NDC', [sc, par, tech, y, b])
                        continue
                    nv = ndc_row[0][i].value
                    if is_formula(ndc_row[0][i]):
                        nv = src[y]
                    setc(m, wbf['SmartGrid'], r[i], nv, scaling, 'LTS equals NDC', [sc, par, tech, y, b])
                if par in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit'):
                    dem = {v: k for k, v in band_of.items()}.get(tech)
                    if dem and (sc, dem) in new_dem and (sc == 'NDC' or y > NDC_END):
                        old_d = old[('Efficiency', 'NDC', 'SpecifiedAnnualDemand', dem)][y]
                        ratio = dem_now[dem][y] / old_d
                        base_v = old[('SmartGrid', 'NDC', par, tech)][y]
                        setc(m, wbf['SmartGrid'], r[i], base_v * ratio, scaling,
                             'band scaled with measure ' + '+'.join(new_dem[(sc, dem)][2]), [sc, par, tech, y, b])
    return wbf, path


def waste():
    m = 'JAM_WASTE'
    CUR[0] = m
    path = J.ROOT / J.MODELS[m] / 'B1_Scenario_Config.xlsx'
    wbf = load_workbook(path)
    bau = bau_lookup(m)
    ws = wbf['Scenarios']
    names = [r[0].value for r in ws.iter_rows(min_row=2)]
    if 'NDC' not in names:
        bau_row = [c.value for c in next(r for r in ws.iter_rows(min_row=2) if r[0].value == 'BAU')]
        new = ['NDC', 'YES', 'NO', 'NDC', 'ref', 'Represents the policies of the Nationally Determined Contribution.']
        ws.append(new[:len(bau_row)])
        structure.append([m, 'Scenarios', f'row {ws.max_row}', 'NDC', 'added', '|'.join(map(str, new))])
    ws = wbf['Waste']
    hdr, years, rows = rows_of(ws)
    bi = hdr.index('Built-in Parameter-Set')
    if not any(r[0].value == 'NDC' for r in rows):
        for r in [r for r in rows if r[0].value == 'BAU']:
            vals = [c.value for c in r]
            if any(isinstance(v, str) and v.startswith('=') for v in vals):
                raise SystemExit('BAU Waste row with a formula: copy by hand')
            vals[0] = 'NDC'
            ws.append(vals)
            structure.append([m, 'Waste', f'row {ws.max_row}', f'NDC {vals[1]} {vals[2]}', 'added (copy of BAU row)', ''])
    hdr, years, rows = rows_of(ws)
    for r in rows:
        sc, par, item = r[0].value, r[1].value, r[2].value
        if sc != 'LTS':
            continue
        if par == 'SpecifiedAnnualDemand' and item == 'E5TSWTSW' and r[bi].value == 'YES':
            structure.append([m, 'Waste', r[bi].coordinate, 'LTS SpecifiedAnnualDemand E5TSWTSW', 'Built-in YES -> NO',
                              'row equals BAU times 1.0256 in every year 2021-2055; LTS takes the BAU demand'])
            r[bi].value = 'NO'
            continue
        b = bau.get((par, item), {})
        for y, i in years.items():
            if y > NDC_END or y not in b or is_formula(r[i]):
                continue
            kind = 'history' if y <= HIST else 'LTS equals NDC'
            setc(m, ws, r[i], b[y], history if y <= HIST else scaling, kind, [sc, par, item, y, b[y]])
    return wbf, path


if __name__ == '__main__':
    import subprocess
    for mm in J.MODELS.values():
        if subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', f'{mm}/B1_Scenario_Config.xlsx'], cwd=J.ROOT).returncode:
            raise SystemExit(f'{mm}/B1_Scenario_Config.xlsx already differs from HEAD: the edit reads the workbook as '
                             'committed on main; restore it first (git checkout HEAD -- <file>)')
    todo = [afolu(), waste()]
    hdr = ['model', 'workbook', 'sheet', 'cell', 'scenario', 'parameter', 'item', 'year', 'BAU value', 'old value', 'new value', 'kind']
    J.write_csv(WORK / 'scaling_cells.csv', hdr, scaling)
    J.write_csv(WORK / 'history_cells.csv', hdr, history)
    J.write_csv(WORK / 'structure_cells.csv', ['model', 'sheet', 'cell', 'item', 'change', 'note'], structure)
    J.write_csv(WORK / 'duplicate_rows.csv', ['model', 'sheet', 'row', 'scenario', 'parameter', 'set'],
                sorted({tuple(map(str, d)) for d in DUPS}))
    print(len(scaling), 'scaling/LTS cells,', len(history), 'history cells,', len(structure), 'structure changes')
    if DRY:
        sys.exit(0)
    for wb, path in todo:
        lock()
        try:
            save_ao_safely(wb, path)
        finally:
            unlock()
        print('saved', path.relative_to(J.ROOT))
