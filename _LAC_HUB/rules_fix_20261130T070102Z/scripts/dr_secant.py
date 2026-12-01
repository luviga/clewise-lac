"""Rule 1c factor search for a small Dominican sector model (RD_WASTE, RD_IPPU): scale the NDC rows at factor f
(dr_scale.py), compile and solve with the model's own scripts (dr_run.py), read the NDC cut against BAU of the
model's single CO2e label in the target year, and move f by the secant method until the cut is within 1 percent of
the published cut, at most 10 solves. Writes work/secant_<model>.csv (iteration, f, solved cut, target, gap).
After each scaling the exact measures of rd_measures.py are written (LAC_RULES_FIX, D7).
Usage: python -I dr_secant.py <model> <target_year> <target_cut_kt> <f0> <f1>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import csv
import subprocess
import sys

name, year, target, f0, f1 = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
label = M.MODELS[name][4]
log = M.JOB / 'work' / f'secant_{name}.csv'


def cut(f, it):
    subprocess.run([M.ANACONDA, '-I', str(M.HERE / 'dr_scale.py'), name, repr(f)], check=True)
    # LAC_RULES_FIX D7: the published measures are written exactly after the scaling (rd_measures.py)
    subprocess.run([M.ANACONDA, '-I', str(M.HERE / 'rd_measures.py'), name], check=True)
    tag = f'secant_{name}_{it}'
    subprocess.run([M.ANACONDA, '-I', str(M.HERE / 'dr_run.py'), str(M.ROOT), tag, name], check=True)
    st, em = {}, {}
    with open(M.JOB / 'runs' / tag / 'solve_status.csv', encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            st[r['scenario']] = r['status']
    with open(M.JOB / 'runs' / tag / 'emissions.csv', encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            if r['emission'] == label and int(r['year']) == year:
                em[r['scenario']] = float(r['value']) * 1000
    ok = st.get('BAU') == 'OPTIMAL' and st.get('NDC') == 'OPTIMAL'
    c = em['BAU'] - em['NDC'] if ok else None
    with open(log, 'a', newline='', encoding='utf-8') as fh:
        csv.writer(fh, lineterminator='\n').writerow([it, f, st.get('NDC'), em.get('BAU'), em.get('NDC'), c, target,
                                                      (c - target) / target * 100 if c is not None else ''])
    print(it, f, c, flush=True)
    return c


with open(log, 'w', newline='', encoding='utf-8') as fh:
    csv.writer(fh, lineterminator='\n').writerow(['iteration', 'factor', 'NDC_status', 'BAU_kt', 'NDC_kt', 'cut_kt',
                                                  'target_cut_kt', 'gap_percent'])
c0 = cut(f0, 1)
c1 = cut(f1, 2)
it = 2
best = min(((f0, c0), (f1, c1)), key=lambda x: abs(x[1] - target) if x[1] is not None else 1e99)
while it < 10 and abs(best[1] - target) > 0.01 * target and c1 != c0:
    f2 = f1 + (target - c1) * (f1 - f0) / (c1 - c0)
    f0, c0 = f1, c1
    f1 = f2
    it += 1
    c1 = cut(f1, it)
    if c1 is not None and abs(c1 - target) < abs(best[1] - target):
        best = (f1, c1)
if best[0] != f1:
    cut(best[0], it + 1)
print('final factor', best[0], 'cut', best[1])
