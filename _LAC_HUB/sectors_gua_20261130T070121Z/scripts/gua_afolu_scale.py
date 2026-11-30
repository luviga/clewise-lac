"""Steps 5 and 6 for GUA_AFOLU: measure load, factor search on trial data files, then the workbook write.
Inputs: the compiled data files of the clone (2_Model/<scenario>/data_land.txt after steps 2 to 4).
Values of the two activity limit blocks (TotalTechnologyAnnualActivityLowerLimit, UpperLimit), years 2025 to 2050:
  NDC  Deforestacion (measure GUA-M01, rule 1a and rule E): straight line from the 2024 value to 0.020833 Mha in 2035,
       held after. Every other technology row whose NDC differs from BAU: BAU + f x (NDC - BAU), one f (rule 1c).
  LTS  up to 2035 the NDC values; after 2035 (rule 4a) a straight line from the NDC 2035 value to the 2050 value of the
       model's own LTS, then (rule 4c) BAU + g(y) x (that value - BAU), g(y) = 1 + (fL - 1) x (y - 2035) / 15.
Physical bounds: no value below 0 (lower and upper limits move together, so lower stays at or below upper).
Commands:
  solve <scen> <f> [fL]         write a trial data file in <tmp>/afolu_trial, solve it, print co2e by year
  search_ndc <target_cut_Mt>    secant on f for the 2035 cut of co2e against the solved BAU (at most 10 solves)
  search_lts <target_cum_Mt>    secant on fL for the cumulative cut 2019-2050 against the solved BAU (NDC f fixed)
  write <f> <fL>                write NDC and LTS rows into the workbooks (cells rounded to 6 decimals)
Trial log: work/secant_GUA_AFOLU.csv."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import shutil
import sys

import openpyxl

import gua_solve as S
import gua_xl

D = M.ROOT / M.AFOLU / '2_Model'
BLOCKS = ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit')
SHEET = {'TotalTechnologyAnnualActivityLowerLimit': 'TotalTechnologyAnnualActivityLo',
         'TotalTechnologyAnnualActivityUpperLimit': 'TotalTechnologyAnnualActivityUp'}
Y0, FIRST, T1, LAST = 2016, 2025, 2035, 2050
DEF_2035 = 0.020833
TRIAL = M.TMP / 'afolu_trial'
LOG = M.JOB / 'work' / 'secant_GUA_AFOLU.csv'
BASE_LTS = M.TMP / 'afolu_pre_scaling'


def read_blocks(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    out, cur = {}, None
    for i, ln in enumerate(lines):
        if ln.startswith('param '):
            name = ln.split()[1]
            cur = name if name in BLOCKS else None
            if cur:
                out[cur] = {}
            continue
        if cur and ln.strip() == ';':
            cur = None
            continue
        if cur and ln and not ln.startswith('[') and ':=' not in ln:
            p = ln.split()
            out[cur][p[0]] = (i, [float(x) for x in p[1:]])
    return lines, out


def pre(scen):
    """The data file as compiled after steps 2 to 4, kept once in the temporary folder (repeatable trials)."""
    dst = BASE_LTS / scen / 'data_land.txt'
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(D / scen / 'data_land.txt', dst)
    return dst


def values(f, fL):
    """{(block, tech): [values 2016..2050]} for NDC and LTS."""
    _, B = read_blocks(pre('BAU'))
    _, N = read_blocks(pre('NDC'))
    _, T = read_blocks(pre('LTS'))
    ndc, lts = {}, {}
    for blk in BLOCKS:
        for t, (_, n) in N[blk].items():
            b = B[blk][t][1]
            new = list(n)
            for j, y in enumerate(range(Y0, LAST + 1)):
                if y < FIRST:
                    continue
                if t == 'Deforestacion':
                    b24 = b[2024 - Y0]
                    new[j] = b24 + (DEF_2035 - b24) * (y - 2024) / (T1 - 2024) if y <= T1 else DEF_2035
                elif any(abs(n[k] - b[k]) > 1e-9 for k in range(FIRST - Y0, LAST - Y0 + 1)):
                    new[j] = b[j] + f * (n[j] - b[j])
            ndc[(blk, t)] = new
            lt = T[blk][t][1]
            l2 = list(new)
            if any(abs(lt[k] - n[k]) > 1e-9 for k in range(T1 + 1 - Y0, LAST - Y0 + 1)) or t == 'Deforestacion' \
                    or any(abs(new[k] - b[k]) > 1e-9 for k in range(T1 + 1 - Y0, LAST - Y0 + 1)):
                v35, v50 = new[T1 - Y0], lt[LAST - Y0]
                for y in range(T1 + 1, LAST + 1):
                    j = y - Y0
                    r = (y - T1) / (LAST - T1)
                    a = v35 + (v50 - v35) * r                    # rule 4a
                    l2[j] = b[j] + (1 + (fL - 1) * r) * (a - b[j])  # rule 4c
            lts[(blk, t)] = l2
    return ndc, lts


def bounds(fL_mode=False):
    """Largest f (NDC) keeping every value at or above 0, by bisection on the closed form."""
    lo, hi = 1.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        ndc, lts = values(1.0 if fL_mode else mid, mid if fL_mode else 1.0)
        tab = lts if fL_mode else ndc
        if min(min(v) for v in tab.values()) < -1e-12:
            hi = mid
        else:
            lo = mid
    return lo


def write_trial(scen, vals):
    lines, blocks = read_blocks(pre(scen))
    for blk in BLOCKS:
        for t, (i, old) in blocks[blk].items():
            v = vals.get((blk, t))
            if v is not None:
                lines[i] = t + ' ' + ' '.join(repr(round(x, 10)) for x in v) + ' '
    out = TRIAL / scen / 'data_land.txt'
    out.parent.mkdir(parents=True, exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    return out


_bau = {}


def solve_file(path, tag):
    st, obj, rows, secs = S.solve('GUA_AFOLU', M.ROOT, path, tag)
    co2e = {y: v for e, y, v in rows if e == 'co2e'}
    return st, obj, co2e


def bau():
    if not _bau:
        st, obj, co2e = solve_file(pre('BAU'), 'BAU')
        _bau.update(co2e)
        log(['BAU', '', '', st, obj, co2e.get(T1), sum(co2e.get(y, 0) for y in range(2019, LAST + 1))])
    return _bau


def log(row):
    new = not LOG.exists()
    with open(LOG, 'a', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new:
            w.writerow(['scenario', 'f', 'fL', 'status', 'objective', 'co2e_2035', 'co2e_cum_2019_2050'])
        w.writerow(row)


def trial(scen, f, fL=1.0):
    ndc, lts = values(f, fL)
    st, obj, co2e = solve_file(write_trial(scen, ndc if scen == 'NDC' else lts), f'{scen}_trial')
    log([scen, f, fL, st, obj, co2e.get(T1), sum(co2e.get(y, 0) for y in range(2019, LAST + 1))])
    print(scen, f, fL, st, obj, co2e.get(T1), flush=True)
    return st, co2e


def secant(fun, x0, x1, target, xmax, n=10):
    """fun(x) -> (ok, value). Returns (x, value, reason). Stops at xmax (physical bound) or infeasibility."""
    pts = []
    for x in (x0, min(x1, xmax)):
        ok, v = fun(x)
        pts.append((x, v, ok))
    for _ in range(n - 2):
        (xa, va, oka), (xb, vb, okb) = pts[-2], pts[-1]
        if okb and abs(vb - target) <= 0.01 * abs(target) * 0.5:
            return xb, vb, 'met'
        if not okb:
            xn = (xa + xb) / 2   # infeasible: back off toward the last feasible factor
        elif vb == va:
            break
        else:
            xn = xb + (target - vb) * (xb - xa) / (vb - va)
        if xn >= xmax:
            if pts[-1][0] >= xmax and okb:
                return xb, vb, 'bound'
            xn = xmax
        ok, v = fun(xn)
        pts.append((xn, v, ok))
    best = [p for p in pts if p[2]]
    xb, vb, _ = min(best, key=lambda p: abs(p[1] - target))
    return xb, vb, 'closest feasible'


def main(a):
    if a[0] == 'solve':
        trial(a[1], float(a[2]), float(a[3]) if len(a) > 3 else 1.0)
    elif a[0] == 'search_ndc':
        target = float(a[1])
        b = bau()
        xmax = bounds()
        print('bound f', xmax)

        def fun(x):
            st, c = trial('NDC', x)
            return st.startswith('OPTIMAL') or st == 'INTEGER OPTIMAL' or 'OPTIMAL' in st, (b[T1] - c.get(T1, 0)) if c else 0.0
        print(secant(fun, 1.0, 3.0, target, xmax))
    elif a[0] == 'search_lts':
        f = float(a[1])
        target = float(a[2])
        b = bau()
        xmax = bounds(fL_mode=True) if False else 50.0
        cumb = sum(b[y] for y in range(2019, LAST + 1))

        def fun(x):
            ndc, lts = values(f, x)
            if min(min(v) for v in lts.values()) < -1e-12:
                return False, 0.0
            st, c = trial('LTS', f, x)
            return 'OPTIMAL' in st, cumb - sum(c.get(y, 0) for y in range(2019, LAST + 1))
        print(secant(fun, 1.0, 2.0, target, xmax))
    elif a[0] == 'write':
        write(float(a[1]), float(a[2]), '--dry' in a)


def write(f, fL, dry):
    ndc, lts = values(f, fL)
    _, B = read_blocks(pre('BAU'))
    _, N = read_blocks(pre('NDC'))
    _, T = read_blocks(pre('LTS'))
    meas, scal = [], []
    wbs = {}
    for scen, vals in (('NDC', ndc), ('LTS', lts)):
        path = D / scen / f'ModeloSuelo_{scen}.xlsx'
        wb = openpyxl.load_workbook(path)
        wbs[scen] = wb
        for blk in BLOCKS:
            ws = wb[SHEET[blk]]
            yc = {c.value: c.column for c in ws[2] if isinstance(c.value, int)}
            rows = {ws.cell(r, 3).value: r for r in range(3, ws.max_row + 1) if ws.cell(r, 1).value}
            for (bk, t), v in vals.items():
                if bk != blk:
                    continue
                old = (N if scen == 'NDC' else T)[blk][t][1]
                b = B[blk][t][1]
                for y in range(FIRST, LAST + 1):
                    j = y - Y0
                    cell = ws.cell(rows[t], yc[y])
                    if scen == 'LTS' and y <= T1:   # LTS equals the NDC cell exactly through 2035
                        new = wbs['NDC'][SHEET[blk]].cell(rows[t], yc[y]).value
                        if new == old[j]:
                            continue
                    else:
                        new = round(v[j], 6)
                        if abs(new - old[j]) < 5e-7:
                            continue
                    rec = [f'ModeloSuelo_{scen}.xlsx', SHEET[blk], cell.coordinate, blk, t, y, b[j], old[j]]
                    if scen == 'NDC' and t == 'Deforestacion':
                        meas.append(['GUA_AFOLU'] + rec + [new, 'GUA-M01', 'rule E: straight line from the 2024 value to 0.020833 Mha in 2035, held after'])
                    else:
                        fac = f if scen == 'NDC' else (f if y <= T1 else 1 + (fL - 1) * (y - T1) / (LAST - T1))
                        scal.append(['GUA_AFOLU', scen] + rec + [fac, new, 'rule 1c' if scen == 'NDC' else ('equal to NDC' if y <= T1 else 'rules 4a and 4c')])
                    cell.value = new
        if not dry:
            gua_xl.save(wb, path)
    w = lambda n, h, r: csv.writer(open(M.JOB / 'work' / n, 'w', newline='', encoding='utf-8'), lineterminator='\n').writerows([h] + r)  # noqa: E731
    w('measure_cells_GUA_AFOLU.csv', ['model', 'workbook', 'sheet', 'cell', 'parameter', 'technology', 'year', 'bau_value', 'before', 'after', 'value_id', 'rule'], meas)
    w('scaling_cells_GUA_AFOLU.csv', ['model', 'scenario', 'workbook', 'sheet', 'cell', 'parameter', 'technology', 'year', 'bau_value', 'old_value', 'factor', 'new_value', 'rule'], scal)
    print(len(meas), 'measure cells,', len(scal), 'scaled cells', 'dry' if dry else 'written')


if __name__ == '__main__':
    main(sys.argv[1:])
