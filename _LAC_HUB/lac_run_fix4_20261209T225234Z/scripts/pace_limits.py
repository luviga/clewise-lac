"""Step 5.1: OPT rule 7 pace from the FINAL files of this run (stage4_apply.build_rate_groups, pace_view,
pathway_pace, group_limit, as the opt command computes it), written as pace_limits_by_group.csv in the columns of
LAC_STAGE4_PACE (limit_at_head_gw: the limit written by that job), and compared with that job's table:
pace_limits_compare.csv lists every group with both limits and moved yes or no.
Usage: python -I pace_limits.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

ROOT, JOB = M.ROOT, M.JOB
PREV = ROOT / '_LAC_HUB' / 'stage4_pace_20261203T024705Z' / 'pace_limits_by_group.csv'
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402
from gates import gmpl  # noqa: E402

LAST = int(LT.controller('history_end_year'))


def r6(x):
    return '' if x in ('', None) else round(float(x), 6)


def write(name, rows):
    with open(JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


prev = {(r['model'], r['group']): r for r in csv.DictReader(open(PREV, encoding='utf-8'))}
bygroup, cmp_rows = [], []
for m in S4.models(ROOT):
    if m['kind'] != 'energy':
        continue
    mod, c = m['model'], m['country']
    groups = S4.build_rate_groups(ROOT, c)
    dims = gmpl.model_dims(str(ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    views = {sc: S4.pace_view(S4.data_path(ROOT, m, sc), dims) for sc in LT.scenarios('in_use')}
    pace, rows = S4.pathway_pace(views, groups, LAST)
    for g, (techs, rec) in groups.items():
        pc = pace.get(g)
        lim, basis = S4.group_limit(rec, pc[0] if pc else None)
        present = [t for t in techs if any(t in v.techs for v in views.values())]
        p = prev.get((mod, g), {})
        bygroup.append(dict(country=c, model=mod, group=g, technologies='|'.join(techs),
                            technologies_in_model='|'.join(present), record_limit_gw=r6(rec),
                            pathway_pace_gw=r6(pc[0]) if pc else '', pathway_scenario=pc[1] if pc else '',
                            pathway_year=pc[2] if pc else '', limit_written_gw=r6(lim),
                            limit_basis=basis or 'no limit', limit_at_head_gw=p.get('limit_written_gw', ''),
                            limit_rose='yes' if lim is not None and (rec is None or lim > rec + 1e-12) else ''))
        a, b = p.get('limit_written_gw', ''), r6(lim)
        moved = (a == '') != (b == '') or (a != '' and b != '' and abs(float(a) - float(b)) > 1e-9)
        cmp_rows.append(dict(country=c, model=mod, group=g, limit_lac_stage4_pace_gw=a,
                             basis_lac_stage4_pace=p.get('limit_basis', ''),
                             pace_lac_stage4_pace_gw=p.get('pathway_pace_gw', ''),
                             scenario_lac_stage4_pace=p.get('pathway_scenario', ''),
                             limit_this_run_gw=b, basis_this_run=basis or 'no limit',
                             pace_this_run_gw=r6(pc[0]) if pc else '', scenario_this_run=pc[1] if pc else '',
                             moved='yes' if moved else 'no'))
write('pace_limits_by_group.csv', bygroup)
write('pace_limits_compare.csv', cmp_rows)
print('groups', len(cmp_rows), 'moved', sum(r['moved'] == 'yes' for r in cmp_rows),
      'groups of the earlier table not found', len(set(prev) - {(r['model'], r['group']) for r in cmp_rows}))
