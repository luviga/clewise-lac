"""Markdown pieces for the REPORT of this job, written to stage_logs/report4_parts.md: capacity_factor_floor.csv in
summary; final_vs_before.csv per model, point, parameter and category; the reused runs of solve_log.csv; BAU new
capacity by plant group of the build rate limits table in 2025 and 2026 beside the record year and LAC_RUN_FIX3; the X13
rows before and after in full; gate counts per point; stage seconds.
Usage: python -I report4_parts.py <LAC_RUN_FIX3 job folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

JOB = M.JOB
fix3 = Path(sys.argv[1])


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8'))) if Path(p).exists() else []


out = []
# capacity factor floor
cf = rd(JOB / 'capacity_factor_floor.csv')
out.append('\n### Rule K cells (`capacity_factor_floor.csv`)\n')
out.append('| country | plant | cells | years | before (2025, 2026, 2027, 2050) | after |')
out.append('|---|---|---|---|---|---|')
by = defaultdict(dict)
for r in cf:
    by[(r['country'], r['plant'])][int(r['year'])] = (float(r['value_before']), float(r['value_after']))
for (c, t), ys in sorted(by.items()):
    sel = [y for y in (2025, 2026, 2027, 2050) if y in ys]
    out.append(f"| {c} | {t} | {len(ys)} | {min(ys)} to {max(ys)} | " +
               ', '.join(f'{ys[y][0]:g}' for y in sel) + ' | ' + ', '.join(f'{ys[y][1]:g}' for y in sel) + ' |')
# final vs before
fv = rd(JOB / 'final_vs_before.csv')
cnt = Counter()
for r in fv:
    cnt[(r['model'], r['point'], r['parameter'], r['category'])] += int(r['n_keys'])
out.append('\n### FINAL and Stage 4 files against LAC_RUN_FIX3, keys per model, point, parameter and category '
           '(`final_vs_before.csv`)\n')
out.append('| model | point | parameter | category | keys |')
out.append('|---|---|---|---|---|')
for k in sorted(cnt):
    out.append('| ' + ' | '.join(k) + f' | {cnt[k]:,} |')
out.append(f"\nKeys of category other: {sum(v for k, v in cnt.items() if k[3] == 'other')}. Models with no differing key: "
           + ', '.join(sorted({r['model'] for r in rd(JOB / 'solve_log.csv')} - {k[0] for k in cnt})) + '.')
# reused
sl = rd(JOB / 'solve_log.csv')
ru = defaultdict(list)
for r in sl:
    if r['status'] == 'reused':
        ru[(r['stage'], r['model'])].append(r['scenario'] + ('_' + r['case'] if r['case'] else ''))
out.append('\n### Reused runs (data file byte for byte the LAC_RUN_FIX3 file, its output in place)\n')
out.append('| stage | model | runs | scenarios and cases |')
out.append('|---|---|---|---|')
for (st, mo), v in sorted(ru.items()):
    out.append(f"| {st} | {mo} | {len(v)} | {', '.join(sorted(v))} |")
st = Counter((r['stage'], r['step'], r['status']) for r in sl)
out.append('\nRows of `solve_log.csv`: ' + '; '.join(f'{a}, {b}, {c}: {n}' for (a, b, c), n in sorted(st.items())) + '.')
# BAU new capacity by build group
groups = rd(M.ROOT / 'config' / 'scenarios' / 'rules' / 'build_rate_limits.csv')
per_gw = 1000.0
MODEL = {'CostaRica': 'CR_ENERGY', 'DominicanRepublic': 'RD_ENERGY', 'Ecuador': 'ECU_Energy', 'Guatemala': 'GUA_ENERGY',
         'Honduras': 'HON_ENERGY', 'Jamaica': 'JAM_ENERGY'}


def newcap(folder):
    d = defaultdict(float)
    for r in rd(folder / 'technology_activity.csv'):
        if r['scenario'] == 'BAU' and not r['case']:
            d[(r['model'], r['technology'], int(r['year']))] += float(r.get('new_capacity_gw') or 0.0)
    return d


A, B = newcap(JOB), newcap(fix3)
out.append('\n### BAU new capacity by plant group of the build rate limits table, 2025 and 2026 (GW), this run '
           '(LAC_RUN_FIX3 in brackets), with the record year of additions\n')
out.append('| country | group | record (GW) | 2025 | 2026 |')
out.append('|---|---|---|---|---|')
for g in groups:
    mo = MODEL.get(g['country'])
    techs = [t for t in g['technologies'].split('|') if t]
    vals = []
    for y in (2025, 2026):
        a = sum(A.get((mo, t, y), 0.0) for t in techs)
        b = sum(B.get((mo, t, y), 0.0) for t in techs)
        vals.append(f'{a:.4f} ({b:.4f})')
    if all(v == '0.0000 (0.0000)' for v in vals):
        continue
    rec = f"{float(g['largest_addition_mw']) / per_gw:.4f}" if g['largest_addition_mw'] else 'none'
    out.append(f"| {g['country']} | {g['technology_group']} | {rec} | {vals[0]} | {vals[1]} |")
out.append('\nGroups with no new capacity in 2025 and 2026 in either run are left out.')
# X13
for tag, f in (('before (LAC_RUN_FIX3 results)', 'x13_before.csv'), ('after (this run, results point)', 'x13_after.csv')):
    rows = rd(JOB / f)
    out.append(f'\n### X13 rows {tag}: {len(rows)}\n')
    if rows:
        out.append('| model | scenario | technology | cost group | year | values |')
        out.append('|---|---|---|---|---|---|')
        for r in rows:
            out.append(f"| {r['model']} | {r['scenario']} | {r['technology']} | {r['parameter']} | {r['year']} | "
                       f"{r['values']} |")
# gate counts
gc = rd(JOB / 'gate_counts.csv')
tot = defaultdict(lambda: [0, 0])
for r in gc:
    tot[(r['point'], r['cls'])][0] += int(r['fix3'])
    tot[(r['point'], r['cls'])][1] += int(r['now'])
out.append('\n### Suite counts per point, LAC_RUN_FIX3 and this run (`gate_counts.csv`)\n')
out.append('| point | class | LAC_RUN_FIX3 | this run |')
out.append('|---|---|---|---|')
for k in sorted(tot):
    out.append(f'| {k[0]} | {k[1]} | {tot[k][0]:,} | {tot[k][1]:,} |')
moved = [r for r in gc if int(r['change']) != 0]
out.append('\nRows that moved: ' + '; '.join(f"{r['point']} {r['check']} {r['cls']} {r['model'] or '(all)'} "
                                             f"{r['fix3']} to {r['now']}" for r in moved) + '.')
# seconds
ss = rd(JOB / 'stage_seconds.csv')
out.append('\n### Seconds per step (`stage_seconds.csv`)\n')
out.append('| step | seconds |')
out.append('|---|---|')
for r in ss:
    out.append(f"| {r['step']} | {float(r['seconds']):,.0f} |")
(JOB / 'stage_logs' / 'report4_parts.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
print('report4_parts.md', len(out), 'lines')
