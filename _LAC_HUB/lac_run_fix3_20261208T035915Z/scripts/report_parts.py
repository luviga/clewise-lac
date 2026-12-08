"""Markdown parts of the LAC_RUN_FIX2 REPORT that come straight from the tables, written to
stage_logs/report_parts.md: normal hydrology per country with records and sources, dry factors before and after,
normal_hydrology_effect.csv in full, gate counts, stage seconds, solves by stage.
Usage: python -I report_parts.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import pandas as pd  # noqa: E402

JOB, ROOT = M.JOB, M.ROOT
H = ROOT / 'inputs' / 'history'
out = []


def table(df):
    cols = list(df.columns)
    out.append('| ' + ' | '.join(cols) + ' |')
    out.append('|' + '---|' * len(cols))
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join('' if (isinstance(v, float) and v != v) else str(v) for v in r) + ' |')
    out.append('')


rec = pd.read_csv(H / 'normal_hydrology_records.csv')
nh = pd.read_csv(H / 'normal_hydrology.csv')
rows = []
for c in sorted(nh.country.unique()):
    s = nh[nh.country == c]
    cf = s[s.item == 'normal_hydro_capacity_factor'].iloc[0]
    lo = s[s.item == 'lowest_hydro_capacity_factor'].iloc[0]
    sh = s[s.item == 'normal_share']
    r = rec[rec.country == c]
    rows.append(dict(country=c, normal_hydro_cf=round(cf.value, 4), cf_years=cf.years_used.replace('|', ' '),
                     lowest_cf=f"{lo.value:.4f} ({lo.note.replace('lowest year ', '')})",
                     normal_shares_of_non_hydro='; '.join(f'{g} {v:.3f}' for g, v in zip(sh.group, sh.value)),
                     share_years=sh.years_used.iloc[0].replace('|', ' '), records=len(r),
                     sources=r.source_id.nunique(), record_years=f'{r.year.min()} to {r.year.max()}'))
out.append('### Normal hydrology per country (inputs/history/normal_hydrology.csv)\n')
table(pd.DataFrame(rows))

d = pd.read_csv(ROOT / 'inputs' / 'scenarios' / 'dry_hydro_factors.csv')
out.append('### Dry hydro factors, before (Ember, LAC_RUN_FIX) and after (operator records)\n')
table(pd.DataFrame(dict(country=d.country, before_factor=d.ember_factor,
                        before_lowest=[f'{a:.4f} ({b})' for a, b in zip(d.lowest_capacity_factor, d.lowest_year)],
                        before_mean=d.mean_capacity_factor.round(4), before_years=d.years_used,
                        after_factor=d.factor,
                        after_lowest=[f'{a:.4f} ({b})' for a, b in zip(d.operator_lowest_capacity_factor,
                                                                        d.operator_lowest_year)],
                        after_normal=d.operator_normal_capacity_factor.round(4),
                        after_years=d.operator_years_used)))

e = pd.read_csv(JOB / 'normal_hydrology_effect.csv')
out.append('### normal_hydrology_effect.csv (in full)\n')
table(e)

g = pd.read_csv(JOB / 'gate_counts.csv')
out.append('### gate_counts.csv (LAC_RUN_FIX against this run)\n')
table(g)

s = pd.read_csv(JOB / 'stage_seconds.csv')
out.append('### stage_seconds.csv\n')
table(s)

sl = pd.read_csv(JOB / 'solve_log.csv', dtype=str)
c = sl.groupby(['stage', 'step', 'run', 'status']).size().reset_index(name='solves')
out.append('### Solves by stage (solve_log.csv)\n')
table(c)
(JOB / 'stage_logs' / 'report_parts.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
print('report_parts.md', len(out))
