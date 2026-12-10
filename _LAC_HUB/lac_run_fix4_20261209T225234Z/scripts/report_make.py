"""Markdown tables for the REPORT, written to stage_logs/report_tables.md (no model value is written):
  per energy model, energy emissions (kt), renewable share and discounted cost (M US$) of BAU, NDC, LTS, OPT and LTSOPT
  in every year 2024 to 2030 and in 2035, 2041 and 2050, LAC_RUN_FIX3 value beside each (before_after.csv);
  per energy model, BAU generation and new capacity by plant group in 2024 to 2027 against LAC_RUN_FIX3
  (join_tables.csv); the expected values of step 7 (expected_values.csv); the objectives of every base scenario against
  LAC_RUN_FIX3 (results_runs.csv of both); the rule A shares of 2025 and 2026 per country against LAC_RUN_FIX3
  (rule_a_shares.csv); the X rows of the results point by check, class and model.
Usage: python -I report_make.py <LAC_RUN_FIX3 job folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

JOB = M.JOB
fix2 = Path(sys.argv[1])
YEARS = [str(y) for y in list(range(2024, 2031)) + [2035, 2041, 2050]]
SC = ['BAU', 'NDC', 'LTS', 'OPT', 'LTSOPT']
out = []


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8'))) if Path(p).exists() else []


def num(x, d):
    try:
        return f'{float(x):,.{d}f}'
    except (TypeError, ValueError):
        return 'n/a'


ba = rd(JOB / 'before_after.csv')
by = {(r['model'], r['scenario'], r['year']): r for r in ba}
models = list(dict.fromkeys(r['model'] for r in ba))
for col, d, title in (('energy_emissions_kt', 0, 'Energy emissions (kt CO2 eq)'), ('renewable_share', 3, 'Renewable share'),
                      ('total_discounted_cost_musd', 0, 'Discounted cost (M US$)')):
    out.append(f'\n### {title}, this run (LAC_RUN_FIX3 in brackets)\n')
    for mo in models:
        out.append(f'\n**{mo}**\n')
        out.append('| scenario | ' + ' | '.join(YEARS) + ' |')
        out.append('|---' * (len(YEARS) + 1) + '|')
        for s in SC:
            cells = []
            for y in YEARS:
                r = by.get((mo, s, y))
                cells.append('n/a' if r is None else f"{num(r[col + '_after'], d)} ({num(r[col + '_before'], d)})")
            out.append(f'| {s} | ' + ' | '.join(cells) + ' |')

jt = rd(JOB / 'join_tables.csv')
out.append('\n### BAU generation (PJ) and new capacity (GW) by plant group, 2024 to 2027 (LAC_RUN_FIX3 in brackets)\n')
for mo in dict.fromkeys(r['model'] for r in jt):
    out.append(f'\n**{mo}**\n')
    out.append('| item | 2024 | 2025 | 2026 | 2027 |')
    out.append('|---|---|---|---|---|')
    items = defaultdict(dict)
    for r in jt:
        if r['model'] == mo:
            items[r['item']][r['year']] = r
    for it, ys in items.items():
        if all(abs(float(v['this_run'] or 0)) < 5e-5 and abs(float(v['fix3'] or 0)) < 5e-5 for v in ys.values()):
            continue
        d = 2 if it.startswith('gen') else 3
        out.append(f'| {it} | ' + ' | '.join(f"{num(ys[y]['this_run'], d)} ({num(ys[y]['fix3'], d)})"
                                            for y in ('2024', '2025', '2026', '2027')) + ' |')

ev = rd(JOB / 'expected_values.csv')
out.append('\n### Expected values of step 7\n')
out.append('| item | model | expected | solved | LAC_RUN_FIX3 | met | note |')
out.append('|---|---|---|---|---|---|---|')
for r in ev:
    out.append(f"| {r['item']} | {r['model']} | {r['expected']} | {r['solved']} | {r['fix3']} | {r['met']} | {r['note']} |")

a = {(r['model'], r['scenario'], r['case']): r for r in rd(JOB / 'results_runs.csv')}
b = {(r['model'], r['scenario'], r['case']): r for r in rd(fix2 / 'results_runs.csv')}
out.append('\n### Objectives of the base scenarios (no case)\n')
out.append('| model | scenario | status | objective | LAC_RUN_FIX3 | difference |')
out.append('|---|---|---|---|---|---|')
for k in sorted(a):
    if k[2]:
        continue
    x, y = a[k], b.get(k, {})
    try:
        diff = f"{float(x['objective']) - float(y['objective']):,.2f}"
    except (KeyError, ValueError, TypeError):
        diff = 'n/a'
    out.append(f"| {k[0]} | {k[1]} | {x['status']} | {num(x['objective'], 2)} | {num(y.get('objective'), 2)} | {diff} |")

ra = rd(JOB / 'rule_a_shares.csv')
out.append('\n### Rule A shares of BAU, 2025 and 2026 (Stage 2 share of this run; LAC_RUN_FIX3 Stage 2 share in brackets),'
           ' plants with a share of at least 0.005 in either\n')
out.append('| country | plant | kind | anchor share (source) | 2025 | 2026 |')
out.append('|---|---|---|---|---|---|')
grp = defaultdict(dict)
for r in ra:
    grp[(r['country'], r['plant'])][r['year']] = r
for (c, t), ys in grp.items():
    vals = [float(v['stage2_share'] or 0) for v in ys.values()] + [float(v['before_stage2_share'] or 0) for v in ys.values()]
    if max(vals) < 0.005:
        continue
    r0 = next(iter(ys.values()))
    out.append(f"| {c} | {t} | {r0['kind']} | {num(r0['anchor_share'], 4)} ({r0['anchor_source']}) | " +
               ' | '.join(f"{num(ys[y]['stage2_share'], 4)} ({num(ys[y]['before_stage2_share'], 4)})" for y in ('2025', '2026'))
               + ' |')

g = rd(JOB / 'gates_results' / 'gate_results.csv')
cnt = Counter((r['check'], r['class'], r['model']) for r in g)
out.append('\n### Results point: rows by check, class and model\n')
out.append('| check | class | model | rows |')
out.append('|---|---|---|---|')
for (c, cl, mo), n in sorted(cnt.items()):
    out.append(f'| {c} | {cl} | {mo} | {n} |')
(JOB / 'stage_logs').mkdir(exist_ok=True)
open(JOB / 'stage_logs' / 'report_tables.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('report_tables.md', len(out), 'lines')
