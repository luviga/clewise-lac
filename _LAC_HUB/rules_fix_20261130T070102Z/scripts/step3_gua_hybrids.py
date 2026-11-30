"""Step 3 (D1), Guatemala hybrid cars: LTS alone holds Electrical rows for TRAUTHG and TRAUTPHG (activity lower and
upper limits from 2025 near 0.22 PJ) and zero-share Tech_Adoption rows for them; NDC holds neither, so the two
classes differed before 2036. Now:
  - the LTS Tech_Adoption rows of TRAUTHG and TRAUTPHG are removed (NDC has none; the zero share forced the classes to
    0 before the Electrical rows overwrote them);
  - the lower limit rows (built in) keep the compiled values through 2035 (Exact_Years 'intact', y_ini 2035) and run
    on a straight line to their own 2050 value (Milestone 2050, 0.22 PJ): the runner's Interpolate rule on intact years;
  - the upper limit rows (written by the row) hold the no-limit value through 2035, as NDC, and run on a straight line
    to their own 2050 value (0.22 PJ x 1.02).
Usage: py -I step3_gua_hybrids.py [--dry-run]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '3 LTS equals NDC through 2035 (D1)'
bk = Book('Guatemala/GUA_ENERGY', 'B1_Scenario_Config.xlsx')
cells = []
n = bk.delete_rows('Tech_Adoption', lambda d: d.get('Scenario') == 'LTS' and d.get('Tech_Set') in ('TRAUTHG', 'TRAUTPHG'),
                   dict(step=STEP, derivation='LTS-only zero-share row removed: NDC holds no row for the class, so LTS '
                                             'follows the same compiled values through 2035'))
print('Tech_Adoption rows removed:', n)
YEARS = list(range(2018, 2036))
NOLIM_ROW = 98038.23529411765   # the no-limit value of the row: 98038.235 x 1.02 (security multiplier) = 99999
for tech in ('TRAUTHG', 'TRAUTPHG'):
    for par, built in (('TotalTechnologyAnnualActivityLowerLimit', 'YES'), ('TotalTechnologyAnnualActivityUpperLimit', 'NO')):
        keys = {'Scenario': 'LTS', 'Parameter': par, 'Tech_Set': tech}
        ws = bk.wb['Electrical']
        h = bk._hdr(ws)
        r = bk.find('Electrical', keys)[0]
        cur = {c: ws.cell(r, h[c]).value for c in ('Exact_Years', 'Exact_Values', 'y_ini', 'Method')}
        if built == 'YES':
            new = {'Exact_Years': 'intact', 'Exact_Values': 'intact', 'y_ini': 2035, 'Method': 'Overwrite ; Interpolate'}
            der = ('lower limit kept as compiled through 2035 (as NDC) and a straight line to the row 2050 value '
                   '(0.22 PJ): runner rule Interpolate on intact years from y_ini 2035')
        else:
            new = {'Exact_Years': ' ; '.join(str(y) for y in YEARS), 'Exact_Values': ' ; '.join([str(NOLIM_ROW)] * len(YEARS)),
                   'y_ini': 2036}
            der = ('upper limit open through 2035 (no-limit value 99999 after the 1.02 security multiplier, as NDC); '
                   'from 2036 a straight line to the row 2050 value (0.22 PJ x 1.02)')
        for c, v in new.items():
            if str(cur[c]) == str(v):
                continue
            bk.set('Electrical', keys, c, cur[c], v, dict(parameter=par, step=STEP, derivation=der))
            cells.append(dict(model='GUA_ENERGY', sheet='Electrical', row=r, column=c, tech=tech, before=cur[c], after=v))
print(len(bk.log), 'register rows')
bk.save(dry)
if not dry:
    with open(M.JOB / 'lts_ndc_cells.csv', 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['model', 'sheet', 'row', 'column', 'tech', 'before', 'after'], lineterminator='\n')
        if fh.tell() == 0:
            w.writeheader()
        w.writerows(cells)
