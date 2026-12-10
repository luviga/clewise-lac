"""Step 7: the expected values of the brief beside the solved value of this run and of LAC_RUN_FIX3, written to
expected_values.csv (item, model, expected, solved, fix3, met yes or no, note), plus:
  base_vs_fix3.csv     per model and base scenario (BAU, NDC, LTS, OPT, LTSOPT): objective and energy emissions of
                       every year of this run and LAC_RUN_FIX3, and the largest change of any case of the model
  join_tables.csv      per energy model, BAU generation and new capacity by plant group, 2024 to 2027, this run and
                       LAC_RUN_FIX3
Usage: python -I expected_values4.py <LAC_RUN_FIX3 job folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
from gates import config as GC  # noqa: E402

JOB = M.JOB
fix3 = Path(sys.argv[1])
TOL = float(GC.thresholds(M.ROOT)['x6_identity_rel_tol'])


def rd(folder, name):
    return list(csv.DictReader(open(folder / name, encoding='utf-8')))


def load(folder):
    summ = {(r['model'], r['scenario'], r['case'], int(r['year'])): r for r in rd(folder, 'results_summary.csv')}
    act = defaultdict(float)
    newc = defaultdict(float)
    for r in rd(folder, 'technology_activity.csv'):
        k = (r['model'], r['scenario'], r['case'], r['technology'], int(r['year']))
        act[k] = float(r['activity_pj'])
        newc[k] = float(r.get('new_capacity_gw') or 0.0)
    ind = defaultdict(float)
    for r in rd(folder, 'paper_indicators.csv'):
        ind[(r['model'], r['scenario'], r['case'], r['indicator'], int(r['year']))] = float(r['value'])
    obj = {(r['model'], r['scenario'], r['case']): r for r in rd(folder, 'results_runs.csv')}
    gates = rd(folder, 'gates_results/gate_results.csv') if (folder / 'gates_results' / 'gate_results.csv').exists() \
        else []
    return dict(S=summ, A=act, N=newc, I=ind, O=obj, G=gates)


T, B = load(JOB), load(fix3)


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def em(d, mo, sc, y, case=''):
    return f(d['S'].get((mo, sc, case, y), {}).get('energy_emissions_kt'))


def objective(d, mo, sc, case=''):
    return f(d['O'].get((mo, sc, case), {}).get('objective'))


rows = []


def add(item, mo, expected, solved, before, met, note=''):
    rows.append(dict(item=item, model=mo, expected=expected,
                     solved='' if solved is None else (round(solved, 6) if isinstance(solved, float) else solved),
                     fix3='' if before is None else (round(before, 6) if isinstance(before, float) else before),
                     met='yes' if met else 'no', note=note))


CR, HON, ECU = 'CR_ENERGY', 'HON_ENERGY', 'ECU_Energy'
# Costa Rica oil builds and output of 2025
nf, nd = T['N'][(CR, 'BAU', '', 'PWRFOI', 2025)], T['N'][(CR, 'BAU', '', 'PWRDSL', 2025)]
add('BAU new capacity PWRFOI 2025 (GW)', CR, 'about 0.013', nf, B['N'][(CR, 'BAU', '', 'PWRFOI', 2025)],
    abs(nf - 0.013) <= 0.005)
add('BAU new capacity PWRDSL 2025 (GW)', CR, 'about 0.014', nd, B['N'][(CR, 'BAU', '', 'PWRDSL', 2025)],
    abs(nd - 0.014) <= 0.005)
add('BAU new capacity oil 2025 (GW)', CR, 'about 0.027, under the record 0.2408', nf + nd,
    B['N'][(CR, 'BAU', '', 'PWRFOI', 2025)] + B['N'][(CR, 'BAU', '', 'PWRDSL', 2025)], nf + nd < 0.2408)
x12 = [r for r in T['G'] if r['check'] == 'X12' and r['class'] == 'FAIL']
add('X12 FAIL rows, every model, scenario and case', 'all', '0', len(x12),
    len([r for r in B['G'] if r['check'] == 'X12' and r['class'] == 'FAIL']), not x12)
for t, exp in (('PWRFOI', 3.497), ('PWRDSL', 1.663)):
    v = T['A'][(CR, 'BAU', '', t, 2025)]
    add(f'BAU output {t} 2025 (PJ)', CR, f'{exp}', v, B['A'][(CR, 'BAU', '', t, 2025)], abs(v - exp) <= 0.001)
for y in (2025, 2026):
    v = f(T['S'][(CR, 'BAU', '', y)]['renewable_share'])
    add(f'BAU renewable share {y}', CR, '0.899', v, f(B['S'][(CR, 'BAU', '', y)]['renewable_share']),
        abs(v - 0.899) <= 0.0005)
for mo in (CR, HON):
    ys = sorted(y for (m_, s, c, y) in T['S'] if m_ == mo and s == 'BAU' and not c)
    worst, wy = 0.0, None
    for y in ys:
        a, b = em(T, mo, 'BAU', y), em(B, mo, 'BAU', y)
        if a is None or b is None or not b:
            continue
        r = abs(a - b) / abs(b)
        if r > worst:
            worst, wy = r, y
    add('BAU energy emissions, every year, within x6_identity_rel_tol of LAC_RUN_FIX3', mo, f'relative change <= {TOL:g}',
        worst, 0.0, worst <= TOL, (f'largest relative change {worst:.2e} in {wy}' if wy else 'no year differs') + (
            f'; 2025 {em(T, mo, "BAU", 2025):,.1f} kt (before {em(B, mo, "BAU", 2025):,.1f}), 2050 '
            f'{em(T, mo, "BAU", 2050):,.1f} kt (before {em(B, mo, "BAU", 2050):,.1f})'))
o, ob = objective(T, CR, 'BAU'), objective(B, CR, 'BAU')
add('BAU objective', CR, 'below 92,326.39', o, ob, o is not None and o < 92326.39)
v = T['N'][(HON, 'BAU', '', 'PPCOK', 2025)]
add('BAU new capacity PPCOK 2025 (GW)', HON, 'below 0.0252', v, B['N'][(HON, 'BAU', '', 'PPCOK', 2025)], v < 0.0252)
# Ecuador
ecu = sorted({(s, c) for (m_, s, c, ind, y) in T['I'] if m_ == ECU})
worst = max((T['I'].get((ECU, s, c, 'discounted_cost:other:capital', 2025), 0.0), s, c) for s, c in ecu)
add('discounted_cost:other:capital 2025, every Ecuador run (largest)', ECU, 'at or below 344.1', worst[0],
    max(B['I'].get((ECU, s, c, 'discounted_cost:other:capital', 2025), 0.0) for s, c in ecu),
    worst[0] <= 344.1, f'largest in {worst[1]} {worst[2]}; {len(ecu)} runs')
c24 = T['I'].get((ECU, 'BAU', '', 'discounted_cost_total', 2024))
c25 = T['I'].get((ECU, 'BAU', '', 'discounted_cost_total', 2025))
add('BAU total discounted cost 2025 below 2024', ECU, f'2025 < 2024 ({c24:,.1f})', c25,
    B['I'].get((ECU, 'BAU', '', 'discounted_cost_total', 2025)), c25 < c24)
o, ob = objective(T, ECU, 'BAU'), objective(B, ECU, 'BAU')
add('BAU objective', ECU, 'below 156,214.43', o, ob, o is not None and o < 156214.43)
v = T['N'][(ECU, 'BAU', '', 'PPHDAMPM', 2025)]
add('BAU new capacity PPHDAMPM 2025 (GW)', ECU, '0.0685', v, B['N'][(ECU, 'BAU', '', 'PPHDAMPM', 2025)],
    abs(v - 0.0685) <= 1e-4)
# BAU emissions 2024 to 2025
for mo, exp in (('RD_ENERGY', 4.1), (CR, 2.8), ('GUA_ENERGY', 6.6), (HON, 3.3), ('JAM_ENERGY', 0.3)):
    a, b = em(T, mo, 'BAU', 2024), em(T, mo, 'BAU', 2025)
    a0, b0 = em(B, mo, 'BAU', 2024), em(B, mo, 'BAU', 2025)
    v = 100 * (b - a) / a
    add('BAU energy emissions 2024 to 2025 (percent)', mo, f'{exp:+.1f}', v, 100 * (b0 - a0) / a0,
        abs(v - exp) <= 0.1)
# solves
st = [r for r in T['O'].values()]
add('runs OPTIMAL', 'all', 'every run', sum(r['status'] == 'OPTIMAL' for r in st), len(B['O']),
    all(r['status'] == 'OPTIMAL' for r in st), f'{len(st)} runs in results_runs.csv')
with open(JOB / 'expected_values.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('expected_values.csv', len(rows), 'met', sum(r['met'] == 'yes' for r in rows))

# base scenarios against LAC_RUN_FIX3, and the largest change of any case
bt = []
models = sorted({k[0] for k in T['O']})
for mo in models:
    for sc in ('BAU', 'NDC', 'LTS', 'OPT', 'LTSOPT'):
        if (mo, sc, '') not in T['O']:
            continue
        o, ob = objective(T, mo, sc), objective(B, mo, sc)
        ys = sorted(y for (m_, s, c, y) in T['S'] if m_ == mo and s == sc and not c)
        big, by = 0.0, None
        for y in ys:
            a, b = em(T, mo, sc, y), em(B, mo, sc, y)
            if a is not None and b is not None and abs(a - b) > abs(big):
                big, by = a - b, y
        bt.append(dict(model=mo, scenario=sc, case='', objective=o, objective_fix3=ob,
                       objective_change='' if o is None or ob is None else round(o - ob, 4),
                       emissions_2025=em(T, mo, sc, 2025), emissions_2025_fix3=em(B, mo, sc, 2025),
                       emissions_2050=em(T, mo, sc, 2050), emissions_2050_fix3=em(B, mo, sc, 2050),
                       largest_emission_change_kt=round(big, 3), year_of_largest=by or ''))
    cases = sorted({(s, c) for (m_, s, c) in T['O'] if m_ == mo and c})
    big, at = 0.0, ''
    for s, c in cases:
        for y in sorted(y for (m_, s_, c_, y) in T['S'] if m_ == mo and s_ == s and c_ == c):
            a, b = em(T, mo, s, y, c), em(B, mo, s, y, c)
            if a is not None and b is not None and abs(a - b) > abs(big):
                big, at = a - b, f'{s} {c} {y}'
        o, ob = objective(T, mo, s, c), objective(B, mo, s, c)
    if cases:
        bt.append(dict(model=mo, scenario='(cases)', case=at, objective='', objective_fix3='', objective_change='',
                       emissions_2025='', emissions_2025_fix3='', emissions_2050='', emissions_2050_fix3='',
                       largest_emission_change_kt=round(big, 3), year_of_largest=''))
with open(JOB / 'base_vs_fix3.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(bt[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(bt)
print('base_vs_fix3.csv', len(bt))

jt = []
for mo in sorted({k[0] for k in T['S'] if k[0] != 'country total'}):
    cols = sorted({k for k in T['S'].get((mo, 'BAU', '', 2024), {}) if k.startswith(('gen_pj_', 'newcap_gw_'))})
    for c in cols:
        for y in (2024, 2025, 2026, 2027):
            a = f(T['S'].get((mo, 'BAU', '', y), {}).get(c))
            b = f(B['S'].get((mo, 'BAU', '', y), {}).get(c))
            jt.append(dict(model=mo, item=c, year=y, this_run=a, fix3=b,
                           difference='' if a is None or b is None else round(a - b, 5)))
with open(JOB / 'join_tables.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(jt[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(jt)
print('join_tables.csv', len(jt))
