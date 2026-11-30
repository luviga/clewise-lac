"""Step 6.1: Costa Rica NDC and LTS Electrical rows of PWRGEO, PWRSPVTRN, PWRWNONS and PWRFOI (maximum capacity and
activity lower limit) take the BAU row's values in the history years (2021 to 2024): history is identical in every
scenario. The rows hold one ';' list of values per row (Exact_Values, years in Exact_Years); only the history entries
change. Usage: py -I step6_cr_history.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
HIST_END = 2024
b = Book('CostaRica/CR_ENERGY/t1_confection', 'B1_Scenario_Config.xlsx')
S = 'Electrical'
ws = b.wb[S]
h = b._hdr(ws)


def cell(sc, par, tech):
    rows = b.find(S, {'Scenario': sc, 'Parameter': par, 'Tech_Set': tech})
    if len(rows) != 1:
        raise SystemExit(f'{sc} {par} {tech}: {len(rows)} rows')
    return rows[0]


for tech in ('PWRGEO', 'PWRSPVTRN', 'PWRWNONS', 'PWRFOI'):
    for par in ('TotalAnnualMaxCapacity', 'TotalTechnologyAnnualActivityLowerLimit'):
        rb = cell('BAU', par, tech)
        years_b = [int(float(x)) for x in str(ws.cell(row=rb, column=h['Exact_Years']).value).split(';')]
        vals_b = [x.strip() for x in str(ws.cell(row=rb, column=h['Exact_Values']).value).split(';')]
        for sc in ('NDC', 'LTS'):
            r = cell(sc, par, tech)
            years = [int(float(x)) for x in str(ws.cell(row=r, column=h['Exact_Years']).value).split(';')]
            old = str(ws.cell(row=r, column=h['Exact_Values']).value)
            vals = [x.strip() for x in old.split(';')]
            if years != years_b:
                raise SystemExit(f'{sc} {par} {tech}: years differ from BAU')
            new_vals = [vals_b[i] if y <= HIST_END else vals[i] for i, y in enumerate(years)]
            new = ' ; '.join(new_vals)
            for i, y in enumerate(years):
                if y <= HIST_END and vals[i] != vals_b[i]:
                    b.log.append(dict(model=b.model, file=b.rel, sheet=S, tech=f'{sc}|{tech}', parameter=par, year=y,
                                      before=vals[i], after=vals_b[i], unit='GW' if 'Capacity' in par else 'PJ',
                                      source_id='', page='', derivation='BAU history value of the same plant '
                                      '(history is identical in every scenario; decision f)', assumption_sentence='',
                                      range_low='', range_high='', step='6.1 Costa Rica history rows'))
            if new != old:
                b.set(S, {'Scenario': sc, 'Parameter': par, 'Tech_Set': tech}, 'Exact_Values', old, new,
                      dict(year='Exact_Values', parameter='', step='6.1 Costa Rica history rows',
                           derivation='the ; list with the BAU history entries (per-year rows above)'))
b.save(dry)
