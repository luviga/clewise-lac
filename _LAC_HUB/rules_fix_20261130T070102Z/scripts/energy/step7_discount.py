"""Step 7.3: official social discount rates (work/discount_search.csv).
  Dominican Republic: MEPyD, Precios sociales en Republica Dominicana 2022, p.5 Tabla 1: 8.1 percent a year
      (replaces 0.12 taken from a secondary table).
  Jamaica: no official rate is published (PIMS Guidelines 2016 and Handbook extract 2024 state none); the rule of
      decision (e), the mean of the other five rates, gives (0.0831 + 0.081 + 0.12 + 0.07 + 0.12) / 5 = 0.09482.
  Costa Rica (0.0831, MIDEPLAN Precios Sociales 2019 p.33) and Honduras (0.12, SEFIN DGIP guide 2015 p.51) are
      confirmed by the official documents; only their source changes (register rows, no value change).
The data-file default is read from B1_Default_Param.xlsx; the yaml discount_rate of the Dominican and Jamaican
runners discounts their output tables and takes the same value. Usage: py -I step7_discount.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from wb_edit import Book, REGISTER, RFIELDS

dry = '--dry-run' in sys.argv
STEP = '7.3 discount rates'
UNIT = 'fraction per year'
RATES = {'CostaRica': 0.0831, 'DominicanRepublic': 0.081, 'Ecuador': 0.12, 'Guatemala': 0.07, 'Honduras': 0.12}
jam = round(sum(RATES.values()) / len(RATES), 6)

b = Book('DominicanRepublic/RD_ENERGY', 'B1_Default_Param.xlsx')
b.set('Default_Values', {'Parameter': 'DiscountRate'}, 'Default_Value', 0.12, 0.081,
      dict(year='', parameter='DiscountRate', unit=UNIT, source_id='DOM-MEPYD-2022', page='p.5 Tabla 1',
           derivation='official social discount rate of the Ministry of Economy, Planning and Development: 8.1 percent '
                      'a year (TSD projection); replaces 0.12 of the MEPyD 2017 rate tabulated by a secondary source',
           step=STEP))
b.save(dry)
b = Book('Jamaica/JAM_ENERGY', 'B1_Default_Param.xlsx')
b.set('Default_Values', {'Parameter': 'DiscountRate'}, 'Default_Value', 0.10262, jam,
      dict(year='', parameter='DiscountRate', unit=UNIT, source_id='', page='',
           derivation='mean of the five other rates (0.0831, 0.081, 0.12, 0.07, 0.12)',
           assumption_sentence=f'ASSUMPTION: Jamaica\'s discount rate is {jam * 100:.3f} percent a year, the mean of '
           'the social discount rates of the five other countries; the Ministry of Finance public investment '
           'guidelines (2016) and handbook extract (2024) state no rate, so the regional mean stands for it',
           step=STEP))
b.save(dry)
if not dry:
    rows = []
    for model, src, page, text in (
            ('CostaRica/CR_ENERGY/t1_confection', 'CRI-MIDEPLAN-2019', 'PDF p.33',
             'MIDEPLAN Precios Sociales 2019: the social discount rate for Costa Rica is 8.31 percent; the official '
             'guide replaces the secondary source (value unchanged)'),
            ('Honduras/HON_ENERGY', 'HND-SEFIN-2015', 'PDF p.51',
             'SEFIN DGIP general methodology guide 2015: 12 percent a year set by the Government of Honduras; the '
             'official guide replaces the secondary source (value unchanged)')):
        v = RATES['CostaRica' if 'Costa' in model else 'Honduras']
        rows.append(dict(model=model, file='B1_Default_Param.xlsx', sheet='Default_Values', tech='',
                         parameter='DiscountRate', year='', before=v, after=v, unit=UNIT, source_id=src, page=page,
                         derivation=text, assumption_sentence='', range_low='', range_high='', step=STEP))
    with open(REGISTER, 'a', newline='', encoding='utf-8') as fh:
        csv.DictWriter(fh, fieldnames=RFIELDS, lineterminator='\n').writerows(rows)
    # yaml: output-table discount rate of the Dominican and Jamaican runners
    y = M.ROOT / 'config/execution/Config_MOMF_T1_AB.yaml'
    t = y.read_text(encoding='utf-8')
    for country, old, new in (('DominicanRepublic', 'discount_rate: 0.12', 'discount_rate: 0.081'),
                              ('Jamaica', 'discount_rate: 0.10262', f'discount_rate: {jam}')):
        i = t.index(f'  {country}:')
        j = t.index(old, i)
        t = t[:j] + new + t[j + len(old):]
    y.write_text(t, encoding='utf-8', newline='\n')
    print('yaml discount rates written; Jamaica', jam)
