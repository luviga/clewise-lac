"""Steps 5 and 6: scale the NDC measures of a Dominican sector model (rule 1c) and build LTS after 2035 (rule 4).

Rule 1c: for every year cell after the last history year of an NDC row of B1_Scenario_Config.xlsx whose value differs
from BAU, NDC value = BAU value + f x (original NDC value - BAU value). The original NDC value is the model's own
value before this job scaled it (recorded once in work/ndc_original_<model>.csv). The BAU value is the compiled BAU
value of the same parameter, technology, fuel or emission and year (B1_Output_Params/BAU). One factor per model and
target year: with one target year the factor applies to every year after the last history year.
An Exact_Multiplier row holds a multiplier of the compiled value, so its BAU value is 1.
Physical bounds: no negative demand, activity, capacity or cost; a share parameter stays in [0, 1].
Cells where BAU holds no limit (a value at or above 99999, or no value for an upper limit) are kept, as no
straight line exists between a limit and no limit. With --orig-base=<workbook as it was before this job> the original
values include formula cells (their stored results), and a formula cell of a scaled row after the last history year is
written as a number (its scaled value, or its original value where it does not differ from BAU), so no formula follows
a scaled cell (RD_AFOLU; RD_IPPU and RD_WASTE have no formula cells).
Cost rows (CapitalCost, VariableCost, FixedCost) are never scaled: rule 6 sets them.
Rows listed in work/measure_rows_<model>.csv (published measures loaded first, rule 1a) are not scaled. In RD_AFOLU
only the AFOLU sector rows are scaled (AFOLU_ITEM); its energy, transport, waste and IPPU rows keep their NDC values.

Rule 4 (--lts): LTS rows equal the NDC rows through 2035; after 2035 the NDC minus BAU difference of each cell
continues on the straight line of its 2030 to 2035 change: LTS(y) = BAU(y) + d(2035) + (y - 2035) x (d(2035) - d(2030)) / 5,
with d = NDC - BAU and the same physical bounds.

Usage: python -I dr_scale.py <model> <f> [--lts] [--dry]
Writes scaling_cells.csv rows (replacing the rows of this model) and work/scaled_<model>.csv."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import dr_wb2 as dr_wb  # noqa: E402  (LAC_RULES_FIX2: lock owner name)
import csv
import re
import sys
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

name, f = sys.argv[1], float(sys.argv[2])
lts_mode, dry = '--lts' in sys.argv, '--dry' in sys.argv
mdir = M.ROOT / M.MODELS[name][0]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
NOLIM = 99999
UPPER = ('TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity', 'TotalAnnualMaxCapacityInvestment',
         'TotalTechnologyModelPeriodActivityUpperLimit')
SHARE = ('CapacityFactor', 'AvailabilityFactor')
# RD_AFOLU: the factor acts on the AFOLU sector rows only (land use, crops, livestock and their trade and demand)
AFOLU_ITEM = re.compile(r'^(LU_|CAM|AG_|AGR_|GA_|IMP|T5\w*(AGR|GAN)|E5AGR|E5CAM|E3_)')
orig_f = M.JOB / 'work' / f'ndc_original_{name}.csv'
meas_f = M.JOB / 'work' / f'measure_rows_{name}.csv'
measures = set()
if meas_f.exists():
    with open(meas_f, encoding='utf-8') as fh:
        measures = {(r['sheet'], r['parameter'], r['set'], r['set2']) for r in csv.DictReader(fh)}

bau_cache = {}


def bau_table(par):
    if par not in bau_cache:
        p = mdir / 'B1_Output_Params' / 'BAU' / f'{par}.csv'
        t = {}
        if p.exists():
            for k, v in L.keyed(p).items():
                t[(L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION'), L.year_of(k))] = L.num(v)
        bau_cache[par] = t
    return bau_cache[par]


def bau_value(par, set_index, item, item2, year):
    t = bau_table(par)
    if set_index == 't':
        key = (item, '', item2 or '', year)
    elif set_index == 'f':
        key = ('', item, '', year)
    else:
        key = ('', '', item, year)
    if key in t:
        return t[key]
    for k, v in t.items():          # an emission activity ratio row keyed by technology and emission only
        if set_index == 't' and k[0] == item and k[3] == year and (not item2 or k[2] == item2):
            return v
    return None


def sheet_rows(ws):
    h = [c.value for c in ws[1]]
    if 'Scenario' not in h or 'Parameter' not in h or 'Method' not in h or ws.title.endswith('_old'):
        return None
    col = {c: h.index(c) for c in h if isinstance(c, str)}
    years = {int(v): i for i, v in enumerate(h) if isinstance(v, int) or (isinstance(v, str) and v.isdigit())}
    setc = 'Set' if 'Set' in col else ('Tech_Set' if 'Tech_Set' in col else None)
    out = []
    for r in range(2, ws.max_row + 1):
        sc = ws.cell(r, col['Scenario'] + 1).value
        if sc is None:
            continue
        meth = str(ws.cell(r, col['Method'] + 1).value or '')
        if 'Exact' not in meth:
            continue
        si = str(ws.cell(r, col['Set_Index'] + 1).value) if 'Set_Index' in col else 't'
        key = (ws.title, str(ws.cell(r, col['Parameter'] + 1).value), str(ws.cell(r, col[setc] + 1).value),
               str(ws.cell(r, col['Set2'] + 1).value) if 'Set2' in col and ws.cell(r, col['Set2'] + 1).value else '')
        out.append((r, sc, si, key, meth))
    return out, years


def bounded(par, v):
    if par in SHARE:
        return min(1.0, max(0.0, v))
    if par == 'EmissionActivityRatio':
        return v
    return max(0.0, v)


wb0 = load_workbook(wbpath)
base_wb = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--orig-base=')]
if base_wb:
    # Original NDC values of every cell, formula cells included (their stored results), from the workbook as it was
    # before this job (rows labelled NDCcond there); a formula cell of a scaled row is then written as a number.
    wbb = load_workbook(base_wb[0], data_only=True)
    with open(orig_f, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['sheet', 'parameter', 'set', 'set2', 'set_index', 'method', 'year', 'value', 'cell'])
        seen = set()
        for ws in wbb.worksheets:
            sr = sheet_rows(ws)
            if not sr:
                continue
            rows, years = sr
            for r, sc, si, key, meth in rows:
                if sc != 'NDCcond' or key in seen:
                    continue
                seen.add(key)
                for y, ci in years.items():
                    v = ws.cell(r, ci + 1).value
                    if isinstance(v, (int, float)):
                        w.writerow([*key, si, meth, y, repr(float(v)), f'{get_column_letter(ci + 1)}{r} (base)'])
elif not orig_f.exists():
    with open(orig_f, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['sheet', 'parameter', 'set', 'set2', 'set_index', 'method', 'year', 'value', 'cell'])
        for ws in wb0.worksheets:
            sr = sheet_rows(ws)
            if not sr:
                continue
            rows, years = sr
            for r, sc, si, key, meth in rows:
                if sc != 'NDC':
                    continue
                for y, ci in years.items():
                    v = ws.cell(r, ci + 1).value
                    if isinstance(v, (int, float)):
                        w.writerow([*key, si, meth, y, repr(float(v)), f'{get_column_letter(ci + 1)}{r}'])
orig = {}
with open(orig_f, encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        orig[(r['sheet'], r['parameter'], r['set'], r['set2'], int(r['year']))] = (float(r['value']), r['set_index'], r['method'])

hist_end = M.HIST_END if hasattr(M, 'HIST_END') else 2024
log = []


def target_value(key, si, y):
    """NDC value at factor f, or None to keep the cell."""
    o = orig.get(key + (y,))
    if o is None:
        return None
    ov = o[0]
    if y <= hist_end:
        return None
    # an Exact_Multiplier row holds a multiplier of the compiled value: its BAU value is 1
    b = 1.0 if 'Multiplier' in o[2] else bau_value(key[1], si, key[2], key[3], y)
    if b is None:
        if key[1] in UPPER:
            return None
        b = 0.0
    if b >= NOLIM:
        return None
    if L.same(ov, b, rel=1e-4, ab=6e-5):   # equal within the 4-decimal rounding of the runners
        return None
    return b, ov, bounded(key[1], b + f * (ov - b))


def fn(wb):
    for ws in wb.worksheets:
        sr = sheet_rows(ws)
        if not sr:
            continue
        rows, years = sr
        for r, sc, si, key, meth in rows:
            if key in measures or sc not in (('LTS',) if lts_mode else ('NDC', 'LTS')):
                continue
            if key[1] in ('CapitalCost', 'VariableCost', 'FixedCost'):
                continue   # costs follow rule 6 (the same cost in every scenario), never the factor
            if name == 'RD_AFOLU' and not AFOLU_ITEM.match(key[2]):
                continue   # rows of the energy, transport, waste and IPPU parts of RD_AFOLU keep their NDC values
            for y, ci in years.items():
                cell = ws.cell(r, ci + 1)
                if isinstance(cell.value, str) and cell.value.startswith('='):
                    if lts_mode or y <= hist_end:
                        continue
                    if target_value(key, si, y) is None:
                        o = orig.get(key + (y,))
                        if o is not None:
                            # a formula of a scaled row would follow the scaled cells it refers to: it is written
                            # as its original value (it does not differ from BAU, so rule 1c keeps it)
                            log.append([wbpath.name, ws.title, cell.coordinate, sc, key[1], key[2], key[3], y, '',
                                        o[0], f, o[0], 'formula written as its original value'])
                            cell.value = o[0]
                        continue
                if lts_mode:
                    if y <= 2035:
                        continue
                    a35, a30 = target_value(key, si, 2035), target_value(key, si, 2030)
                    if a35 is None and a30 is None:
                        continue
                    b = 1.0 if 'Multiplier' in meth else bau_value(key[1], si, key[2], key[3], y)
                    if b is None or b >= NOLIM:
                        continue
                    d35 = (a35[2] - a35[0]) if a35 else 0.0
                    d30 = (a30[2] - a30[0]) if a30 else 0.0
                    new = bounded(key[1], b + d35 + (y - 2035) * (d35 - d30) / 5.0)
                    ty = target_value(key, si, y)    # the NDC value of the year, which LTS held before
                    log.append([wbpath.name, ws.title, cell.coordinate, sc, key[1], key[2], key[3], y, b,
                                round(ty[2], 10) if ty else '', f, round(new, 10), 'rule 4 continuation after 2035'])
                    cell.value = new
                    continue
                t = target_value(key, si, y)
                if t is None:
                    continue
                b, ov, new = t
                log.append([wbpath.name, ws.title, cell.coordinate, sc, key[1], key[2], key[3], y, b, ov, f,
                            round(new, 10), 'rule 1c'])
                cell.value = new
    if lts_mode:
        cap_lower(wb)


def cap_lower(wb):
    """After the continuation an activity lower limit may pass its upper limit (each continues on its own line, and the
    runners round to 4 decimals): the LTS lower limit is set to its upper limit, rounded down to 4 decimals."""
    import math
    cells = {}
    for ws in wb.worksheets:
        sr = sheet_rows(ws)
        if not sr:
            continue
        rows, years = sr
        for r, sc, si, key, meth in rows:
            if sc == 'LTS' and 'Multiplier' not in meth:
                for y, ci in years.items():
                    if y > 2035:
                        cells[(key[1], key[2], y)] = ws.cell(r, ci + 1)
    for (par, item, y), lo in cells.items():
        if par != 'TotalTechnologyAnnualActivityLowerLimit':
            continue
        up = cells.get(('TotalTechnologyAnnualActivityUpperLimit', item, y))
        if up is None or not isinstance(lo.value, (int, float)) or not isinstance(up.value, (int, float)):
            continue
        if round(lo.value, 4) > round(up.value, 4):
            new = math.floor(up.value * 1e4) / 1e4
            log.append([wbpath.name, lo.parent.title, lo.coordinate, 'LTS', par, item, '', y, '', lo.value, '', new,
                        'LTS lower limit capped at the upper limit'])
            lo.value = new


if dry:
    fn(wb0)
else:
    dr_wb.edit_values(wbpath, fn)
out = M.JOB / 'work' / f'scaled_{name}{"_lts" if lts_mode else ""}.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['workbook', 'sheet', 'cell', 'scenario', 'parameter', 'set', 'set2', 'year', 'BAU_value',
                'old_NDC_value', 'factor', 'new_value', 'rule'])
    w.writerows(log)
print(len(log), 'cells', '(dry)' if dry else '')
