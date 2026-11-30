"""Step 1 (rule N1): the LTS description in the Scenarios sheet of each model's B1_Scenario_Config.xlsx said the LTS
was scaled to the 2050 sector levels of the National Decarbonization Plan; no input is scaled any more, so the
scaling clause is removed and the sentence names the start of the line (the NDC value of 2035). Only the
Description cell of the LTS row changes. Written under the shared Excel lock (fx_wb.py).
Usage: python -I fx_desc.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import fx_wb  # noqa: E402

OLD = ('LTS: equals NDC through 2035; after 2035 each measure runs on a straight line to its 2050 value in the '
       'higher-ambition scenario of this model, scaled to the 2050 sector levels of the National Decarbonization Plan.')
NEW = ('LTS: equals NDC through 2035; after 2035 each measure runs on a straight line from its NDC value of 2035 to '
       'its 2050 value in the higher-ambition scenario of this model.')
for name, spec in M.MODELS.items():
    p = M.ROOT / spec[0] / 'B1_Scenario_Config.xlsx'

    def fn(wb):
        ws = wb['Scenarios']
        h = [c.value for c in ws[1]]
        n = 0
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, h.index('Name') + 1).value == 'LTS':
                c = ws.cell(r, h.index('Description') + 1)
                if c.value != OLD:
                    raise SystemExit(f'{name}: unexpected description {c.value!r}')
                c.value = NEW
                n += 1
        return n
    print(name, fx_wb.edit_values(p, fn), 'cell')
