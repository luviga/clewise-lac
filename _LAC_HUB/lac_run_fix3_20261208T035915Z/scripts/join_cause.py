"""Step 1: join_cause.csv. For each plant of the brief's J1 and J2 lists and every other BAU plant whose output moves
more than 25 percent and 0.3 PJ from anchor_year to the year after (LAC_RUN_FIX2 results): solved output of both years,
its share of plant generation in anchor_year as solved, its Stage 0 anchor share (the share column of Stage 1, at
anchor_year), its Stage 1 and Stage 2 share of the year after, its Stage 3 lower and upper limits of that year (BAU
FINAL data file), the rule that set the value, and why the anchor share differs from the solved share (> 0.002).
Inputs are the LAC_RUN_FIX2 state saved in <tmp>/before. Usage: python -I join_cause.py <before folder> <fix2 job> <out>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import gmpl  # noqa: E402

before, fix2, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
A = int(LT.controller('anchor_year'))
Y = A + 1
MODEL_OF = {'CostaRica': 'CR_ENERGY', 'DominicanRepublic': 'RD_ENERGY', 'Ecuador': 'ECU_Energy',
            'Guatemala': 'GUA_ENERGY', 'Honduras': 'HON_ENERGY', 'Jamaica': 'JAM_ENERGY'}
PATH = {r['model']: r['path'] for r in csv.DictReader(open(M.ROOT / 'config/gates/models.csv', encoding='utf-8'))}
LISTED = {('DominicanRepublic', t) for t in ('PPPVT', 'PPPVD', 'PPDFOI', 'PPADSL')} | \
    {('Jamaica', t) for t in ('PPNGS', 'PPFOI', 'PPDSL')} | \
    {('CostaRica', t) for t in ('PWRWNONS', 'PWRGEO', 'PWRFOI', 'PWRDSL')} | \
    {('Ecuador', t) for t in ('PPPVD', 'PPIBIM', 'PPRNGS', 'PPBGS', 'PPBIM', 'PPHD')} | \
    {('Honduras', t) for t in ('PPBIM', 'PPWNDON')}

# solved output (fix2, BAU, base case)
act = defaultdict(dict)
grp = {}
for r in csv.DictReader(open(fix2 / 'technology_activity.csv', encoding='utf-8')):
    if r['scenario'] == 'BAU' and not r['case'] and r['year'] in (str(A), str(Y)) and r['country'] in MODEL_OF:
        act[(r['country'], r['technology'])][int(r['year'])] = float(r['activity_pj'])
        grp[(r['country'], r['technology'])] = r['plant_group']
tot = defaultdict(float)
for (c, t), v in act.items():
    for y, x in v.items():
        tot[(c, y)] += x

# Stage 0 anchor shares and history pins
col = LT.controller_by_country('share_column', '1')
s0 = {}
for r in csv.DictReader(open(before / '_STAGE0_OUTPUT' / 'STAGE0_RECOMMENDED_SHARES.csv', encoding='utf-8')):
    if int(r['Year']) == A:
        s0[(r['Country'], r['Technology'])] = r
lower_in = {}
for c in MODEL_OF:
    d = LT.country_table('model_dir')[c]['model_dir']
    p = M.ROOT / c / d / 'B1_Output_Params' / 'BAU' / 'TotalTechnologyAnnualActivityLowerLimit.csv'
    for r in csv.DictReader(open(p, encoding='utf-8')):
        if int(float(r['YEAR'])) == A:
            lower_in[(c, r['TECHNOLOGY'])] = float(r['Value'])


def sheet(folder, name):
    df = pd.read_excel(before / folder / 'CONTROLLER_NEW_SCENARIOS.xlsx', sheet_name=name)
    df = df[df['Scenario'] == 'BAU']
    return {(r['Country'], r['Tech']): r for _, r in df.iterrows()}


s1 = sheet('_STAGE1_OUTPUT', 'TARGET_SHARES')
s2 = sheet('_STAGE2_OUTPUT', 'TARGET_SHARES')
s2lo = sheet('_STAGE2_OUTPUT', 'CURRENT_LOWER')

# Stage 2 correction rows kept (not comment lines) for BAU in year Y
corr = set()
for f in (before / '_STAGE2_INPUTS').glob('*.csv'):
    for line in open(f, encoding='utf-8', errors='replace'):
        if line.startswith('#') or line.startswith('Country'):
            continue
        p = line.split(',')
        if len(p) > 4 and p[1] == 'BAU' and p[3].strip() == str(Y):
            corr.add((p[0], p[2]))

# Stage 3 limits of year Y in the BAU FINAL file
lim = {}
for c, mo in MODEL_OF.items():
    dims = gmpl.model_dims(str(M.ROOT / PATH[mo] / 'OSeMOSYS_Model.txt'))
    dat = gmpl.read_data(str(before / PATH[mo] / 'Executables' / 'BAU_FINAL_0' / 'BAU_FINAL_0.txt'), dims)
    for name, tag in (('TotalTechnologyAnnualActivityLowerLimit', 'lo'), ('TotalTechnologyAnnualActivityUpperLimit', 'up')):
        p = dat.params.get(name)
        for k, v in (p.values.items() if p else []):
            if int(k[-1]) == Y:
                lim[(c, k[1], tag)] = v

hyd = set(LT.techs('hydro_token'))
rows = []
for (c, t), v in sorted(act.items()):
    a, b = v.get(A, 0.0), v.get(Y, 0.0)
    moved = abs(b - a) > 0.3 and (a == 0 or abs(b - a) / a > 0.25)
    if (c, t) not in LISTED and not moved:
        continue
    g = grp[(c, t)]
    sh_solved = a / tot[(c, A)]
    r0 = s0.get((c, t))
    anchor = float(r0[col[c]]) / 100 if r0 is not None else None
    # rule of the year after anchor_year (LAC_RUN_FIX2)
    if (c, t) in corr:
        rule = 'correction row kept (stage2_apply_v2.apply_stage2, _STAGE2_INPUTS)'
    elif g == 'hydro':
        rule = 'normal hydro freeze: normal capacity factor x capacity in service, per plant (normal_hydrology.hydro_freeze_pj via normal_shares)'
    else:
        rule = ('normal share of the plant group, split by the anchor shares of the group (normal_hydrology.normal_shares; '
                'stage1_share_analyzer_v16.process_country plateau years)')
    rule += '; plant need factor (stage2_apply_v2.needed_lower); Stage 3 band (stage3_apply)'
    lo, up = lim.get((c, t, 'lo')), lim.get((c, t, 'up'))
    if lo is not None and b <= lo * (1 + 1e-4) + 1e-6:
        where = 'solved at its Stage 3 lower limit'
    elif up is not None and b >= up * (1 - 1e-4) - 1e-6:
        where = 'solved at its Stage 3 upper limit'
    else:
        where = 'solved between its Stage 3 limits'
    why = ''
    if anchor is not None and abs(anchor - sh_solved) > 0.002:
        A_ = float(r0['Share_A_LowerLimit_Pct'])
        B_ = float(r0['Share_B_FullCeiling_Pct'])
        C_ = float(r0['Share_C_Actual_Pct'])
        li = lower_in.get((c, t), 0.0)
        if B_ > A_ and B_ > C_:
            why = (f'the share column {col[c]} is max(lower limit share A {A_}, full potential share B {B_}) scaled to '
                   f'100 (stage0_recommend_shares.py column E); B is the capacity in service at full capacity factor, '
                   f'above the history output (Stage 0 actual C {C_} percent; input lower limit of {A} {li:g} PJ)')
        elif A_ == 0 and C_ > 0:
            why = (f'the inputs do not pin the plant in {A} (lower limit 0); column E takes B {B_} percent while the '
                   f'solve ran it at C {C_} percent (Stage 0 OPTIMIZER)')
        else:
            why = (f'column E is max(A {A_}, B {B_}) scaled by 100 over the sum of max(A, B) of all plants; that sum is '
                   f'not 100, so a pinned plant (C {C_} percent) gets a scaled share')
    rows.append(dict(model=MODEL_OF[c], country=c, plant=t, plant_group=g, listed_in_brief='yes' if (c, t) in LISTED else 'no',
                     solved_pj_anchor_year=round(a, 4), solved_pj_next_year=round(b, 4),
                     share_solved_anchor_year=round(sh_solved, 5),
                     anchor_share_stage0=round(anchor, 5) if anchor is not None else '',
                     stage1_share_next_year=round(float(s1[(c, t)][Y]), 5) if (c, t) in s1 else '',
                     stage2_share_next_year=round(float(s2[(c, t)][Y]), 5) if (c, t) in s2 else '',
                     stage2_lower_pj_next_year=round(float(s2lo[(c, t)][Y]), 4) if (c, t) in s2lo else '',
                     stage3_lower_pj_next_year='' if lo is None else round(lo, 4),
                     stage3_upper_pj_next_year='' if up is None else round(up, 4),
                     rule_next_year=rule, solved_position=where, anchor_vs_solved_cause=why))
with open(out, 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(out, len(rows), 'rows;', sum(1 for r in rows if r['anchor_vs_solved_cause']), 'with anchor share off by > 0.002')
