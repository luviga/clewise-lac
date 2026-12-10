"""Step 3.3 and 3.4 tables.
join_generation.csv: per model, scenario (BAU, NDC, LTS) and year from history_end_year: the Stage 0 plant generation
  (the old multiplier of the controller shares), the plant need of the Stage 0 solve (delivered electricity the plants
  must supply), the generation the controller now asks (sum of the Stage 2 lower limits), the solved plant generation
  before (LAC_RUN) and after (this run), and the unused production of the fuels power plants produce before and after.
join_steps.csv: per model and plant group, the BAU generation of 2024, 2025 and 2026 after this run and the change,
  with the file that sets the 2025 and 2026 values: a plant of the Stage 2 FROZEN sheet names its override row; any
  other plant takes the Stage 1 rule (plateau at the 2024 anchor share of the Stage 0 recommended shares) times the
  plant generation of step 3.3. The steps are data or rules of Stage 1, left as they are (step 3.4).
Usage: python -I join_tables.py <LAC_RUN results_summary.csv> <LAC_RUN fuel_balance.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict

import pandas as pd

JOB, ROOT = M.JOB, M.ROOT
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402

last = int(LT.controller('history_end_year'))
before_sum = pd.read_csv(sys.argv[1])
before_fb = pd.read_csv(sys.argv[2])
after_sum = pd.read_csv(JOB / 'results_summary.csv')
after_fb = pd.read_csv(JOB / 'fuel_balance.csv')
den = pd.read_excel(ROOT / '_STAGE0_OUTPUT' / 'STAGE0_DENOMINATORS.xlsx', 'ALL')
lo = pd.read_excel(ROOT / '_STAGE2_OUTPUT' / 'CONTROLLER_NEW_SCENARIOS.xlsx', 'CURRENT_LOWER')
cmodel = {LT.country_value(c, 'name'): m for c in LT.countries()
          for m in [next(r['model'] for r in csv.DictReader(open(ROOT / 'config' / 'gates' / 'models.csv'))
                         if r['path'] == LT.model_path(c))]}


def gen(df):
    cols = [c for c in df.columns if c.startswith('gen_pj_')]
    d = df[df['case'].isna()] if 'case' in df.columns else df
    return {(r.model, r.scenario, int(r.year)): sum(float(r[c]) for c in cols if r[c] == r[c]) for _, r in d.iterrows()}


def unused(df):
    d = df[df['case'].isna()]
    out = defaultdict(float)
    for _, r in d.iterrows():
        out[(r.model, r.scenario, int(r.year))] += max(0.0, r.production - r.use - r.demand)
    return out


gb, ga, ub, ua = gen(before_sum), gen(after_sum), unused(before_fb), unused(after_fb)
rows = []
for c, m in cmodel.items():
    for sc in LT.scenarios():
        d = den[(den.Country == c) & (den.Scenario == f'{sc}_S0')].set_index('Year')
        lsub = lo[(lo.Country == c) & (lo.Scenario == sc)]
        for y in range(last, 2051):
            rows.append(dict(model=m, scenario=sc, year=y,
                             stage0_generation_pj=round(float(d.loc[y, 'Empirical_Gen_PJ']), 4) if y in d.index else '',
                             plant_need_delivered_pj=round(float(d.loc[y, 'Plant_Need_Delivered_PJ']), 4)
                             if y in d.index and 'Plant_Need_Delivered_PJ' in d.columns else '',
                             controller_generation_pj=round(float(lsub[y].sum()), 4) if y in lsub.columns else '',
                             solved_generation_before_pj=round(gb.get((m, sc, y), 0.0), 4),
                             solved_generation_after_pj=round(ga.get((m, sc, y), 0.0), 4),
                             unused_before_pj=round(ub.get((m, sc, y), 0.0), 4),
                             unused_after_pj=round(ua.get((m, sc, y), 0.0), 4)))
with open(JOB / 'join_generation.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('join_generation.csv', len(rows))

fr = pd.read_excel(ROOT / '_STAGE2_OUTPUT' / 'CONTROLLER_NEW_SCENARIOS.xlsx', 'FROZEN')
groups = {r['technology'].upper(): r['value'] for r in csv.DictReader(open(ROOT / 'config' / 'scenarios' /
                                                                         'technology_types.csv', encoding='utf-8'))
          if r['group'] == 'plant_group'}
srows = []
a = after_sum[(after_sum['case'].isna()) & (after_sum.scenario == LT.scenario('base'))]
for m in a.model.unique():
    x = a[a.model == m].set_index('year')
    c = next(k for k, v in cmodel.items() if v == m) if m in cmodel.values() else ''
    fz = fr[(fr.Country == c) & (fr.Scenario == LT.scenario('base'))]
    for col in [k for k in x.columns if k.startswith('gen_pj_')]:
        v = [float(x.loc[y, col]) if y in x.index and x.loc[y, col] == x.loc[y, col] else 0.0 for y in (2024, 2025, 2026)]
        if max(v) < 0.5:
            continue
        g = col[len('gen_pj_'):]
        fzg = [r for _, r in fz.iterrows() if any(tok in str(r['Tech']).upper() for tok, gv in groups.items() if gv == g)]
        src = ('Stage 2 FROZEN sheet, override rows: ' + '; '.join(sorted({str(r.get('Override_Note', '')).replace(chr(0x2014), '-')[:80]
                                                                             for r in fzg})) if fzg else
               'Stage 1 rule: plateau at the 2024 anchor share (_STAGE0_OUTPUT/STAGE0_RECOMMENDED_SHARES.csv, history '
               'share) times the plant generation of step 3.3')
        srows.append(dict(model=m, plant_group=g, gen_2024_pj=round(v[0], 4), gen_2025_pj=round(v[1], 4),
                          gen_2026_pj=round(v[2], 4), change_2024_2025=round(v[1] - v[0], 4),
                          change_2025_2026=round(v[2] - v[1], 4),
                          share_change_2024_2025=round((v[1] - v[0]) / v[0], 4) if v[0] else '', set_by=src))
with open(JOB / 'join_steps.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(srows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(srows)
print('join_steps.csv', len(srows))
