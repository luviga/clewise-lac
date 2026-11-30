"""Step 2: rule E on the Tech_Adoption rows of Costa Rica and Honduras (B1_Scenario_Config.xlsx).

Honduras: a v_2035 column (the runner reads the milestone columns named in the configuration); every existing row
takes 'interp' in it (the runner interpolates the year, as before), then the published 2035 values are written in
it. NDC: HON-T026 (0.03, 2030) and HON-T027 (0.075, 2035) on the nine electric classes, HON-T028 (0.2, 2035) on
TRAUTHG, HON-T029 (0.15, 2035) on TRYTKHD and TRYLFHD, held after their year (v_2040 and v_2050). LTS equals NDC
through 2035; after 2035 rule E part 3: the electric classes follow the SEN electromobility strategy (ENME 2023:
15 percent of the national fleet electric in 2050), on a straight line from 0.075 in 2035 (0.1 in 2040, 0.15 in
2050); TRAUTHG, TRYTKHD and TRYLFHD have one published value each and no long-term value, so they are held flat
(rule E part 4).
Costa Rica: LTS after 2035 takes CR-T086 (0.95 in 2050, light vehicles: TRNSEDELE, TRNSUVELE, TRNMOTELE, TRNTAXELE)
and CR-T083 (0.85 in 2050, public transport: TRNBUSELE, TRNMICELE); CR-T084 and CR-T085 (dated 2035) leave
v_2050 (rule E part 5); passenger rail keeps the NDC path (CR-T013, 0.5 held).
Every row written is Min/Max already (checked). Usage: py -I step2_tech_adoption.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '2 rule E on Tech_Adoption'
UNIT = 'share of the class output, compiled to activity and capacity limits'
SHARE_A = ('ASSUMPTION: within one vehicle class, electric (or hybrid) and other vehicles run the same distance a '
           'year, so the published fleet share equals the share of the class output (passenger-km or tonne-km); a '
           'share stated for a group of classes is the same in every class of the group.')

# ------------------------------------------------------------------------------------------------ Honduras
hb = Book('Honduras/HON_ENERGY', 'B1_Scenario_Config.xlsx')
S = 'Tech_Adoption'
hb.add_column(S, 'v_2035', 'interp', dict(unit=UNIT, step=STEP, derivation='milestone column of 2035 read by the '
              'runner from milestone_years and milestone_column of the configuration; interp: the year is '
              'interpolated as before the column existed'))
ELE = ['TRAUTELE', 'TRTAXELE', 'TRMOTELE', 'TRSUVELE', 'TRBPUELE', 'TRBTURELE', 'TRMBSELE', 'TRYTKELE', 'TRYLFELE']


def check_minmax(book, sc, ts):
    rows = book.find(S, {'Scenario': sc, 'Tech_Set': ts})
    ws = book.wb[S]
    h = book._hdr(ws)
    v = ws.cell(row=rows[0], column=h['Restriction_Type']).value
    if v != 'Min/Max':
        raise SystemExit(f'{book.rel} {sc} {ts}: Restriction_Type {v}')


def reg(vid, page, deriv, ass=SHARE_A, src='HON-01'):
    return dict(unit=UNIT, source_id=src, page=page, derivation=f'{vid}: {deriv}', assumption_sentence=ass, step=STEP)


for sc in ('NDC', 'LTS'):
    for ts in ELE:
        check_minmax(hb, sc, ts)
        hb.set(S, {'Scenario': sc, 'Tech_Set': ts}, 'v_2035', 'interp', 0.075,
               reg('HON-T027', 'p.27', 'published 2035 fleet share written in the column of its own year (rule E part 1)'
                   + ('' if sc == 'NDC' else '; LTS equals NDC through 2035')))
    check_minmax(hb, sc, 'TRAUTHG')
    hb.set(S, {'Scenario': sc, 'Tech_Set': 'TRAUTHG'}, 'v_2035', 'interp', 0.2,
           reg('HON-T028', 'p.27', 'published 2035 hybrid share of light vehicles in the column of its own year'))
    for ts in ('TRYTKHD', 'TRYLFHD'):
        check_minmax(hb, sc, ts)
        hb.set(S, {'Scenario': sc, 'Tech_Set': ts}, 'v_2035', 'interp', 0.15,
               reg('HON-T029', 'p.27', 'published 2035 hybrid share of freight vehicles in the column of its own year'))
P3 = ('rule E part 3: the national electromobility strategy of the Secretaria de Energia (ENME 2023, PDF p.24 and '
      'annex p.38) sets electric vehicles at 15 percent of the national fleet in 2050; LTS is exact on it, on a '
      'straight line from the NDC 2035 value (HON-T027, 0.075): {v} in {y}')
for ts in ELE:
    hb.set(S, {'Scenario': 'LTS', 'Tech_Set': ts}, 'v_2040', 0.075, 0.1,
           reg('HON-LTS-ENME-2050', 'PDF p.24', P3.format(v=0.1, y=2040), src='HON-ENME'))
    hb.set(S, {'Scenario': 'LTS', 'Tech_Set': ts}, 'v_2050', 0.075, 0.15,
           reg('HON-LTS-ENME-2050', 'PDF p.24', P3.format(v=0.15, y=2050), src='HON-ENME'))
hb.save(dry)

# ------------------------------------------------------------------------------------------------ Costa Rica
cb = Book('CostaRica/CR_ENERGY/t1_confection', 'B1_Scenario_Config.xlsx')
for ts in ('TRNSEDELE', 'TRNSUVELE', 'TRNMOTELE', 'TRNTAXELE'):
    check_minmax(cb, 'LTS', ts)
    cb.set(S, {'Scenario': 'LTS', 'Tech_Set': ts}, 'v_2050', 0.3, 0.95,
           reg('CR-T086', 'p.46', 'long-term document value dated after 2035 (rule E part 3): 95 percent of the '
               'light vehicle fleet zero emission in 2050, read as electric (hydrogen is out of every model); '
               'straight line from the NDC 2035 value; replaces CR-T085 (dated 2035, rule E part 5)', src='CR-02'))
for ts in ('TRNBUSELE', 'TRNMICELE'):
    check_minmax(cb, 'LTS', ts)
    cb.set(S, {'Scenario': 'LTS', 'Tech_Set': ts}, 'v_2050', 0.1, 0.85,
           reg('CR-T083', 'p.41', 'long-term document value dated after 2035 (rule E part 3): 85 percent of the '
               'public transport fleet zero emission in 2050, read as electric; straight line from the NDC 2035 '
               'value (CR-T015, 0.1)', src='CR-02'))
check_minmax(cb, 'LTS', 'TRNPASRAIELE')
cb.set(S, {'Scenario': 'LTS', 'Tech_Set': 'TRNPASRAIELE'}, 'v_2050', 1, 0.5,
       reg('CR-T013', 'p.39', 'CR-T084 (100 percent electric rail, dated 2035) is overruled by the NDC (rule E part 5); '
           'the long-term document gives no rail value after 2035, so LTS keeps the NDC path',
           'ASSUMPTION (rule E part 4): the lever has one published NDC value (CR-T013, 0.5 in 2030), so it is held '
           'flat to 2050; ' + SHARE_A, src='CR-01'))
cb.save(dry)
