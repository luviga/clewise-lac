"""Step 7: the expected values of the brief beside the solved value of this run and of LAC_RUN_FIX2, written to
expected_values.csv (item, model, expected, solved, fix2, met yes or no, note), plus join_tables.csv: per energy model,
BAU generation by plant group and new capacity by plant group in 2024, 2025, 2026 and 2027, this run and LAC_RUN_FIX2.
Usage: python -I expected_values.py <fix2 job folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

JOB = M.JOB
fix2 = Path(sys.argv[1])
FOSSIL = ('coal and petcoke', 'natural gas', 'oil products')


def load(folder):
    summ = {(r['model'], r['scenario'], r['case'], int(r['year'])): r
            for r in csv.DictReader(open(folder / 'results_summary.csv', encoding='utf-8'))}
    act = defaultdict(float)
    for r in csv.DictReader(open(folder / 'technology_activity.csv', encoding='utf-8')):
        act[(r['model'], r['scenario'], r['case'], r['technology'], int(r['year']))] = float(r['activity_pj'])
    return summ, act


S, A = load(JOB)
S2, A2 = load(fix2)


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def gen(summ, mo, y, sc='BAU'):
    r = summ.get((mo, sc, '', y), {})
    return sum(f(v) or 0.0 for k, v in r.items() if k.startswith('gen_pj_'))


rows = []


def add(item, mo, expected, solved, before, met, note=''):
    rows.append(dict(item=item, model=mo, expected=expected, solved='' if solved is None else round(solved, 4),
                     fix2='' if before is None else round(before, 4), met='yes' if met else 'no', note=note))


# plants that are neither hydro nor fossil: change against total generation within 10 percent
for mo, t, exp in (('RD_ENERGY', 'PPPVT', 5.6), ('RD_ENERGY', 'PPPVD', 3.0), ('CR_ENERGY', 'PWRWNONS', 5.6),
                   ('CR_ENERGY', 'PWRGEO', 5.6)):
    a24, a25 = A[(mo, 'BAU', '', t, 2024)], A[(mo, 'BAU', '', t, 2025)]
    rg = gen(S, mo, 2025) / gen(S, mo, 2024)
    add(f'{t} BAU 2025 (PJ)', mo, f'about {exp}', a25, A2[(mo, 'BAU', '', t, 2025)],
        a24 > 0 and abs(a25 / a24 - rg) <= 0.10, f'ratio to 2024 {a25 / a24:.4f} against plant generation {rg:.4f}')
for t, exp in (('PPNGS', 'about 9.4 to 9.5'), ('PPFOI', 'near 4')):
    a25 = A[('JAM_ENERGY', 'BAU', '', t, 2025)]
    ok = (9.3 <= a25 <= 9.6) if t == 'PPNGS' else (3.5 <= a25 <= 4.5)
    add(f'{t} BAU 2025 (PJ)', 'JAM_ENERGY', exp, a25, A2[('JAM_ENERGY', 'BAU', '', t, 2025)], ok)
for t in ('PPDFOI', 'PPADSL'):
    a24, a25 = A[('RD_ENERGY', 'BAU', '', t, 2024)], A[('RD_ENERGY', 'BAU', '', t, 2025)]
    add(f'{t} BAU 2025 (PJ)', 'RD_ENERGY', f'near {a24:.2f} plus its part of the fossil fill', a25,
        A2[('RD_ENERGY', 'BAU', '', t, 2025)], a25 < 2 * a24 + 0.3, f'2024 {a24:.4f}')
e24 = f(S[('RD_ENERGY', 'BAU', '', 2024)]['energy_emissions_kt'])
e25 = f(S[('RD_ENERGY', 'BAU', '', 2025)]['energy_emissions_kt'])
b25 = f(S2[('RD_ENERGY', 'BAU', '', 2025)]['energy_emissions_kt'])
b24 = f(S2[('RD_ENERGY', 'BAU', '', 2024)]['energy_emissions_kt'])
add('Dominican energy emissions change 2024 to 2025 (percent)', 'RD_ENERGY', 'a few percent, not 17',
    100 * (e25 - e24) / e24, 100 * (b25 - b24) / b24, abs(100 * (e25 - e24) / e24) < 8,
    f'{e24:,.0f} -> {e25:,.0f} kt; plant generation {100 * (gen(S, "RD_ENERGY", 2025) / gen(S, "RD_ENERGY", 2024) - 1):.1f} percent')
for mo, g, note in (('ECU_Energy', 'hydro', 'no 2.6 GW of hydro'), ('JAM_ENERGY', 'oil products', 'no 0.45 GW of oil')):
    v = sum(f(S[(mo, 'BAU', '', y)].get(f'newcap_gw_{g}')) or 0.0 for y in (2025, 2026))
    b = sum(f(S2[(mo, 'BAU', '', y)].get(f'newcap_gw_{g}')) or 0.0 for y in (2025, 2026))
    # the brief's test: no group above its record year of additions (X12 of the results point, BAU, 2025 and 2026)
    x12 = [r for r in csv.DictReader(open(JOB / 'gates_results' / 'gate_results.csv', encoding='utf-8'))
           if r['check'] == 'X12' and r['class'] == 'FAIL' and r['model'] == mo and r['scenario'] == 'BAU']
    add(f'BAU new capacity {g} 2025 plus 2026 (GW)', mo, note + ' (each group at most its record year)', v, b,
        not x12)
for mo, exp in (('CR_ENERGY', 0.86), ('RD_ENERGY', 0.19), ('ECU_Energy', 0.76), ('GUA_ENERGY', 0.66),
                ('HON_ENERGY', 0.52), ('JAM_ENERGY', 0.13)):
    v = f(S[(mo, 'BAU', '', 2025)]['renewable_share'])
    b = f(S2[(mo, 'BAU', '', 2025)]['renewable_share'])
    add('BAU renewable share 2025', mo, f'about {exp}', v, b, abs(v - exp) <= 0.02)
with open(JOB / 'expected_values.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('expected_values.csv', len(rows), 'met', sum(r['met'] == 'yes' for r in rows))

# BAU generation and new capacity by plant group, 2024 to 2027, this run and LAC_RUN_FIX2
jt = []
models = sorted({k[0] for k in S if k[0] != 'country total'})
for mo in models:
    cols = sorted({k for k in S.get((mo, 'BAU', '', 2024), {}) if k.startswith(('gen_pj_', 'newcap_gw_'))})
    for c in cols:
        for y in (2024, 2025, 2026, 2027):
            a = f(S.get((mo, 'BAU', '', y), {}).get(c))
            b = f(S2.get((mo, 'BAU', '', y), {}).get(c))
            jt.append(dict(model=mo, item=c, year=y, this_run=a, fix2=b,
                           difference='' if a is None or b is None else round(a - b, 5)))
with open(JOB / 'join_tables.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(jt[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(jt)
print('join_tables.csv', len(jt))
