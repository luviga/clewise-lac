"""Steps 5 and 6: factor search by solving and adjusting (secant method, at most 10 solves per target year).

For one model, mode and target year: the cells are written at a factor with cr_scale2.py, the model is compiled and
solved with its own runner (cr_run.py, B1 only), and the solved quantity of the target year is read: the cut against
BAU (BAU minus scenario) for an NDC figure, the level for an LTS figure, of the CO2e label of the model (CR_AFOLU:
the sum of its CO2E_ category labels), in kt CO2e. The search stops within 1 percent of the target, or at the bound
limit of the factor (cr_scale2.py --fmax), where the figure is unreachable. Other target years keep the factors
given on the command line.

Usage: python -I cr_secant.py <model> ndc <target year> <target kt> <f30> <f35> [<first try>]
       python -I cr_secant.py <model> lts 2050 <target kt> <f50> [<first try>]
Writes work/secant_<model>_<mode>_<year>.csv (try, factor, solved value, target, gap percent, status)."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import csv
import subprocess
import sys
from collections import defaultdict

name, mode, ty, target = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
fs = [float(x) for x in sys.argv[5:]]
if mode == 'ndc':
    f30, f35 = fs[0], fs[1]
    first = fs[2] if len(fs) > 2 else None
else:
    f50 = fs[0]
    first = fs[1] if len(fs) > 1 else None
H = M.HERE
UNIT = M.KT_PER_UNIT[name]
log_f = M.JOB / 'work' / f'secant_{name}_{mode}_{ty}.csv'


def factors(f):
    if mode == 'ndc':
        return [str(f), str(f35)] if ty == 2030 else [str(f30), str(f)]
    return [str(f)]


def fmax():
    r = subprocess.run([M.ANACONDA, '-I', str(H / 'cr_scale2.py'), name, mode, *factors(1.0), '--fmax'],
                       capture_output=True, text=True, check=True)
    lim = {}
    for ln in r.stdout.split('\n'):
        p = ln.split()
        if len(p) == 2:
            lim[int(p[0])] = float(p[1])
    return lim


def solve(f, i):
    subprocess.run([M.ANACONDA, '-I', str(H / 'cr_scale2.py'), name, mode, *factors(f)], check=True)
    tag = f'sec_{name}_{mode}_{ty}_{i}'
    subprocess.run([M.ANACONDA, '-I', str(H / 'cr_run.py'), str(M.ROOT), tag, '--b1-only', name], check=True)
    st = list(csv.DictReader(open(M.JOB / 'runs' / tag / 'solve_status.csv', encoding='utf-8')))
    if any(r['status'] != 'OPTIMAL' for r in st):
        return None, st
    e = defaultdict(float)
    for r in csv.DictReader(open(M.JOB / 'runs' / tag / 'emissions.csv', encoding='utf-8')):
        if r['main_label'] == 'yes' and int(r['year']) == ty:
            e[r['scenario']] += float(r['value']) * UNIT
    scen = 'NDC' if mode == 'ndc' else 'LTS'
    return (e['BAU'] - e[scen]) if mode == 'ndc' else e[scen], st


lim = fmax()
if mode == 'ndc':
    yrs = [y for y in lim if (y <= 2030 if ty == 2030 else y >= 2031)]
    cap = min(lim[y] for y in yrs)
else:
    cap = min(lim.values())
print('bound limit of the factor:', cap, flush=True)
rows = []
xs, ys = [], []
x = first if first is not None else 1.0
for i in range(10):
    x = min(x, cap)
    v, st = solve(x, i)
    gap = None if v is None else (v - target) / abs(target) * 100
    status = 'solve failed' if v is None else ('met' if abs(gap) <= 1 else 'searching')
    rows.append([i, x, v, target, None if gap is None else round(gap, 3), status])
    print(rows[-1], flush=True)
    if v is None or abs(gap) <= 1:
        break
    xs.append(x)
    ys.append(v - target)
    if len(xs) == 1:
        nx = 1.5 if x == 1.0 else 1.0
    else:
        if ys[-1] == ys[-2]:
            break
        nx = xs[-1] - ys[-1] * (xs[-1] - xs[-2]) / (ys[-1] - ys[-2])
    if x >= cap and nx >= cap:
        rows[-1][5] = 'unreachable: the factor stops at its bound limit'
        print('unreachable at the bound limit', flush=True)
        break
    x = max(nx, 0.0)
with open(log_f, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['try', 'factor', 'solved_kt_CO2e', 'target_kt_CO2e', 'gap_percent', 'status'])
    w.writerows(rows)
