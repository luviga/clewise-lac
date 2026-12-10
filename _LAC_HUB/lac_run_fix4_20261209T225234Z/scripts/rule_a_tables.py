"""Steps 2 and 3, tables of rule A after Stages 1 to 3 of this run (inputs only, no solve needed):
  rule_a_shares.csv          BAU, every power plant of the six energy models, years 2025 and 2026: anchor activity
                             (PJ) and its source (input or stage0), anchor share, rule A share (normal_hydrology), Stage 2
                             share and lower limit of this run and of LAC_RUN_FIX3 (<before>/_STAGE2_OUTPUT)
  join_rule_overrides.csv    every BAU plant year of 2025 and 2026 where another rule sets the value instead of rule A:
                             a kept correction row (_STAGE2_INPUTS, with its reference), a Stage 2 share more than
                             join_share_tolerance from rule A, or a Stage 3 lower limit (BAU FINAL file) that is not the
                             Stage 2 lower limit
  history_years_check.csv    the Stage 1 and Stage 2 shares of every scenario and plant in the years up to anchor_year,
                             this run against LAC_RUN_FIX3: count of cells and largest difference per country
Usage: python -I rule_a_tables.py <before folder>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT, JOB = M.ROOT, M.JOB
sys.path.insert(0, str(ROOT))
import lac_tables as LT  # noqa: E402
import normal_hydrology as NHY  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

before = Path(sys.argv[1])
base = LT.scenario('base')
anchor = int(LT.controller('anchor_year'))
plateau = [int(y) for y in LT.controller_list('plateau_years', '1')]
tol = float(GC.thresholds(ROOT)['join_share_tolerance'])
mdir = LT.country_table('model_dir')
PATH = {r['model']: r['path'] for r in csv.DictReader(open(ROOT / 'config/gates/models.csv', encoding='utf-8'))}
MODEL_OF = {'CostaRica': 'CR_ENERGY', 'DominicanRepublic': 'RD_ENERGY', 'Ecuador': 'ECU_Energy',
            'Guatemala': 'GUA_ENERGY', 'Honduras': 'HON_ENERGY', 'Jamaica': 'JAM_ENERGY'}


def sheet(folder, name):
    return pd.read_excel(folder / 'CONTROLLER_NEW_SCENARIOS.xlsx', sheet_name=name)


def write(name, rows):
    with open(JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


s2 = {k: sheet(ROOT / '_STAGE2_OUTPUT', k) for k in ('TARGET_SHARES', 'CURRENT_LOWER')}
b2 = {k: sheet(before / '_STAGE2_OUTPUT', k) for k in ('TARGET_SHARES', 'CURRENT_LOWER')}


def lookup(df, c, t, y, s=base):
    r = df[(df['Country'] == c) & (df['Scenario'] == s) & (df['Tech'] == t)]
    return float(r.iloc[0][y]) if not r.empty else None


corr = {}  # (country, tech, year) -> (share, reference)
for f in sorted((ROOT / '_STAGE2_INPUTS').glob('*.csv')):
    for rr in csv.reader(open(f, encoding='utf-8', errors='replace')):
        if not rr or rr[0].startswith('#') or rr[0] == 'Country' or len(rr) < 5 or rr[1] != base:
            continue
        try:
            y = int(float(rr[3]))
        except ValueError:
            continue
        if y in plateau:
            corr[(rr[0], rr[2], y)] = (float(rr[4]) / 100.0, rr[7] if len(rr) > 7 else '', f.name)

pg_rows, ov_rows = [], []
tab = NHY.table()
for c, mo in MODEL_OF.items():
    techs = sorted(set(s2['TARGET_SHARES'][(s2['TARGET_SHARES']['Country'] == c) &
                                           (s2['TARGET_SHARES']['Scenario'] == base)]['Tech']))
    src = {}
    ra = NHY.rule_a_inputs(c, ROOT / c / mdir[c]['model_dir'] / 'B1_Output_Params' / base, techs,
                           ROOT / '_STAGE0_OUTPUT', tab, src)
    a_pj, hyd, freeze, htot, fos, pot = ra
    a_tot = sum(a_pj.values())
    gen = {int(r['Year']): float(r['Empirical_Gen_PJ']) for r in
           csv.DictReader(open(ROOT / '_STAGE0_OUTPUT' / c / f'EMPIRICAL_GEN__{c}__{base}_S0.csv', encoding='utf-8'))}
    pgf = NHY.plant_group(c)
    dims = gmpl.model_dims(str(ROOT / PATH[mo] / 'OSeMOSYS_Model.txt'))
    fin = gmpl.read_data(str(ROOT / PATH[mo] / 'Executables' / f'{base}_FINAL_0' / f'{base}_FINAL_0.txt'), dims)
    lo3 = fin.params.get('TotalTechnologyAnnualActivityLowerLimit')
    for y in plateau:
        fixed = {t: v[0] for (cc, t, yy), v in corr.items() if cc == c and yy == y}
        sh = NHY.rule_a_year(ra, gen.get(y, 0.0), y, fixed)
        sh0 = NHY.rule_a_year(ra, gen.get(y, 0.0), y)
        for t in techs:
            s2s, s2l = lookup(s2['TARGET_SHARES'], c, t, y), lookup(s2['CURRENT_LOWER'], c, t, y)
            pg_rows.append(dict(country=c, model=mo, plant=t, plant_group=pgf(t) or 'other',
                                kind='hydro' if t in hyd else 'fossil' if t in fos else 'other', year=y,
                                anchor_pj=round(a_pj.get(t, 0.0), 6), anchor_source=src.get(t, ''),
                                anchor_share=round(a_pj.get(t, 0.0) / a_tot, 6) if a_tot else '',
                                stage0_generation_pj=round(gen.get(y, 0.0), 4), normal_hydro_pj=round(htot, 4),
                                rule_a_share_uncapped=round(NHY.rule_a_shares(gen.get(y, 0.0), a_pj, hyd, htot,
                                                                              fos).get(t, 0.0), 6),
                                output_potential_pj=round(pot.get((t, y), 0.0), 4),
                                rule_a_share=round(sh.get(t, 0.0), 6),
                                stage2_share=s2s, stage2_lower_pj=s2l,
                                before_stage2_share=lookup(b2['TARGET_SHARES'], c, t, y),
                                before_stage2_lower_pj=lookup(b2['CURRENT_LOWER'], c, t, y)))
            if (c, t, y) in corr:
                v, ref, fn = corr[(c, t, y)]
                ov_rows.append(dict(country=c, model=mo, plant=t, year=y, rule='kept correction row (Stage 2)',
                                    value=round(v, 6), rule_a_value=round(sh0.get(t, 0.0), 6), unit='share',
                                    source=f'{fn}: {ref}'))
            elif s2s is not None and abs(s2s - sh.get(t, 0.0)) > tol:
                ov_rows.append(dict(country=c, model=mo, plant=t, year=y, rule='Stage 2 share differs from rule A',
                                    value=s2s, rule_a_value=round(sh.get(t, 0.0), 6), unit='share',
                                    source='stage2_apply_v2.py'))
            v3 = lo3.values.get((fin.sets['REGION'][0], t, str(y))) if lo3 else None
            v3 = lo3.default if (v3 is None and lo3 is not None) else v3
            if s2l is not None and v3 is not None and abs(v3 - round(s2l, 4)) > max(2e-4, 1e-4 * abs(s2l)):
                ov_rows.append(dict(country=c, model=mo, plant=t, year=y, rule='Stage 3 lower limit is not the Stage 2 '
                                    'lower limit', value=v3, rule_a_value=round(s2l, 6), unit='PJ',
                                    source='stage3_apply.py'))
write('rule_a_shares.csv', pg_rows)
if not ov_rows:
    ov_rows = [dict(country='', model='', plant='', year='', rule='none', value='', rule_a_value='', unit='',
                    source='')]
write('join_rule_overrides.csv', ov_rows)

# history years of Stages 1 and 2 against LAC_RUN_FIX3
hist = []
for folder in ('_STAGE1_OUTPUT', '_STAGE2_OUTPUT'):
    a, b = sheet(ROOT / folder, 'TARGET_SHARES'), sheet(before / folder, 'TARGET_SHARES')
    ys = [y for y in a.columns if isinstance(y, int) and y <= anchor]
    da = {(r['Country'], r['Scenario'], r['Tech'], y): float(r[y]) for _, r in a.iterrows() for y in ys}
    db = {(r['Country'], r['Scenario'], r['Tech'], y): float(r[y]) for _, r in b.iterrows() for y in ys}
    per = defaultdict(list)
    for k in set(da) | set(db):
        per[k[0]].append(abs(da.get(k, 0.0) - db.get(k, 0.0)))
    for c, d in sorted(per.items()):
        hist.append(dict(stage=folder.strip('_').split('_')[0].lower(), country=c, cells=len(d),
                         cells_different=sum(1 for x in d if x > 1e-9), largest_difference=max(d) if d else 0.0))
write('history_years_check.csv', hist)
