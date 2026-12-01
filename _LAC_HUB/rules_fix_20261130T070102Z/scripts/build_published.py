"""Steps 2 and 4: published_values_loaded.csv of this job = every row of the table of LAC_ENERGY_FIX, with
  - the blend rows (inputs/scenarios/blend_shares.csv) carrying the energy share the blend rule writes (a volume share
    converted with the heating values of inputs/scenarios/fuel_heating_values.csv, D3) in value_written;
  - the INTRANT rows of the Dominican LTS (D2): one row per class and written column (v_2050, Restriction_Type),
    from intrant_mapping.csv;
  - the two Dominican sector measures (D7) as loaded exactly.
Usage: py -I build_published.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402

SRC = M.ROOT / '_LAC_HUB' / 'energy_fix_20261129T224602Z' / 'published_values_loaded.csv'
rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
fields = list(rows[0])
n_blend = 0
for r in rows:
    mi = r['model_input']
    if r['result'] == 'loaded' and mi.startswith('inputs/scenarios/blend_shares.csv '):
        _, c, sc, fuel, y = mi.split()
        e = LT.blend_shares(c, sc, fuel, [int(y)])[0]
        pub = LT.blend_shares(c, sc, fuel, [int(y)], as_published=True)[0]
        if abs(e - pub) > 1e-12:
            r['value_written'] = f'{e:.6f}'
            r['unit_written'] = 'energy share of the blended fuel (published volume share converted, D3)'
            r['reason'] = (r['reason'] + f'; the volume share {pub:g} enters the model as the energy share {e:.4f}: '
                           f'e = v x Hb / (v x Hb + (1 - v) x Hf), lower heating values of fuel_heating_values.csv')
            n_blend += 1
mp = M.ROOT / 'DominicanRepublic' / 'RD_ENERGY' / 'B1_Scenario_Config.xlsx'
ids = {'TRAUTELE': 'DOM-LTS-PENME-PRIV-2050', 'TRSUVELE': 'DOM-LTS-PENME-PRIV-2050', 'TRMOTELE': 'DOM-LTS-PENME-MOTO-2050',
       'TRBPUELE': 'DOM-LTS-PENME-BUS-2050', 'TRMBSELE': 'DOM-LTS-PENME-BUS-2050', 'TRYLFELE': 'DOM-LTS-PENME-LCV-2050'}
for m in csv.DictReader(open(M.JOB / 'intrant_mapping.csv', encoding='utf-8')):
    cls, v = m['model_class'], float(m['value_2050'])
    base = dict(value_id=ids[cls], country='Dominican Republic', scenario='LTS', year='2050', value_standard=v,
                unit_standard='fraction', check_status='3 of 3', result='loaded')
    rows.append(dict(base, model_input=f'DominicanRepublic/RD_ENERGY/B1_Scenario_Config.xlsx Tech_Adoption LTS {cls} v_2050',
                     value_written=v, unit_written='share of the class output',
                     reason=f'INTRANT plan (GEN-104, {m["pages"]}): {m["plan_category"]} mapped to {cls}; LTS equals NDC '
                            f'through 2035, then a straight line from the NDC 2035 share to the 2050 value (D2)'))
    rows.append(dict(base, model_input=f'DominicanRepublic/RD_ENERGY/B1_Scenario_Config.xlsx Tech_Adoption LTS {cls} Restriction_Type',
                     value_written='Min/Max', unit_written='', reason='published value exact (minimum and maximum)'))
for r in rows:
    if r['value_id'] in ('DR-SM-01', 'DR-SM-02'):
        raise SystemExit('the source table already holds the Dominican measures')
for vid, sc, y, v, unit, mi, why in (
        ('DR-SM-01', 'NDC', '2030', 0.05, 'share of BAU tonnes',
         'DominicanRepublic/RD_IPPU/B1_Scenario_Config.xlsx IPPU NDC E5IPPUREFR_AC_HFC* SpecifiedAnnualDemand',
         'HFC demand exactly 0.95 x BAU in 2030, straight line from 2024, held after (D7); LTS equals NDC through 2035'),
        ('DR-SM-02', 'NDC', '2035', 0.07, 'share of municipal solid waste',
         'DominicanRepublic/RD_WASTE/B1_Scenario_Config.xlsx Waste NDC INORG_RCY_OS TotalTechnologyAnnualActivityLowerLimit',
         'recycled inorganic waste exactly 0.07 of municipal solid waste in 2035, straight line from its 2024 share, held '
         'after; the other routes rebuilt from their shares (D7); LTS equals NDC through 2035')):
    rows.append(dict(value_id=vid, country='Dominican Republic', scenario=sc, year=y, value_standard=v, unit_standard=unit,
                     check_status='3 of 3', result='loaded', model_input=mi, value_written=v, unit_written=unit, reason=why))
with open(M.JOB / 'published_values_loaded.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows;', n_blend, 'blend rows converted')
