"""Step 6 (rule N2): LTS never emits more than NDC after lts_equals_ndc_until in a sector model.

Mode values (6.3): in B1_Scenario_Config.xlsx, every LTS cell of a year after lts_equals_ndc_until that lies closer to
the BAU value of that year than the NDC value does takes the NDC value of that year. BAU value: the BAU row of the
workbook with the same key when there is one, else the compiled BAU table (B1_Output_Params/BAU); an Exact_Multiplier
row has BAU 1. A row key is the sheet, the parameter and every set column (Tech_Set, Set, Set2, Emission_Set,
Fuel_Set, Set_Index). Groups that must balance move together: when one cell of a group takes the NDC value in a year,
every cell of the group takes the NDC value of that year. Groups: the rows of one technology across the activity and
capacity limits (lower and upper); in RD_WASTE the solid waste routes (municipal solid waste and every route flow
rebuilt from it); in RD_IPPU each refrigerant's demand with the activity limits of the technology that supplies it.
Mode equal (6.4, --equal): every LTS cell of a year after lts_equals_ndc_until takes the NDC value of that year (for
an LTS row with no NDC row, the value the NDC compile holds for the key, 0 when it holds none).
One workbook operation under the shared Excel lock (dr_wb2.edit_values). Usage:
    python -I step6_lts.py <model> [--equal [--items=A,B,...] [--tag=name]] [--dry]
With --items, equal mode acts only on rows whose sets include one of the items (step 5.5: a chain whose separately
continued LTS lines no longer balance takes the NDC values after lts_equals_ndc_until).
Writes work/step6_<model>.csv (sheet, cell, parameter, key, year, LTS before, NDC, BAU, after, reason)."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import dr_wb2  # noqa: E402
import csv
import sys
from collections import defaultdict

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402

name = sys.argv[1]
equal_mode, dry = '--equal' in sys.argv, '--dry' in sys.argv
ITEMS = set(next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--items=')), []))
TAG = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--tag=')), '')
PATHS = {'RD_AFOLU': 'DominicanRepublic/RD_AFOLU', 'RD_IPPU': 'DominicanRepublic/RD_IPPU',
         'RD_WASTE': 'DominicanRepublic/RD_WASTE', 'ECU_AGR': 'Ecuador/ECU_AGR', 'ECU_IPPU': 'Ecuador/ECU_IPPU',
         'ECU_USCUSS': 'Ecuador/ECU_USCUSS', 'ECU_WASTE': 'Ecuador/ECU_WASTE', 'JAM_AFOLU': 'Jamaica/JAM_AFOLU',
         'JAM_WASTE': 'Jamaica/JAM_WASTE'}
mdir = M.ROOT / PATHS[name]
wbpath = mdir / 'B1_Scenario_Config.xlsx'
UNTIL = int(float(LT.controller('lts_equals_ndc_until', '1')))
BAU, NDC, LTS = LT.scenario('base'), LT.scenario('ndc'), LT.scenario('lts')
SETCOLS = ('Tech_Set', 'Set', 'Set2', 'Emission_Set', 'Fuel_Set', 'Set_Index')
LIMITS = ('TotalTechnologyAnnualActivityLowerLimit', 'TotalTechnologyAnnualActivityUpperLimit',
          'TotalAnnualMaxCapacity', 'TotalAnnualMinCapacity')
BALANCE = ('OutputActivityRatio', 'InputActivityRatio', 'SpecifiedAnnualDemand', 'AccumulatedAnnualDemand')  # with --items
WASTE_ROUTES = {'E5TSWTSW', 'INORG_RCY_OS', 'INORG_DCOLL', 'INORG_SS', 'OSS_INORG', 'NO_SS', 'NO_OSS_BLEND',
                'BLEND_NO_DCOLL', 'NO_OSS_NO_COLL', 'BLEND_NO_COLL', 'LANDFILL', 'NO_CONTR_OD', 'OPEN_BURN', 'SIT_CLAN'}
bau_cache = {}


def compiled_bau(par, item, item2, y, scen=None):
    scen = scen or BAU
    if (scen, par) not in bau_cache:
        p = mdir / 'B1_Output_Params' / scen / f'{par}.csv'
        t = {}
        if p.exists():
            for k, v in L.keyed(p).items():
                for col in ('TECHNOLOGY', 'FUEL', 'EMISSION'):
                    if L.kget(k, col):
                        pass
                t[(L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION'), L.year_of(k))] = L.num(v)
        bau_cache[(scen, par)] = t
    t = bau_cache[(scen, par)]
    for (tt, ff, ee, yy), v in t.items():
        if yy == y and item in (tt, ff, ee) and (not item2 or item2 in (tt, ff, ee)):
            return v
    return None


def group_of(par, item):
    item = str(item).strip()
    if name == 'RD_WASTE' and item in WASTE_ROUTES:
        return ('waste routes',)
    if name == 'RD_IPPU' and ('HFC' in item):
        return ('refrigerant', item.replace('E5IPPU', ''))
    if par in LIMITS:
        return ('limits', item)
    return None


log = []


def fn(wb):
    for ws in wb.worksheets:
        h = [c.value for c in ws[1]]
        if 'Scenario' not in h or 'Parameter' not in h or ws.title.endswith('_old'):
            continue
        col = {c: i for i, c in enumerate(h) if isinstance(c, str)}
        years = {int(v): i for i, v in enumerate(h) if isinstance(v, int) or (isinstance(v, str) and str(v).isdigit())}
        setc = [c for c in SETCOLS if c in col]
        rows = {}
        for r in range(2, ws.max_row + 1):
            sc = ws.cell(r, col['Scenario'] + 1).value
            if sc not in (BAU, NDC, LTS):
                continue
            key = (str(ws.cell(r, col['Parameter'] + 1).value),) + tuple(
                str(ws.cell(r, col[c] + 1).value or '').strip() for c in setc)
            rows.setdefault((sc, key), r)
        meth_c = col.get('Method')
        changes = defaultdict(list)     # (group or key, year) -> cells
        decided = {}
        for (sc, key), r in rows.items():
            if sc != LTS:
                continue
            if ITEMS and (not (set(key[1:]) & ITEMS) or key[0] not in LIMITS + BALANCE):
                continue
            rn = rows.get((NDC, key))
            if rn is None and not equal_mode:
                continue
            rb = rows.get((BAU, key))
            meth = str(ws.cell(r, meth_c + 1).value or '') if meth_c is not None else ''
            named = dict(zip(setc, key[1:]))
            item = next((named[c] for c in ('Tech_Set', 'Set', 'Fuel_Set') if named.get(c)), '')
            item2 = next((named[c] for c in ('Emission_Set', 'Set2') if named.get(c)), '')
            g = group_of(key[0], item)
            for y, ci in years.items():
                if y <= UNTIL:
                    continue
                cl = ws.cell(r, ci + 1)
                cn = ws.cell(rn, ci + 1) if rn is not None else None
                vl = cl.value
                if rn is not None:
                    vn = ws.cell(rn, ci + 1).value
                else:
                    # an LTS row with no NDC row: the NDC value is what the NDC compile holds for the key (0 when absent)
                    vn = compiled_bau(key[0], item, item2, y, NDC)
                    vn = 0.0 if vn is None else vn
                if not isinstance(vn, (int, float)) or not isinstance(vl, (int, float)):
                    continue
                if equal_mode:
                    if abs(vl - vn) > 1e-12 * max(1.0, abs(vn)):
                        decided[(ws.title, cl.coordinate)] = (cl, key, y, vl, vn, '', 'equal to NDC (6.4)' if not ITEMS else
                                                              'chain balance: LTS takes the NDC value (step 5.5)')
                    continue
                if 'Multiplier' in meth:
                    vb = 1.0
                elif rb is not None and isinstance(ws.cell(rb, ci + 1).value, (int, float)):
                    vb = ws.cell(rb, ci + 1).value
                else:
                    vb = compiled_bau(key[0], item, item2, y)
                gk = (g or ('row',) + key, y)
                changes[gk].append((cl, cn, key, y, vl, vn, vb))
        if equal_mode:
            for k, (cl, key, y, vl, vn, vb, why) in decided.items():
                log.append([ws.title, cl.coordinate, key[0], '|'.join(key[1:]), y, vl, vn, vb, vn, why])
                if not dry:
                    cl.value = vn
            continue
        if '--debug' in sys.argv:
            print(ws.title, len(rows), len(changes), list(changes.items())[:1])
        for gk, cells in changes.items():
            hit = any(vb is not None and abs(vl - vb) < abs(vn - vb) - 1e-12 * max(1.0, abs(vn)) for
                      cl, cn, key, y, vl, vn, vb in cells)
            if not hit:
                continue
            for cl, cn, key, y, vl, vn, vb in cells:
                if abs(vl - vn) <= 1e-12 * max(1.0, abs(vn)):
                    continue
                own = vb is not None and abs(vl - vb) < abs(vn - vb)
                log.append([ws.title, cl.coordinate, key[0], '|'.join(key[1:]), y, vl, vn, '' if vb is None else vb,
                            vn, 'closer to BAU than NDC' if own else f'group of a cell closer to BAU ({gk[0][0]})'])
                if not dry:
                    cl.value = vn


if dry:
    from openpyxl import load_workbook
    fn(load_workbook(wbpath))
else:
    dr_wb2.edit_values(wbpath, fn)
(M.JOB / 'work').mkdir(exist_ok=True)
out = M.JOB / 'work' / f'step6_{name}{"_equal" if equal_mode else ""}{"_" + TAG if TAG else ""}{"_dry" if dry else ""}.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['sheet', 'cell', 'parameter', 'key', 'year', 'lts_before', 'ndc', 'bau', 'after', 'reason'])
    w.writerows(log)
print(name, len(log), 'cells', '(dry)' if dry else '')
