"""Steps 5 and 6, rule 1c: scaling of the NDC measures of one sector (group) of a Honduras sector model towards a
published figure, on the compiled data file (no recompile per trial).

For every compiled value of the group in which the unscaled scenario differs from BAU, in the years after the last
history year:
    value = BAU value + f(year) x (scenario value - BAU value)
f(year) = f2030 up to 2030, linear from f2030 to f2035 between 2030 and 2035, f2035 held after 2035 (one factor per
group and target year). Cost rows are never scaled (rule 6); cells of published measures loaded under rule 1a (keys
listed in work/measure_keys.csv) are not scaled. Physical bounds (the bounds of the Ecuador wave 1 job, GAPS items 9
and 10): no negative demand, activity, capacity, ratio or cost; shares in [0, 1]; no emission factor changing sign
(a factor the policy already reverses moves no further than the policy value); an upper limit with the no-limit
marker (99 or more) keeps the scenario value; a lower activity limit stays at or below the upper limit of the same
key and the activity the demand of the fuel it supplies can take. The largest factor within these bounds is found by
bisection on the scaled tables (no solve); the factor of a target year is found by the secant method on solves of
the scaled data file (at most 10 solves per target year).

Groups (a key belongs to the first group whose test it passes):
  HON_AFOLU agriculture  crops and livestock (AG_, GA_), the agricultural emission labels of LU_CUL and LU_PAS
                         (CO2e_LULUCF_ and gas labels other than CO2e_LULUCF itself)
  HON_AFOLU land         land use and forest technologies (LU_, NS_LU_): activity limits and CO2e_LULUCF factors
  HON_IPPU ippu, HON_WASTE waste  every key of the model
  Rows of the energy and transport parts of HON_AFOLU keep their NDC values (no published figure of that model).

Usage: python -I hon_scale.py <model> <group> <year> <target cut kt> [--fix group:f30:f35 ...] [--f35 x] [--guess a,b]
       [--max-solves n] [--tag t]
Writes work/scale_<model>_<group>_<year>.csv (iterations) and .json (factor, solved values)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import shutil
import sys
from pathlib import Path

import hon_lib as L
import hon_solve as S

sys.path.insert(0, str(M.ROOT))
from gates import gmpl  # noqa: E402

HIST = L.HISTORY_END
UPPER = {'TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity', 'TotalAnnualMaxCapacityInvestment',
         'TotalTechnologyModelPeriodActivityUpperLimit', 'AnnualEmissionLimit'}
NONNEG = {'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand', 'TotalTechnologyAnnualActivityLowerLimit',
          'TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity', 'TotalAnnualMinCapacity',
          'TotalAnnualMaxCapacityInvestment', 'TotalAnnualMinCapacityInvestment', 'InputActivityRatio',
          'OutputActivityRatio', 'ResidualCapacity'}
SHARES = {'CapacityFactor', 'AvailabilityFactor'}
COSTS = {'CapitalCost', 'FixedCost', 'VariableCost', 'EmissionsPenalty'}
NO_LIMIT = 9999.0   # the no-limit markers of these workbooks: 9999, 99999, ... (all nines)
TOL = 1e-4          # the runners round to 4 decimals
DIGITS = 4          # values written into the trial data file are rounded as the runners round workbook values


def nolim(v):
    return isinstance(v, float) and v >= NO_LIMIT and set(str(int(v))) == {'9'}
F_MAX = 100.0
PHYSICAL = {'bounded at 0', 'bounded to [0, 1]', 'emission factor kept from changing sign',
            'lower limit capped at the upper limit', 'lower limit capped at the demand it supplies'}
LOWER_OF = {'TotalTechnologyAnnualActivityUpperLimit': 'TotalTechnologyAnnualActivityLowerLimit',
            'TotalAnnualMaxCapacity': 'TotalAnnualMinCapacity',
            'TotalAnnualMaxCapacityInvestment': 'TotalAnnualMinCapacityInvestment'}
AGRI_LABELS = ['CO2e_LULUCF_FERMEN', 'CO2e_LULUCF_GESTI', 'CO2e_LULUCF_GESTI_N2O', 'CO2e_LULUCF_DIREC',
               'CO2e_LULUCF_INDIR', 'CO2e_LULUCF_DOLO', 'CO2e_LULUCF_PIEDRA', 'CO2e_LULUCF_UREA',
               'CO2e_LULUCF_ACCIONES', 'CO2e_LULUCF@AG_RIC']
LABELS = {('HON_AFOLU', 'agriculture'): AGRI_LABELS,
          ('HON_AFOLU', 'land'): ['CO2e_LULUCF', '-CO2e_LULUCF@AG_RIC'],
          ('HON_IPPU', 'ippu'): ['CO2e_IPPU'],
          ('HON_WASTE', 'waste'): ['CO2e_WASTE']}


def group_of(model, key):
    p, k = key
    if p in COSTS:
        return None
    d = dict(k)
    t, e = d.get('TECHNOLOGY', ''), d.get('EMISSION', '')
    if model == 'HON_IPPU':
        return 'ippu'
    if model == 'HON_WASTE':
        return 'waste'
    if t.startswith(('AG_', 'GA_')):
        return 'agriculture'
    if t in ('LU_CUL', 'LU_PAS') and p == 'EmissionActivityRatio' and e != 'CO2e_LULUCF' and e.startswith(
            ('CO2e_LULUCF_', 'CH4_', 'N2O_')):
        return 'agriculture'
    if t.startswith(('LU_', 'NS_LU_')):
        return 'land'
    return None


def label_value(rows, labels, year):
    """Sum of the labels in one year ('-x' subtracts x) from solve rows (emission, year, value)."""
    v = 0.0
    for lab in labels:
        sign, name = (-1.0, lab[1:]) if lab.startswith('-') else (1.0, lab)
        v += sign * sum(val for e, y, val in rows if e == name and y == year)
    return v


def factor(y, f30, f35):
    if y <= HIST:
        return None
    if y <= 2030:
        return f30
    if y >= 2035:
        return f35
    return f30 + (f35 - f30) * (y - 2030) / 5.0


def measure_keys(model):
    f = M.JOB / 'work' / 'measure_keys.csv'
    out = set()
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['model'] == model:
                out.add((r['parameter'], r['key'], int(r['year'])))
    return out


def scaled_values(model, bau, pol, fx, meas):
    """fx: {group: (f30, f35)}. Returns ({key: new value}, {key: note})."""
    out, notes = {}, {}
    for key, pv in pol.items():
        y = L.year_of(key)
        if y is None or y <= HIST or isinstance(pv, list) or not isinstance(pv, float):
            continue
        g = group_of(model, key)
        if g not in fx:
            continue
        if (key[0], L.key_text(key), y) in meas:
            continue
        p = key[0]
        bv = bau.get(key)
        if bv is None or isinstance(bv, list) or not isinstance(bv, float):
            notes[key] = 'kept: no BAU row'
            continue
        if L.same(pv, bv):
            continue
        f = factor(y, *fx[g])
        if p in UPPER and (nolim(pv) or nolim(bv)):
            notes[key] = 'kept: no-limit marker'
            continue
        v = bv + f * (pv - bv)
        if p in NONNEG and v < 0:
            v, notes[key] = 0.0, ('bounded at 0' if pv > 0 else 'held at 0, where the scenario already has it')
        if p in SHARES:
            v2 = min(max(v, 0.0), 1.0)
            if v2 != v:
                v, notes[key] = v2, 'bounded to [0, 1]'
        if p == 'EmissionActivityRatio':
            if pv * bv >= 0 and v * (pv if pv != 0 else bv) < 0:
                v, notes[key] = 0.0, 'emission factor kept from changing sign'
            elif pv * bv < 0 and abs(v) > abs(pv) and v * pv > 0:
                v, notes[key] = pv, 'emission factor reversed by the policy kept at the policy value'
        out[key] = v
    if model == 'HON_WASTE' and 'waste' in fx:
        waste_disposal_share(bau, pol, fx['waste'], out, notes)
    # lower activity limit at most the upper limit of the same key, and at most what the demand it supplies takes
    serves, demand = {}, {}
    for key, v in pol.items():
        if key[0] == 'OutputActivityRatio' and isinstance(v, float) and v:
            dd = dict(key[1])
            serves.setdefault((dd.get('TECHNOLOGY'), dd.get('YEAR')), []).append((dd.get('FUEL'), v))
        if key[0] == 'SpecifiedAnnualDemand' and isinstance(v, float):
            dd = dict(key[1])
            demand[(dd.get('FUEL'), dd.get('YEAR'))] = out.get(key, v)
    for key, v in list(out.items()):
        if key[0] != 'TotalTechnologyAnnualActivityLowerLimit':
            continue
        ukey = ('TotalTechnologyAnnualActivityUpperLimit', key[1])
        up = out.get(ukey, pol.get(ukey))
        if isinstance(up, float) and v > up + TOL:
            out[key], notes[key] = up, 'lower limit capped at the upper limit'
            v = up
        dd = dict(key[1])
        caps = [demand[(fu, dd.get('YEAR'))] / r for fu, r in serves.get((dd.get('TECHNOLOGY'), dd.get('YEAR')), [])
                if (fu, dd.get('YEAR')) in demand]
        if caps and v > min(caps) + TOL:
            out[key], notes[key] = min(caps), 'lower limit capped at the demand it supplies'
    return out, notes


def waste_disposal_share(bau, pol, f, out, notes):
    """HON_WASTE: LANDFILL and NO_CONTR_OD share the collected mixed waste (BLEND_NO_DCOLL, set by the published
    measures). The share of LANDFILL is the scaled model measure: share = BAU share + f x (NDC share - BAU share),
    bounded to [0, 1]; the two limits are rebuilt from it so the mass balance holds."""
    LL = 'TotalTechnologyAnnualActivityLowerLimit'
    idx = {}
    for key in pol:
        if key[0] == LL and dict(key[1]).get('TECHNOLOGY') in ('LANDFILL', 'NO_CONTR_OD', 'BLEND_NO_DCOLL'):
            idx[(dict(key[1])['TECHNOLOGY'], L.year_of(key))] = key
    for (t, y), key in idx.items():
        if t != 'LANDFILL' or y <= HIST:
            continue
        kn, kb = idx.get(('NO_CONTR_OD', y)), idx.get(('BLEND_NO_DCOLL', y))
        if kn is None or kb is None:
            continue
        tot = pol[kb]
        bl, bn = bau.get(key), bau.get(kn)
        if not tot or not isinstance(bl, float) or not isinstance(bn, float) or bl + bn == 0:
            continue
        sb, sn = bl / (bl + bn), pol[key] / (pol[key] + pol[kn])
        s = sb + factor(y, *f) * (sn - sb)
        s2 = min(max(s, 0.0), 1.0)
        out[key], out[kn] = s2 * tot, (1 - s2) * tot
        if s2 != s:
            notes[key] = 'bounded to [0, 1]'
        else:
            notes.pop(key, None)
            notes.pop(kn, None)


def write_data(src, dst, dims, changes):
    """Copy the data file src to dst with the values of `changes` ({(param, sorted key): value}) written in."""
    want = {}
    for (p, key), v in changes.items():
        want.setdefault(p, {})[tuple(sorted(key))] = v
    lines = open(src, encoding='utf-8').read().split('\n')
    name, slice_, cols, nd = None, None, None, 0
    done = 0
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith('param '):
            name = s.split()[1]
            nd = len(dims.get(name, []))
            slice_, cols = [None] * nd, None
            continue
        if name is None or name not in want:
            continue
        if s.startswith('['):
            slice_ = [None if x.strip() == '*' else x.strip() for x in s[1:s.index(']')].split(',')]
            cols = None
            continue
        if s.endswith(':=') and not s.startswith('param'):
            cols = s[:-2].split()
            continue
        if s == ';' or s.startswith(';'):
            name = None
            continue
        if cols and s:
            toks = s.split()
            free = [k for k, x in enumerate(slice_) if x is None]
            if len(free) != 2 or len(toks) != len(cols) + 1:
                continue
            row = toks[0]
            new = list(toks)
            hit = False
            for j, c in enumerate(cols):
                k = list(slice_)
                k[free[0]], k[free[1]] = row, c
                kk = tuple(sorted((dims[name][q], k[q]) for q in range(nd) if k[q] is not None))
                if kk in want[name]:
                    new[j + 1] = repr(round(want[name].pop(kk), DIGITS))
                    hit = True
                    done += 1
            if hit:
                lines[i] = ' '.join(new) + ' '
    left = sum(len(v) for v in want.values())
    open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    return done, left


class Model:
    """Compiled BAU and unscaled scenario tables, the unscaled data file, and the solved BAU emissions."""

    def __init__(self, model, scen='NDC', root=None, bau_em=None):
        self.m, self.scen = model, scen
        self.d = L.mdir(root or M.ROOT, model)
        self.bau = L.read_folder(self.d / 'B1_Output_Params' / 'BAU')
        self.dims = gmpl.model_dims(str(self.d / 'OSeMOSYS_Model.txt'))
        self.work = Path(M.TMP) / f'scale_{model}_{scen}'
        self.work.mkdir(parents=True, exist_ok=True)
        # the unscaled compiled tables and data file are kept once (first call), so a later compile that already
        # holds the scaled values is never scaled again
        keep = self.work / 'unscaled_params'
        self.src = self.work / 'unscaled.txt'
        if not keep.exists():
            shutil.copytree(self.d / 'B1_Output_Params' / scen, keep)
            shutil.copyfile(self.d / 'Executables' / f'{scen}_0' / f'{scen}_0.txt', self.src)
        self.pol = L.read_folder(keep)
        self.meas = measure_keys(model)
        self.bau_rows = bau_em

    def changes(self, fx):
        ch, notes = scaled_values(self.m, self.bau, self.pol, fx, self.meas)
        return ch, notes

    def solve(self, fx, tag):
        ch, notes = self.changes(fx)
        dat = self.work / f'{tag}.txt'
        done, left = write_data(self.src, dat, self.dims, {(k[0], tuple(sorted(k[1]))): v for k, v in ch.items()})
        st, obj, rows, secs = S.solve(self.d / 'OSeMOSYS_Model.txt', dat, tag)
        dat.unlink()
        return st, obj, rows, secs, done, left, notes


def f_limit(md, group, fx_other):
    """Largest factor (same in 2030 and 2035) within the physical bounds, by bisection on the scaled tables."""
    def crosses(f):
        fx = dict(fx_other)
        fx[group] = (f, f)
        _, nt = md.changes(fx)
        return any(x in PHYSICAL for x in nt.values())
    lo, hi = 1.0, F_MAX
    if not crosses(hi):
        return hi
    if crosses(lo):
        return 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if crosses(mid) else (mid, hi)
    return lo


def main():
    a = sys.argv[1:]
    model, group, year, target = a[0], a[1], int(a[2]), float(a[3])
    fixed, f35, guess, max_solves, tag = {}, None, [1.0, 1.5], 10, ''
    i = 4
    while i < len(a):
        if a[i] == '--fix':
            g, x30, x35 = a[i + 1].split(':')
            fixed[g] = (float(x30), float(x35))
            i += 2
        elif a[i] == '--f30':      # factor of 2030 already found: the search runs on f2035
            fixed['__f30'] = float(a[i + 1])
            i += 2
        elif a[i] == '--guess':
            guess = [float(x) for x in a[i + 1].split(',')]
            i += 2
        elif a[i] == '--max-solves':
            max_solves = int(a[i + 1])
            i += 2
        elif a[i] == '--tag':
            tag = a[i + 1]
            i += 2
        else:
            raise SystemExit('unknown option ' + a[i])
    f30_known = fixed.pop('__f30', None)
    labels = LABELS[(model, group)]
    bau_em = [r for r in csv.DictReader(open(M.JOB / 'work' / 'bau_emissions.csv', encoding='utf-8'))
              if r['model'] == model]
    bau_rows = [(r['emission'], int(r['year']), float(r['value'])) for r in bau_em]
    bau_val = label_value(bau_rows, labels, year)
    md = Model(model)

    def fx_of(f):
        fx = dict(fixed)
        fx[group] = (f, f) if f30_known is None else (f30_known, f)
        return fx

    # range of the factor within the physical bounds
    if f30_known is None:
        f_max = f_limit(md, group, fixed)
    else:
        def crosses(f):
            _, nt = md.changes(fx_of(f))
            return any(x in PHYSICAL for x in nt.values())
        lo, hi = f30_known, F_MAX
        if not crosses(hi):
            f_max = hi
        else:
            for _ in range(30):
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if crosses(mid) else (mid, hi)
            f_max = lo
    print('largest factor within the physical bounds', round(f_max, 6), flush=True)
    log, pts = [], []

    def run(f):
        st, obj, rows, secs, done, left, notes = md.solve(fx_of(f), f'{group}_{year}_{len(log)}')
        cut = (bau_val - label_value(rows, labels, year)) if st.startswith('OPTIMAL') else None
        log.append([model, group, year, round(f, 6), st, obj, None if cut is None else round(cut, 4), target, done,
                    left, len(notes), secs])
        print(log[-1], flush=True)
        pts.append((f, cut))
        return cut

    for g in guess:
        if len(log) >= max_solves:
            break
        run(min(g, f_max))
        if abs(min(g, f_max) - f_max) < 1e-12:
            break
    while len(log) < max_solves:
        ok = [(f, c) for f, c in pts if c is not None]
        if ok:
            fb, cb = min(ok, key=lambda t: abs(t[1] - target))
            if abs(cb - target) <= 0.01 * abs(target):
                break
        (f0, c0), (f1, c1) = (pts[-2], pts[-1]) if len(pts) > 1 else ((None, None), pts[-1])
        if c1 is None:
            fn = (f1 + (max(ok, key=lambda t: t[0])[0] if ok else 1.0)) / 2
        elif f0 is None or c0 is None or c1 == c0:
            fn = f1 * 1.5 if f1 else 1.0
        else:
            fn = f1 + (target - c1) * (f1 - f0) / (c1 - c0)
        fn = max(min(fn, f_max), -5.0)
        if any(abs(fn - q[0]) < 1e-7 for q in pts):
            break
        run(fn)
    ok = [(f, c) for f, c in pts if c is not None]
    fb, cb = min(ok, key=lambda t: abs(t[1] - target)) if ok else (None, None)
    res = dict(model=model, group=group, year=year, target=target, labels=labels, bau=bau_val, factor=fb,
               f30=f30_known, fixed=fixed, factor_limit=f_max, solved_cut=cb,
               gap_percent=None if cb is None else round(100 * (cb - target) / abs(target), 3),
               reached=cb is not None and abs(cb - target) <= 0.01 * abs(target), solves=len(log))
    name = f'scale_{model}_{group}_{year}{tag}'
    json.dump(res, open(M.JOB / 'work' / f'{name}.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    L.write_csv(M.JOB / 'work' / f'{name}.csv', ['model', 'group', 'year', 'factor', 'status', 'objective',
                                                 'solved_cut', 'target', 'values_written', 'values_not_found',
                                                 'bounded_or_kept', 'seconds'], log)
    print(json.dumps(res))


if __name__ == '__main__':
    main()
