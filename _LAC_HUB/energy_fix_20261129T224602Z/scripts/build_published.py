"""Step 2.5 (and steps 3, 4): published_values_loaded.csv of this job. It starts from LAC_ALIGN's table (the check
suite reads the latest job's table, so every row that still applies is carried) and updates every row this job
changes, with the column and year actually written:
  Honduras HON-T027, T028, T029: the 2035 value in v_2035 (held in v_2040 and v_2050 in NDC); LTS electric classes
      follow the SEN electromobility strategy (HON-LTS-ENME-2050: 0.1 in 2040, 0.15 in 2050); hybrids held flat;
  Costa Rica CR-T084 and CR-T085 not used in LTS (rule E part 5); CR-T083 and CR-T086 loaded in LTS v_2050;
      passenger rail LTS keeps the NDC path (CR-T013 held in v_2050);
  blends CR-T020, CR-T021, GUA-T014, HON-T024 loaded into inputs/scenarios/blend_shares.csv;
  capacity CR-T042, CR-T043, HON-T093, JAM-T120 loaded into the Electrical rows (minimum = maximum capacity);
  CR-T044 loaded on the battery technology STOELE added to the Costa Rica model.
Usage: py -I build_published.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

SRC = M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'published_values_loaded.csv'
OUT = M.JOB / 'published_values_loaded.csv'
rows = list(csv.DictReader(open(SRC, encoding='utf-8', newline='')))
F = list(rows[0])
H = 'Honduras/HON_ENERGY/B1_Scenario_Config.xlsx Tech_Adoption'
CRB = 'CostaRica/CR_ENERGY/t1_confection/B1_Scenario_Config.xlsx Tech_Adoption'
ELE = ['TRAUTELE', 'TRTAXELE', 'TRMOTELE', 'TRSUVELE', 'TRBPUELE', 'TRBTURELE', 'TRMBSELE', 'TRYTKELE', 'TRYLFELE']
proto = {r['value_id']: r for r in rows}


def mk(vid, sc, mi, val, unit='share of the class output', reason='', year=None, value=None, country=None,
       scenario=None):
    p = dict(proto.get(vid, {}))
    p.update(value_id=vid, result='loaded', model_input=mi, value_written=val, unit_written=unit, reason=reason)
    if year is not None:
        p['year'] = year
    if value is not None:
        p['value_standard'] = value
    if country is not None:
        p['country'] = country
    if scenario is not None:
        p['scenario'] = scenario
    for k in F:
        p.setdefault(k, '')
    return p


drop = {'HON-T027', 'HON-T028', 'HON-T029', 'CR-T083', 'CR-T084', 'CR-T085', 'CR-T086', 'CR-T020', 'CR-T021',
        'GUA-T014', 'HON-T024', 'CR-T042', 'CR-T043', 'HON-T093', 'JAM-T120', 'CR-T044'}
out = [r for r in rows if r['value_id'] not in drop]
# the NDC 2035 public transport value held in LTS v_2050 gives way to CR-T083 (long-term value of 2050)
out = [r for r in out if not (r['value_id'] == 'CR-T015' and r['model_input'].endswith(' LTS TRNBUSELE v_2050')
                              or r['value_id'] == 'CR-T015' and r['model_input'].endswith(' LTS TRNMICELE v_2050'))]
# CR-T013 LTS: held in v_2050 (rule E part 4)
out.append(mk('CR-T013', 'LTS', f'{CRB} LTS TRNPASRAIELE v_2050', 0.5, reason='rule E part 4: one published value, held flat; replaces CR-T084 (rule E part 5)'))
# Honduras
for sc in ('NDC', 'LTS'):
    for t in ELE:
        out.append(mk('HON-T027', sc, f'{H} {sc} {t} v_2035', 0.075))
        out.append(mk('HON-T027', sc, f'{H} {sc} {t} Restriction_Type', 'Min/Max', unit=''))
        if sc == 'NDC':
            out.append(mk('HON-T027', sc, f'{H} {sc} {t} v_2040', 0.075, reason='held after its year (rule E part 1)'))
            out.append(mk('HON-T027', sc, f'{H} {sc} {t} v_2050', 0.075, reason='held after its year (rule E part 1)'))
        else:
            for col, v in (('v_2040', 0.1), ('v_2050', 0.15)):
                out.append(mk('HON-LTS-ENME-2050', sc, f'{H} {sc} {t} {col}', v, year=2050, value=0.15,
                              country='Honduras', scenario='LTS',
                              reason='rule E part 3: SEN Estrategia Nacional de Movilidad Electrica 2023 (PDF p.24): '
                                     '15 percent of the national fleet electric in 2050; straight line from 0.075 in 2035'))
    for vid, techs, v in (('HON-T028', ['TRAUTHG'], 0.2), ('HON-T029', ['TRYTKHD', 'TRYLFHD'], 0.15)):
        for t in techs:
            out.append(mk(vid, sc, f'{H} {sc} {t} v_2035', v))
            out.append(mk(vid, sc, f'{H} {sc} {t} Restriction_Type', 'Min/Max', unit=''))
            for col in ('v_2040', 'v_2050'):
                out.append(mk(vid, sc, f'{H} {sc} {t} {col}', v, reason='held after its year (rule E part 1; in LTS rule E part 4: one published value, held flat)'))
# Costa Rica LTS
for vid in ('CR-T084', 'CR-T085'):
    r = dict(proto[vid])
    r.update(result='not used', model_input='', value_written='', unit_written='',
             reason='rule E part 5: a long-term value dated 2035 or earlier is overruled by the NDC and not moved to another year')
    out.append(r)
for t in ('TRNSEDELE', 'TRNSUVELE', 'TRNMOTELE', 'TRNTAXELE'):
    out.append(mk('CR-T086', 'LTS', f'{CRB} LTS {t} v_2050', 0.95, reason='rule E part 3: zero emission read as electric (hydrogen is out of every model); straight line from the NDC 2035 value'))
for t in ('TRNBUSELE', 'TRNMICELE'):
    out.append(mk('CR-T083', 'LTS', f'{CRB} LTS {t} v_2050', 0.85, reason='rule E part 3: zero emission read as electric; straight line from the NDC 2035 value (CR-T015)'))
# blends
BL = 'inputs/scenarios/blend_shares.csv'
for vid, c, fuel, y, v in (('CR-T020', 'CostaRica', 'ethanol', 2027, 0.10), ('CR-T021', 'CostaRica', 'ethanol', 2030, 0.15),
                           ('GUA-T014', 'Guatemala', 'ethanol', 2035, 0.10), ('HON-T024', 'Honduras', 'ethanol', 2030, 0.05),
                           ('HON-T024', 'Honduras', 'biodiesel', 2030, 0.05)):
    for sc in ('NDC', 'LTS'):
        out.append(mk(vid, sc, f'{BL} {c} {sc} {fuel} {y}', v, unit='blend share (fraction)',
                      reason='rule E: exact in its year, straight line between published years, held after; LTS equals NDC through 2035'))
# capacity
for vid, mdl, tech, y, gw in (('CR-T042', 'CostaRica/CR_ENERGY/t1_confection', 'PP_SPV_DG', 2030, 0.25),
                              ('CR-T043', 'CostaRica/CR_ENERGY/t1_confection', 'PP_SPV_DG', 2035, 0.30),
                              ('HON-T093', 'Honduras/HON_ENERGY', 'STOELE', 2035, 0.215),
                              ('JAM-T120', 'Jamaica/JAM_ENERGY', 'STOELE', 2041, 0.493)):
    for sc in ('NDC', 'LTS'):
        out.append(mk(vid, sc, f'{mdl}/B1_Scenario_Config.xlsx Electrical {sc} {tech} TotalAnnualMinCapacity={y}', gw,
                      unit='GW (minimum = maximum capacity)',
                      reason='rule E: exact in its year, straight line from 2024, held after'))
for sc in ('NDC', 'LTS'):
    out.append(mk('CR-T044', sc, f'CostaRica/CR_ENERGY/t1_confection/B1_Scenario_Config.xlsx Electrical {sc} STOELE TotalAnnualMinCapacity=2035', 0.015,
                  unit='GW (minimum = maximum capacity)',
                  reason='rule E: exact in its year, straight line from 2024, held after; battery technology STOELE added to the model (step 4)'))
with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=F, lineterminator='\n')
    w.writeheader()
    w.writerows(out)
print(len(out), 'rows ->', OUT)
