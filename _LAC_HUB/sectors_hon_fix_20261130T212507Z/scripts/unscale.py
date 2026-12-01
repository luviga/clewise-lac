"""Step 1 of the fix (rule N1): every scaling factor back to 1. For every cell of scaling_cells_head.csv (the cells the
scaling of the original job wrote, NDC rows 2025 to 2050 and LTS rows 2025 to 2035), the value is recomputed with the
scaling formula of hon_scale.py at factor 1 on the compiled tables the original job kept before any factor was
applied (the unscaled NDC tables and the BAU tables), and written back rounded to the 4 decimals the runners use.
At factor 1 the formula BAU + f x (NDC - BAU) gives the model's own NDC value; the HON_WASTE split of mixed collected
waste between LANDFILL and NO_CONTR_OD is rebuilt from the model's own share by the same function at factor 1.
Each recomputed value is compared with the old_ndc_value column of scaling_cells_head.csv (the value the model held
before any factor). Where the two differ by one step of the 4-decimal rounding (a share times its total recomputed and
rounded again), the value the model held is written; a larger difference stops the script before saving.
Writes unscaled_cells.csv (model, workbook, sheet, cell, scenario, parameter, key, year, value at the head, value now,
factor at the head, model value before any factor, check).
Usage: python -I unscale.py <folder of the kept unscaled tables> [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

import openpyxl

import hon_lib as L
import hon_scale as SC
import hon_xl

KEEP = Path(sys.argv[1])
DRY = '--dry' in sys.argv
GROUPS = {'HON_AFOLU': ('agriculture', 'land'), 'HON_IPPU': ('ippu',), 'HON_WASTE': ('waste',)}
rows = list(csv.DictReader(open(M.JOB / 'scaling_cells_head.csv', encoding='utf-8')))
out, bad = [], []
for m in L.MODELS:
    mine = [r for r in rows if r['model'] == m]
    if not mine:
        continue
    bau = L.read_folder(L.mdir(M.ROOT, m) / 'B1_Output_Params' / 'BAU')
    pol = L.read_folder(KEEP / f'scale_{m}_NDC' / 'unscaled_params')
    ch, notes = SC.scaled_values(m, bau, pol, {g: (1.0, 1.0) for g in GROUPS[m]}, SC.measure_keys(m))
    by_text = {(k[0], L.key_text(k), L.year_of(k)): k for k in pol}
    f = L.mdir(M.ROOT, m) / 'B1_Scenario_Config.xlsx'
    wb = openpyxl.load_workbook(f)
    for r in mine:
        k = by_text[(r['parameter'], r['key'], int(r['year']))]
        v1 = ch.get(k, pol[k])
        now = round(v1, 4)
        own = float(r['old_ndc_value'])
        c = wb[r['sheet']][r['cell']]
        head = c.value
        ok = abs(now - round(own, 4)) < 5e-9
        chk = 'equal to the model value'
        if not ok and abs(now - round(own, 4)) < 1.5e-4:
            # 4-decimal rounding of a recomputed share times its total (HON_WASTE LANDFILL, NO_CONTR_OD): the value
            # the model held before any factor is kept
            chk, now, ok = ('model value kept: the factor 1 recomputation differs by the 4-decimal rounding',
                            round(own, 4), True)
        elif not ok:
            chk = 'differs from the model value'
        if not isinstance(head, (int, float)) or abs(float(head) - float(r['new_value'])) > 5e-9:
            chk += '; head cell differs from scaling_cells_head'
            bad.append(r)
        if not ok:
            bad.append(r)
        out.append([m, r['workbook'], r['sheet'], r['cell'], r['scenario'], r['parameter'], r['key'], r['year'], head,
                    now, r['factor'], own, chk + ('; ' + notes[k] if k in notes else '')])
        c.value = now
    print(m, 'cells', len(mine), 'notes at factor 1', len(notes))
    if not DRY and not bad:
        hon_xl.save(wb, f)
L.write_csv(M.JOB / 'unscaled_cells.csv', ['model', 'workbook', 'sheet', 'cell', 'scenario', 'parameter', 'key', 'year',
                                           'value_head', 'value_now', 'factor_head', 'model_value_before_factor',
                                           'check'], out)
print('cells', len(out), 'disagreeing', len(bad))
for r in bad[:20]:
    print('  ', r)
