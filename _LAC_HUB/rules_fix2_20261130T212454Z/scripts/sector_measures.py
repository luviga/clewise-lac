"""Step 7.1: sector_measures_check.csv, the published sector measures loaded exactly and their compiled values in the
final data files (value id, model, scenario, year, quantity, published, compiled, difference). The Jamaica measure
JAM-T100 is an emission (label CO2eO of LU_CROP) and is read from the solved emissions.
Usage: python -I sector_measures.py <data root> <emissions.csv>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
from gates import gmpl  # noqa: E402

data, emf = Path(sys.argv[1]), sys.argv[2]
cache = {}


def d(path, scen):
    if (path, scen) not in cache:
        dims = gmpl.model_dims(str(M.ROOT / path / 'OSeMOSYS_Model.txt'))
        cache[(path, scen)] = gmpl.read_data(str(data / path / 'Executables' / f'{scen}_0' / f'{scen}_0.txt'), dims)
    return cache[(path, scen)]


def val(path, scen, par, *key):
    p = d(path, scen).params.get(par)
    reg = d(path, scen).sets['REGION'][0]
    if p is None:
        return None
    k = (reg,) + key
    if par in ('InputActivityRatio', 'OutputActivityRatio', 'EmissionActivityRatio') and len(k) == 4:
        k = k[:3] + ('1',) + k[3:]
    return p.get(k, p.default)


em = defaultdict(float)
for r in csv.DictReader(open(emf, encoding='utf-8')):
    em[(r['model'], r['scenario'], r['emission'], int(r['year']))] += float(r['value'])
rows = []


def add(vid, model, scen, year, quantity, published, compiled, unit):
    diff = '' if compiled is None or published is None else round(compiled - published, 6)
    rows.append([vid, model, scen, year, quantity, published, '' if compiled is None else round(compiled, 6), diff, unit])


RIPPU, RWASTE = 'DominicanRepublic/RD_IPPU', 'DominicanRepublic/RD_WASTE'
for f in ('E5IPPUREFR_AC_HFC32', 'E5IPPUREFR_AC_HFC125', 'E5IPPUREFR_AC_HFC134a', 'E5IPPUREFR_AC_HFC143a'):
    t = f.replace('E5IPPU', '')
    for sc in ('NDC', 'LTS'):
        for y in (2030, 2035, 2040, 2050):
            b = val(RIPPU, 'BAU', 'SpecifiedAnnualDemand', f, str(y))
            add('DR-SM-01', 'RD_IPPU', sc, y, f'{f} demand over BAU', 0.95,
                val(RIPPU, sc, 'SpecifiedAnnualDemand', f, str(y)) / b if b else None, 'share of BAU')
            bl = val(RIPPU, 'BAU', 'TotalTechnologyAnnualActivityLowerLimit', t, str(y))
            add('DR-SM-01', 'RD_IPPU', sc, y, f'{t} activity lower limit over BAU', 0.95,
                val(RIPPU, sc, 'TotalTechnologyAnnualActivityLowerLimit', t, str(y)) / bl if bl else None,
                'share of BAU')
for sc in ('NDC', 'LTS'):
    for y in (2035, 2040, 2050):
        tot = val(RWASTE, sc, 'SpecifiedAnnualDemand', 'E5TSWTSW', str(y))
        rec = val(RWASTE, sc, 'TotalTechnologyAnnualActivityLowerLimit', 'INORG_RCY_OS', str(y))
        add('DR-SM-02', 'RD_WASTE', sc, y, 'INORG_RCY_OS over E5TSWTSW', 0.07, rec / tot if tot else None,
            'share of municipal solid waste')
JAF = 'Jamaica/JAM_AFOLU'
for vid, sc, other, fuel, y, pub in (('JAM-T036', 'NDC', 'BAU', 'E5BOSDEN', 2035, 0.025277),
                                     ('JAM-T039', 'NDC', 'BAU', 'E5BOSMAN', 2030, 0.0022),
                                     ('JAM-T040', 'NDC', 'BAU', 'E5BOSMAN', 2035, 0.0032),
                                     ('JAM-T096', 'LTS', 'BAU', 'E5BOSMAN', 2050, 0.004),
                                     ('JAM-T097', 'LTS', 'NDC', 'E5BOSSEC', 2050, 0.00225)):
    a, b = val(JAF, sc, 'SpecifiedAnnualDemand', fuel, str(y)), val(JAF, other, 'SpecifiedAnnualDemand', fuel, str(y))
    add(vid, 'JAM_AFOLU', sc, y, f'{fuel} demand {sc} minus {other}', pub, None if a is None or b is None else a - b,
        'Mha')
t100 = em.get(('JAM_AFOLU', 'LTS', 'CO2eO', 2050), 0.0) - em.get(('JAM_AFOLU', 'BAU', 'CO2eO', 2050), 0.0)
add('JAM-T100', 'JAM_AFOLU', 'LTS', 2050, 'solved CO2eO LTS minus BAU (LU_CROP sequestration)', -0.027, t100,
    'Mt CO2e per year')
EIP = 'Ecuador/ECU_IPPU'
add('ECU-M201', 'ECU_IPPU', 'LTS', 2050, 'clinker per unit of cement (InputActivityRatio PROD_CEM CLK_PROD)', 0.6,
    val(EIP, 'LTS', 'InputActivityRatio', 'PROD_CEM', 'CLK_PROD', '2050'), 'fraction')
for vid, tech, pub, ref in (('ECU-M202', 'CERAMICS', 0.1, 'BAU 2021'), ('ECU-M203', 'LIME_PROD', 0.05, 'BAU 2050')):
    lab = None
    dd = d(EIP, 'LTS').params['EmissionActivityRatio']
    keys = [k for k in dd.values if k[1] == tech and k[-1] == '2050']
    if keys:
        k = keys[0]
        a = dd.values[k]
        bk = k[:-1] + (('2021',) if ref == 'BAU 2021' else ('2050',))
        b = d(EIP, 'BAU').params['EmissionActivityRatio'].values.get(bk)
        lab = k[2]
        add(vid, 'ECU_IPPU', 'LTS', 2050, f'cut of the {tech} emission factor ({lab}) against {ref}', pub,
            None if not b else 1 - a / b, 'fraction')
with open(M.JOB / 'sector_measures_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['value_id', 'model', 'scenario', 'year', 'quantity', 'published', 'compiled', 'difference', 'unit'])
    w.writerows(rows)
print(len(rows), 'rows')
for r in rows:
    if r[7] != '' and abs(r[7]) > 1e-3 * max(1.0, abs(r[5])):
        print('  differs:', r)
