"""Steps 5 and 6, rule 1c of the brief: scaling of a policy scenario of one sector model towards a published figure.

For every compiled value in which the scenario (before scaling) differs from BAU, from the year after the last
target year already met to the target year:
    value = BAU value + f(year) x (scenario value - BAU value)
with f linear between the target years (f = 1 in the last year the scenario already equals what it must, here 2035,
where LTS equals NDC) and held after the last target year. Bounds, in this order:
  - a key the BAU compile lacks (a row present only in the policy tables) keeps the scenario value;
  - an upper limit (activity, capacity) at or above 99 in either scenario is the no-limit marker of these workbooks
    (99, 999, 99999): the key keeps the scenario value (there is no BAU quantity to scale from);
  - no negative activity: demands, activity and capacity limits, input and output ratios and costs stay at or above 0;
  - an emission factor does not change sign; one whose sign the policy already reverses (a credit) moves no further
    than the policy value;
  - an upper limit with the no-limit marker in BAU scales from the BAU lower limit of the same key when there is one;
  - a lower activity limit never exceeds the upper limit of the same technology and year, nor the activity the demand
    of the fuel it supplies can take (demand / output ratio, one step up the chain).
The physical bounds limit the factor: it never goes past the point where a value would cross one of them (found by
bisection on the scaled tables, no solve). The factor of the target year is found by the secant method on solves of the
scaled data file within that range (at most 10 solves); when the figure cannot be reached, the closest OPTIMAL factor
is kept and the figure is marked unreachable.
Usage: python -I ecu_scale.py <model> <scenario> <target year> <target Mt CO2e> <label[+label]> <from year> [f0 f1]
Writes work/scale_<model>_<scenario>.csv (iterations) and work/scale_<model>_<scenario>.json (factor, solved value)."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import json
import shutil
import sys
from pathlib import Path

import ecu_lib as L
import ecu_solve as S

sys.path.insert(0, str(M.ROOT))
from gates import gmpl  # noqa: E402

UPPER = {'TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity', 'TotalAnnualMaxCapacityInvestment',
         'TotalTechnologyModelPeriodActivityUpperLimit', 'AnnualEmissionLimit'}
NONNEG = {'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand', 'TotalTechnologyAnnualActivityLowerLimit',
          'TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity', 'TotalAnnualMinCapacity',
          'TotalAnnualMaxCapacityInvestment', 'TotalAnnualMinCapacityInvestment', 'InputActivityRatio',
          'OutputActivityRatio', 'CapitalCost', 'FixedCost', 'VariableCost', 'ResidualCapacity'}
SHARES = {'CapacityFactor', 'AvailabilityFactor'}
NO_LIMIT = 99.0
F_MAX = 50.0
PHYSICAL = {'bounded at 0', 'bounded to [0, 1]', 'emission factor kept from changing sign'}
LOWER_OF = {'TotalTechnologyAnnualActivityUpperLimit': 'TotalTechnologyAnnualActivityLowerLimit',
            'TotalAnnualMaxCapacity': 'TotalAnnualMinCapacity',
            'TotalAnnualMaxCapacityInvestment': 'TotalAnnualMinCapacityInvestment'}


def factor(y, f_target, y_from, y_target):
    if y <= y_from:
        return 1.0
    if y >= y_target:
        return f_target
    return 1.0 + (f_target - 1.0) * (y - y_from) / (y_target - y_from)


def scaled_values(bau, pol, f_target, y_from, y_target):
    """{key: new value} for every key whose value moves; plus a {key: reason} of keys kept or bounded."""
    out, notes = {}, {}
    for key, pv in pol.items():
        y = L.year_of(key)
        if y is None or y <= y_from or isinstance(pv, list):
            continue
        p = key[0]
        bv = bau.get(key)
        if bv is None or isinstance(bv, list):
            notes[key] = 'kept: no BAU row'
            continue
        if L.same(pv, bv):
            continue
        if p in UPPER and (pv >= NO_LIMIT or bv >= NO_LIMIT):
            ref = bau.get((LOWER_OF.get(p), key[1]))
            if pv < NO_LIMIT and ref is not None and not isinstance(ref, list) and ref > 0:
                v = max(ref + factor(y, f_target, y_from, y_target) * (pv - ref), 0.0)
                out[key], notes[key] = v, 'no-limit marker in BAU: scaled from the BAU lower limit of the same key'
            else:
                notes[key] = 'kept: no-limit marker'
            continue
        v = bv + factor(y, f_target, y_from, y_target) * (pv - bv)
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
                v, notes[key] = pv, 'emission factor reversed by the policy kept at the policy value (no multiplied credit)'
        out[key] = v
    # lower activity limit at most the upper limit of the same technology and year, and at most the activity that
    # the demand of the fuel the technology supplies can take (demand / output ratio)
    serves = {}
    for key, v in pol.items():
        if key[0] == 'OutputActivityRatio' and not isinstance(v, list) and v:
            dd = dict(key[1])
            serves.setdefault((dd.get('TECHNOLOGY'), dd.get('YEAR')), []).append((dd.get('FUEL'), v))
    demand = {}
    for key, v in pol.items():
        if key[0] == 'SpecifiedAnnualDemand' and not isinstance(v, list):
            dd = dict(key[1])
            demand[(dd.get('FUEL'), dd.get('YEAR'))] = out.get(key, v)
    # a fuel with no demand whose every user is a technology serving a demand: the most it can be used
    users = {}
    for key, v in pol.items():
        if key[0] == 'InputActivityRatio' and not isinstance(v, list) and v:
            dd = dict(key[1])
            users.setdefault((dd.get('FUEL'), dd.get('YEAR')), []).append((dd.get('TECHNOLOGY'), v))
    for (fu, y), us in users.items():
        if (fu, y) in demand:
            continue
        most = 0.0
        for c, r_in in us:
            outs = [demand[(g, y)] / r for g, r in serves.get((c, y), []) if (g, y) in demand]
            if not outs:
                most = None
                break
            most += min(outs) * r_in
        if most is not None:
            demand[(fu, y)] = most
    for key, v in list(out.items()):
        if key[0] != 'TotalTechnologyAnnualActivityLowerLimit':
            continue
        ukey = ('TotalTechnologyAnnualActivityUpperLimit', key[1])
        up = out.get(ukey, pol.get(ukey))
        if up is not None and not isinstance(up, list) and v > up:
            out[key], notes[key] = up, 'lower limit capped at the upper limit'
            v = up
        dd = dict(key[1])
        caps = [demand[(fu, dd.get('YEAR'))] / r for fu, r in serves.get((dd.get('TECHNOLOGY'), dd.get('YEAR')), [])
                if (fu, dd.get('YEAR')) in demand]
        if caps and v > min(caps):
            out[key], notes[key] = min(caps), 'lower limit capped at the demand it supplies'
    return out, notes


def write_data(src, dst, dims, changes):
    """Copy the data file src to dst with the values of `changes` ({key: value}, key as in ecu_lib) written in."""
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
                    new[j + 1] = repr(round(want[name].pop(kk), 6))
                    hit = True
                    done += 1
            if hit:
                lines[i] = ' '.join(new) + ' '
    left = sum(len(v) for v in want.values())
    open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    return done, left


def norm_key(key):
    """ecu_lib key -> the (column, value) pairs a data-file key carries (REGION kept, empty cells dropped)."""
    return tuple(sorted(key))


def main():
    argv = [a for a in sys.argv if a != '--from-cells']
    from_cells = '--from-cells' in sys.argv
    m, scen, y_target, target, labels, y_from = argv[1], argv[2], int(argv[3]), float(argv[4]), \
        argv[5].split('+'), int(argv[6])
    guesses = [float(x) for x in argv[7:9]] or [1.0, 1.5]
    d = M.ROOT / 'Ecuador' / m
    bau = L.read_folder(d / 'B1_Output_Params' / 'BAU')
    pol = L.read_folder(d / 'B1_Output_Params' / scen)
    if from_cells:   # the compiled scenario is already scaled: rebuild its unscaled values from scaling_cells.csv
        idx = {(k[0], L.key_text(k), L.year_of(k)): k for k in pol}
        n = 0
        for r in csv.DictReader(open(M.JOB / 'scaling_cells.csv', encoding='utf-8')):
            if r['model'] == m:
                pol[idx[(r['parameter'], r['key'], int(r['year']))]] = round(float(r['old_lts_value']), 4)
                n += 1
        print('unscaled values rebuilt from scaling_cells.csv:', n, flush=True)
    dims = gmpl.model_dims(str(d / 'OSeMOSYS_Model.txt'))
    src = d / 'Executables' / f'{scen}_0' / f'{scen}_0.txt'
    work = Path(M.TMP) / f'scale_{m}_{scen}'
    work.mkdir(parents=True, exist_ok=True)
    keep_src = work / 'unscaled.txt'
    shutil.copyfile(src, keep_src)
    log = []

    def run(f):
        ch, notes = scaled_values(bau, pol, f, y_from, y_target)
        dat = work / f'{scen}_f.txt'
        done, left = write_data(keep_src, dat, dims, {(k[0], norm_key(k[1])): v for k, v in ch.items()})
        st, obj, rows, secs = S.solve(d / 'OSeMOSYS_Model.txt', dat, f'{scen}_f')
        val = sum(v for e, y, v in rows if e in labels and y == y_target) if st.startswith('OPTIMAL') else None
        log.append([m, scen, y_target, round(f, 6), st, obj, val, target, done, left, len(notes)])
        print(log[-1], flush=True)
        return val, st, ch, notes

    # physical bounds limit the factor: the range ends where a value would cross one (below 0, outside [0, 1], an
    # emission factor changing sign); found on the scaled tables, without solving
    def crosses(f):
        _, nt = scaled_values(bau, pol, f, y_from, y_target)
        return any(x in PHYSICAL for x in nt.values())
    lo, hi = 1.0, F_MAX
    if crosses(hi):
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if crosses(mid) else (mid, hi)
        f_max = lo
    else:
        f_max = hi
    print('largest factor within the physical bounds', round(f_max, 6), flush=True)
    guesses = [min(g, f_max) for g in guesses]
    pts = []
    for f in guesses:
        v, st, ch, notes = run(f)
        pts.append((f, v, st))
    best = None
    for it in range(8):
        ok = [(f, v) for f, v, st in pts if v is not None]
        if ok:
            fb, vb = min(ok, key=lambda t: abs(t[1] - target))
            best = (fb, vb)
            if abs(vb - target) <= 0.01 * abs(target):
                break
        (f0, v0, s0), (f1, v1, s1) = pts[-2], pts[-1]
        if v1 is None:          # infeasible: step back halfway towards the last feasible factor
            fn = (f1 + (best[0] if best else 1.0)) / 2
        elif v0 is None or v1 == v0:
            fn = f1 + (f1 - f0)
        else:
            fn = f1 + (target - v1) * (f1 - f0) / (v1 - v0)
        fn = max(min(fn, f_max), -5.0)
        if any(abs(fn - q[0]) < 1e-9 for q in pts):
            break
        v, st, ch, notes = run(fn)
        pts.append((fn, v, st))
    ok = [(f, v) for f, v, st in pts if v is not None]
    fb, vb = min(ok, key=lambda t: abs(t[1] - target)) if ok else (None, None)
    ch, notes = scaled_values(bau, pol, fb, y_from, y_target) if fb is not None else ({}, {})
    res = dict(model=m, scenario=scen, target_year=y_target, target=target, labels=labels, from_year=y_from,
               factor=fb, factor_limit=f_max, solved=vb, gap_percent=(None if vb is None else round(100 * (vb - target) / abs(target), 3)),
               reached=(vb is not None and abs(vb - target) <= 0.01 * abs(target)), solves=len(log),
               changed_keys=len(ch), notes={k: sum(1 for x in notes.values() if x == k) for k in set(notes.values())})
    json.dump(res, open(M.JOB / 'work' / f'scale_{m}_{scen}.json', 'w', encoding='utf-8'), indent=1)
    with open(M.JOB / 'work' / f'scale_{m}_{scen}.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['model', 'scenario', 'target_year', 'factor', 'status', 'objective', 'solved', 'target',
                    'values_written', 'values_not_found', 'bounded_or_kept'])
        w.writerows(log)
    print(json.dumps(res))


if __name__ == '__main__':
    main()
