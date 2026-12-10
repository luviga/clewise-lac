"""Markdown tables for the REPORT, written to stage_logs/report_tables.md:
  per country, energy emissions (kt), renewable share and discounted cost (M US$) for BAU, NDC, LTS, OPT and LTSOPT in
  every year 2024 to 2030 and in 2035, 2041 and 2050, with the LAC_RUN_FIX value beside each (before_after.csv);
  smoothness.csv in full for BAU and OPT; the X rows of the results point by check and model.
Usage: python -I report_tables.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
from collections import Counter, defaultdict

JOB = M.JOB
YEARS = [str(y) for y in list(range(2024, 2031)) + [2035, 2041, 2050]]
SC = ['BAU', 'NDC', 'LTS', 'OPT', 'LTSOPT']
rows = list(csv.DictReader(open(JOB / 'before_after.csv', encoding='utf-8')))
by = {(r['model'], r['scenario'], r['year']): r for r in rows}
models = []
for r in rows:
    if r['model'] not in models:
        models.append(r['model'])
out = []


def num(x, d):
    try:
        return f'{float(x):,.{d}f}'
    except (TypeError, ValueError):
        return 'n/a'


for col, title, d in (('energy_emissions_kt', 'Energy emissions, kt CO2 eq (this run / LAC_RUN_FIX)', 1),
                      ('renewable_share', 'Renewable share of power plant generation (this run / LAC_RUN_FIX)', 3),
                      ('total_discounted_cost_musd', 'Discounted cost of the year, M US$ (this run / LAC_RUN_FIX)', 1)):
    out.append(f'### {title}\n')
    for m in models:
        out.append(f'**{m}**\n')
        out.append('| scenario | ' + ' | '.join(YEARS) + ' |')
        out.append('|---|' + '---|' * len(YEARS))
        for s in SC:
            cells = []
            for y in YEARS:
                r = by.get((m, s, y))
                if not r:
                    cells.append('')
                    continue
                cells.append(f"{num(r[col + '_after'], d)} / {num(r[col + '_before'], d)}")
            out.append(f'| {s} | ' + ' | '.join(cells) + ' |')
        out.append('')
sm = list(csv.DictReader(open(JOB / 'smoothness.csv', encoding='utf-8')))
out.append('### smoothness.csv, BAU and OPT\n')
out.append('| model | scenario | series | rank | from | to | from value | to value | change share |')
out.append('|---|---|---|---|---|---|---|---|---|')
for r in sm:
    if r['scenario'] in ('BAU', 'OPT'):
        out.append(f"| {r['model']} | {r['scenario']} | {r['series']} | {r['rank']} | {r['from_year']} | {r['to_year']} | "
                   f"{float(r['from_value']):.4g} | {float(r['to_value']):.4g} | {r['change_share']} |")
out.append('')
g = list(csv.DictReader(open(JOB / 'gates_results' / 'gate_results.csv', encoding='utf-8')))
cnt = Counter((r['check'], r['class'], r['model']) for r in g)
out.append('### Results point by check, class and model\n')
out.append('| check | class | model | rows |')
out.append('|---|---|---|---|')
for (c, k, m), n in sorted(cnt.items()):
    out.append(f'| {c} | {k} | {m} | {n} |')
(JOB / 'stage_logs' / 'report_tables.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
print('report_tables.md', len(out))
