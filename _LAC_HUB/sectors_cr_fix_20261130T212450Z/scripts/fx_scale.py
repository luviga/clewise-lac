"""fx_scale.py: cr_scale2.py of the original job with every factor fixed at 1 (written by fx_make_scale.py;
see that file for the changes). The original docstring follows.

Steps 5 and 6 for a Costa Rica sector model: rule 1c scaling of the NDC rows, rule 4a construction of the LTS rows
after 2035 and rule 4c scaling of LTS after 2035, all on the cells of B1_Scenario_Config.xlsx.

Cells: every year cell after the last history year (2024) of a row with Method Exact of a scenario sheet. Cost rows
(CapitalCost, VariableCost, FixedCost) are never touched (rule 6). Rows of published measures (work/measure_rows_<model>.csv,
rule 1a) are not scaled by the NDC factor; in LTS after 2035 (where no published measure is dated) they take the
rule 4a line and the LTS factor like every other row. A cell where BAU holds no limit (an upper limit at the no-limit marker of the model: 999 in
CR_AFOLU, 15000 or more in CR_WASTE) is kept, as no straight line exists between a limit and no limit.

BAU value of a cell: the compiled BAU value of the same parameter and set (B1_Output_Params/BAU); a key BAU lacks
takes the parameter default of B1_Default_Param.xlsx. Original NDC value: the model's own value before this job
(work/ndc_original_<model>.csv, written once from the base snapshot workbook, rows labelled NDCcond, formula cells by
their stored results). DCC value: the base snapshot workbook, rows labelled DCC (work/dcc_<model>.csv).

ndc <f30> <f35>:  NDC(y) = BAU(y) + f(y) x (NDC_orig(y) - BAU(y)), f(y) = f30 up to 2030, linear between 2030 and
                  2035, f35 after 2035. The LTS rows take the same values up to 2035.
lts <f50>:        rule 4a, for y after 2035, as a straight line on the difference from the NDC:
                  A(y) = NDC(y) + (y - 2035) / 15 x (DCC(2050) - NDC(2050)), so A(2035) = NDC(2035) and A(2050) =
                  DCC(2050), and every split of a parent flow keeps its sum in every year (a straight line of the
                  values themselves broke the waste and wastewater balances, whose parents grow non-linearly);
                  then rule 4c: LTS(y) = BAU(y) + g(y) x (A(y) - BAU(y)), g linear from 1 in 2035 to f50 in 2050.
                  NDC(y) is the scaled NDC value (factor f35 of inputs/scenarios/sector_scaling_cr.csv). A cell with no
                  BAU limit takes A(y) and the factor does not act on it.
Physical bounds limit the factor (they are never applied by clipping): --fmax prints the largest factor of each
target year that keeps every cell at or above 0, shares in [0, 1], emission factors on their sign, and every lower
limit at or below its upper limit; a cell the scenario already holds at 0 where BAU does not stops the factor at 1.
A formula cell of a written row after 2024 is written as its number (formulas of history years stay).
Written cells are rounded to 4 decimals (the precision the runners apply to scenario rows).

Usage: python -I cr_scale2.py <model> ndc <f30> <f35> [--dry] [--fmax]
       python -I cr_scale2.py <model> lts <f50> [--dry] [--fmax]
Writes work/scaled_<model>_<mode>.csv (every cell written: workbook, sheet, cell, scenario, parameter, set, set2,
year, BAU value, old value, factor, new value, rule)."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import fx_wb as cr_wb  # noqa: E402
import csv
import sys
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

name, mode = sys.argv[1], sys.argv[2]
args = [a for a in sys.argv[3:] if not a.startswith('--')]
dry, fmax_only = '--dry' in sys.argv, '--fmax' in sys.argv
mdir = M.ROOT / M.MODELS[name][0]
base_dir = M.BASE / M.MODELS[name][0]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
HIST = M.HIST_END
COSTS = ('CapitalCost', 'VariableCost', 'FixedCost')
NOLIM = {'CR_AFOLU': 999.0, 'CR_IPPU': 1e12, 'CR_WASTE': 15000.0}[name]
UPPER = ('TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity')
SHARE = ('CapacityFactor', 'AvailabilityFactor', 'InputActivityRatio')
SIGNED = ('EmissionActivityRatio',)


def sheet_rows(ws):
    h = [c.value for c in ws[1]]
    if 'Scenario' not in h or 'Parameter' not in h or 'Method' not in h:
        return None
    col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
    years = {int(v): i for i, v in enumerate(h) if isinstance(v, int) and 1990 < v < 2100}
    setc = 'Set' if 'Set' in col else 'Tech_Set'
    set2c = 'Set2' if 'Set2' in col else ('Emission_Set' if 'Emission_Set' in col else None)
    out = []
    for r in range(2, ws.max_row + 1):
        sc = ws.cell(r, col['Scenario'] + 1).value
        meth = str(ws.cell(r, col['Method'] + 1).value or '')
        if sc is None or meth.strip() != 'Exact':
            continue
        si = str(ws.cell(r, col['Set_Index'] + 1).value) if 'Set_Index' in col else 't'
        s2 = ws.cell(r, col[set2c] + 1).value if set2c else None
        key = (ws.title, str(ws.cell(r, col['Parameter'] + 1).value), str(ws.cell(r, col[setc] + 1).value).strip(),
               str(s2).strip() if s2 else '')
        out.append((r, sc, si, key))
    return out, years


def capture(path, label, out_csv):
    """Values of the rows of one scenario of a workbook (formula cells by their stored results)."""
    wbx = load_workbook(path, data_only=True)
    rows = []
    for ws in wbx.worksheets:
        sr = sheet_rows(ws)
        if not sr:
            continue
        lst, years = sr
        seen = set()
        for r, sc, si, key in lst:
            if sc != label or key in seen:
                continue
            seen.add(key)
            for y, ci in years.items():
                v = ws.cell(r, ci + 1).value
                if isinstance(v, (int, float)):
                    rows.append([*key, si, y, repr(float(v))])
    with open(out_csv, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['sheet', 'parameter', 'set', 'set2', 'set_index', 'year', 'value'])
        w.writerows(rows)


def load_vals(f):
    d = {}
    with open(f, encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            d[(r['sheet'], r['parameter'], r['set'], r['set2'], int(r['year']))] = float(r['value'])
    return d


work = M.JOB / 'work'
work.mkdir(exist_ok=True)
src_work = M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z' / 'work'
of, df = src_work / f'ndc_original_{name}.csv', src_work / f'dcc_{name}.csv'
if not of.exists():
    capture(base_dir / 'B1_Scenario_Config.xlsx', 'NDCcond', of)
if not df.exists():
    capture(base_dir / 'B1_Scenario_Config.xlsx', 'DCC', df)
orig, dcc = load_vals(of), load_vals(df)
measures = set()
mf = src_work / f'measure_rows_{name}.csv'
if mf.exists():
    with open(mf, encoding='utf-8') as fh:
        measures = {(r['sheet'], r['parameter'], r['set'], r['set2']) for r in csv.DictReader(fh)}

# compiled BAU and defaults
bau_cache = {}
import pandas as pd  # noqa: E402
_dflt = pd.read_excel(mdir / 'B1_Default_Param.xlsx', sheet_name=None)
DEFAULT = {}
for _d in _dflt.values():
    if 'Parameter' in _d.columns and 'Default_Value' in _d.columns:
        DEFAULT.update(dict(zip(_d['Parameter'], _d['Default_Value'])))


def bau_table(par):
    if par not in bau_cache:
        t = {}
        p = mdir / 'B1_Output_Params' / 'BAU' / f'{par}.csv'
        if p.exists():
            for k, v in L.keyed(p).items():
                t.setdefault((L.year_of(k),), []).append((L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'),
                                                          L.kget(k, 'EMISSION'), L.num(v)))
        bau_cache[par] = t
    return bau_cache[par]


def bau_value(par, si, item, item2, y):
    cands = bau_table(par).get((y,), [])
    if si == 'f':
        hit = [v for t, f, e, v in cands if f == item]
    elif si == 'e':
        hit = [v for t, f, e, v in cands if e == item]
    else:
        hit = [v for t, f, e, v in cands if t == item and (not item2 or e == item2 or f == item2)]
    if len(set(hit)) == 1:
        return hit[0]
    if len(hit) > 1:
        raise SystemExit(f'ambiguous BAU value {par} {item} {item2} {y}: {hit}')
    if par in UPPER:
        return None
    return float(DEFAULT.get(par, 0.0))


def f_of_year(y):
    return 1.0   # rule N1: no factor
    if mode == 'ndc':
        f30, f35 = float(args[0]), float(args[1])
        if y <= 2030:
            return f30
        if y >= 2035:
            return f35
        return f30 + (f35 - f30) * (y - 2030) / 5
    f50 = float(args[0])
    return 1.0 + (f50 - 1.0) * (min(y, 2050) - 2035) / 15


F35 = 1.0   # rule N1: no factor; the scaling table is not read
_st = M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_cr.csv'
if False:
    with open(_st, encoding='utf-8') as fh:
        for _r in csv.DictReader(fh):
            if _r['model'] == name and _r['scenario'] == 'NDC' and _r['target_year'] == '2035':
                F35 = float(_r['factor'])


def ndc_at(key, y):
    """NDC value of a year after 2035: the original value scaled by the 2035 factor of the scaling table."""
    o = orig.get(key + (y,))
    if o is None:
        return None
    if key in measures:
        return o
    b = bau_value(key[1], SI[key], key[2], key[3], y)
    if b is None or b >= NOLIM:
        return o
    return b + F35 * (o - b)


SI = {}
plan = []    # (ws title, row, col, scenario, key, year, bau, old, target_unscaled)
wb0 = load_workbook(wbpath)
for ws in wb0.worksheets:
    sr = sheet_rows(ws)
    if not sr:
        continue
    rows, years = sr
    for r, sc, si, key in rows:
        SI[key] = si
        if key[1] in COSTS or (key in measures and mode == 'ndc'):
            continue
        if mode == 'ndc' and sc not in ('NDC', 'LTS'):
            continue
        if mode == 'lts' and sc != 'LTS':
            continue
        for y, ci in years.items():
            if y <= HIST or (mode == 'ndc' and sc == 'LTS' and y > 2035) or (mode == 'lts' and y <= 2035):
                continue
            b = bau_value(key[1], si, key[2], key[3], y)
            if mode == 'ndc':
                if b is None or b >= NOLIM:
                    continue
                o = orig.get(key + (y,))
                if o is None:
                    continue
                a = o
            else:
                # rule 4a, drawn on the difference from the NDC so every split keeps summing to its parent:
                # A(y) = NDC(y) + (y - 2035) / 15 x (DCC(2050) - NDC(2050)); A(2035) = NDC(2035), A(2050) = DCC(2050)
                ny, n50, d50 = ndc_at(key, min(y, 2050)), ndc_at(key, 2050), dcc.get(key + (2050,))
                if ny is None or n50 is None or d50 is None:
                    continue
                a = ny + (d50 - n50) * (min(y, 2050) - 2035) / 15
                if b is None or b >= NOLIM:
                    b = None          # no BAU limit: the rule 4a value is written, the factor does not act
            plan.append((ws.title, r, ci + 1, sc, key, y, b, a))

if mode == 'lts' and name == 'CR_IPPU':
    # The clinker production limit of CR_IPPU is the clinker ratio times the cement demand (E5INDCEM_PROD) in every
    # scenario of the model (BAU 0.70 x 2593.11 = 1815.18 in 2035; NDC 0.62 x 2593.11 = 1607.73). Straight lines of the
    # two rows break that product, so the LTS limit takes the LTS ratio times the cement demand of the year, read as
    # the BAU limit over the BAU ratio. Both then move linearly with the factor and stay consistent.
    ratio = {y: (a, b) for t, r, c, sc, key, y, b, a in plan if key[1] == 'InputActivityRatio' and key[2] == 'CLK_PROD'}
    for i, (t, r, c, sc, key, y, b, a) in enumerate(plan):
        if key[1] == 'TotalTechnologyAnnualActivityUpperLimit' and key[2] == 'PROD_CLK_TRAD' and y in ratio:
            ar, br = ratio[y]
            plan[i] = (t, r, c, sc, key, y, b, ar * b / br)


def bound_fmax():
    """Largest factor per year that keeps every cell inside its physical bounds."""
    fm = {}
    lohi = {}
    for title, r, c, sc, key, y, b, a in plan:
        if b is None:
            continue
        d = a - b
        lim = float('inf')
        if abs(d) > 1e-12:
            if a == 0 and b != 0:
                lim = 1.0
            elif key[1] in SIGNED:
                if b != 0 and abs(a) < abs(b) and (a * b > 0):
                    lim = b / (b - a)
            else:
                if a < b:
                    lim = b / (b - a)
                if key[1] in SHARE and a > b:
                    lim = min(lim, (1 - b) / (a - b))
        if mode == 'lts':
            # g = 1 + (f50 - 1) w, w = (y - 2035) / 15: g <= lim gives f50 <= 1 + (lim - 1) / w
            w = (min(y, 2050) - 2035) / 15
            lim = 1 + (lim - 1) / w if lim != float('inf') else lim
        fm[y] = min(fm.get(y, float('inf')), lim)
        if key[1] in ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit'):
            lohi.setdefault((sc, key[2], y), {})[key[1]] = (b, a)
    for (sc, t, y), dd in lohi.items():
        if len(dd) == 2:
            (bl, al), (bu, au) = dd['TotalTechnologyAnnualActivityLowerLimit'], dd['TotalTechnologyAnnualActivityUpperLimit']
            # lo(f) - up(f) = (bl - bu) + f ((al - bl) - (au - bu)) <= 0
            s = (al - bl) - (au - bu)
            if s > 1e-12:
                fm[y] = min(fm.get(y, float('inf')), (bu - bl) / s)
    return fm


if fmax_only:
    fm = bound_fmax()
    for y in sorted(fm):
        print(y, round(fm[y], 6))
    sys.exit(0)

log = []


def fn(wb):
    import math
    ratio_new = {}
    if mode == 'lts' and name == 'CR_IPPU':
        for title, r, c, sc, key, y, b, a in plan:
            if key[1] == 'InputActivityRatio' and key[2] == 'CLK_PROD':
                ratio_new[y] = (round(b + f_of_year(y) * (a - b), 4), b)
    for title, r, c, sc, key, y, b, a in plan:
        ws = wb[title]
        cell = ws.cell(r, c)
        f = f_of_year(y)
        new = round(a, 4) if b is None else round(b + f * (a - b), 4)
        if key[1] == 'TotalTechnologyAnnualActivityUpperLimit' and key[2] == 'PROD_CLK_TRAD' and y in ratio_new:
            # the written (rounded) clinker ratio times the cement demand, rounded up so the limit never falls short
            nr, br = ratio_new[y]
            new = math.ceil(nr * b / br * 1e4) / 1e4
        old = cell.value
        log.append([wbpath.name, title, cell.coordinate, sc, key[1], key[2], key[3], y, b, old, f, new,
                    'rule 1c at factor 1' if mode == 'ndc' else 'rule 4a'])
        cell.value = new


if dry:
    fn(wb0)
else:
    cr_wb.edit_values(wbpath, fn)
with open(work / f'fx_scaled_{name}_{mode}.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['workbook', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'BAU_value', 'old_value',
                'factor', 'new_value', 'rule'])
    w.writerows(log)
changed = sum(1 for x in log if not (isinstance(x[9], (int, float)) and abs(x[9] - x[11]) < 1e-9))
print(len(log), 'cells written,', changed, 'changed', '(dry)' if dry else '')
