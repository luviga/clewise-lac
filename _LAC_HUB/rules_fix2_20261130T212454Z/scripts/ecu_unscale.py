"""Step 5 (rule N1), Ecuador: every LTS cell the wave 1 scaling wrote (sectors_ecu job, scaling_cells.csv) returns to
the value the scenario held before the factor was applied (old_lts_value). ecu_scale.py computes
value = BAU + f(y) x (scenario value - BAU), so with every factor 1 the value is the scenario value itself; the bounds
of that script (no-limit markers, lower limit at most the demand it supplies) act only on the scaled value.
Before writing, every cell is checked to hold the wave 1 new_value (else it is listed and left). One workbook
operation per model, under the shared Excel lock, through ao_safe_save (dr_wb2.edit_values).
Usage: python -I ecu_unscale.py <model> [--dry]
Writes work/ecu_unscaled_<model>.csv (sheet, cell, parameter, key, year, head, new, factor at head, note)."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_wb2  # noqa: E402
import csv
import sys

name = sys.argv[1]
dry = '--dry' in sys.argv
wbpath = M.ROOT / 'Ecuador' / name / 'B1_Scenario_Config.xlsx'
src = M.ROOT / '_LAC_HUB' / 'sectors_ecu_20261129T231046Z' / 'scaling_cells.csv'
cells = [r for r in csv.DictReader(open(src, encoding='utf-8')) if r['model'] == name]
FACTOR = {r['model']: r['factor'] for r in csv.DictReader(open(M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_ecu.csv',
                                                                 encoding='utf-8')) if r['scenario'] == 'LTS'} \
    if (M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_ecu.csv').exists() else {}
log = []


def fn(wb):
    for r in cells:
        ws = wb[r['sheet']]
        c = ws[r['cell']]
        new_v, old_v = float(r['new_value']), float(r['old_lts_value'])
        note = ''
        if not isinstance(c.value, (int, float)) or abs(c.value - new_v) > 1e-6 * max(1.0, abs(new_v)):
            note = f'cell holds {c.value!r}, not the wave 1 value {new_v}: left'
        elif not dry:
            c.value = old_v
        log.append([name, r['sheet'], r['cell'], r['parameter'], r['key'], r['year'], new_v, old_v,
                    FACTOR.get(name, r['factor']), r['factor'], note])


if dry:
    from openpyxl import load_workbook
    fn(load_workbook(wbpath))
else:
    dr_wb2.edit_values(wbpath, fn)
(M.JOB / 'work').mkdir(exist_ok=True)
with open(M.JOB / 'work' / f'ecu_unscaled_{name}.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'sheet', 'cell', 'parameter', 'key', 'year', 'head', 'new', 'factor_2050_at_head',
                'factor_of_year_at_head', 'note'])
    w.writerows(log)
print(name, len(log), 'cells', sum(1 for x in log if x[-1]), 'left', '(dry)' if dry else '')
