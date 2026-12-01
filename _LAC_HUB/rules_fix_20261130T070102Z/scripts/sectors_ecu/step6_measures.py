"""Step 6, rule 1a for the LTS scenario after 2035: published PLANMICC (ECU-03) CC 2070 measures that have a model
lever load into the LTS rows of ECU_IPPU's scenario workbook before any scaling. The values are read from the
job's sector_targets.csv (value id, value, year). Through 2035 the LTS rows equal NDC; from 2036 each measured cell moves on a straight
line from its 2035 value to the published 2050 value.
  ECU-M201 clinker factor of cement 0.60 in 2050 (PLANMICC p.134): InputActivityRatio of PROD_CEM for CLK_PROD;
           RAW_MAT_CEM, the other input of the same unit of cement, takes 1 minus the clinker factor.
  ECU-M202 ceramics emissions -10% against the base year by 2050 (p.135): EmissionActivityRatio of CERAMICS times
           (1 - 0.10) in 2050 (a new LTS row; the BAU factor from the baseline compile).
  ECU-M203 lime emissions -5% by 2050 (p.135): EmissionActivityRatio of LIME_PROD times (1 - 0.05) in 2050.
Each written cell is a row of measure_cells.csv. Usage: python -I step6_measures.py <baseline root> [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from pathlib import Path

import openpyxl

import ecu_lib as L
import ecu_xl

BASE = Path(sys.argv[1])
DRY = '--dry' in sys.argv
NDC_END, LT_YEAR = 2035, 2050
targets = {r['value_id']: r for r in csv.DictReader(open(M.JOB / 'sector_targets.csv', encoding='utf-8'))}


def val(vid):
    return float(targets[vid]['value'])


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value is not None}


def path(v35, v50, y):
    return v35 + (v50 - v35) * (y - NDC_END) / (LT_YEAR - NDC_END)


f = M.ROOT / 'Ecuador' / 'ECU_IPPU' / 'B1_Scenario_Config.xlsx'
wb = openpyxl.load_workbook(f)
ws = wb['IPPU']
h = headers(ws)
sc, pc, st = h['Scenario'], h['Parameter'], h['Set']
ycols = {v: c for v, c in h.items() if isinstance(v, int)}
last = max(r for r in range(2, ws.max_row + 1) if ws.cell(r, sc).value is not None)
rows = []


def find(param, s):
    hits = [r for r in range(2, last + 1) if ws.cell(r, sc).value == 'LTS' and ws.cell(r, pc).value == param
            and ws.cell(r, st).value == s]
    assert len(hits) <= 1, (param, s, hits)
    return hits[0] if hits else None


def write(r, y, new, vid, note):
    c = ws.cell(r, ycols[y])
    rows.append(['ECU_IPPU', 'B1_Scenario_Config.xlsx', 'IPPU', c.coordinate, ws.cell(r, pc).value,
                 ws.cell(r, st).value, y, c.value, round(new, 6), vid, note])
    c.value = round(new, 6)


# clinker factor
clk = val('ECU-M201')
r_clk, r_raw = find('InputActivityRatio', 'CLK_PROD'), find('InputActivityRatio', 'RAW_MAT_CEM')
c35 = float(ws.cell(r_clk, ycols[NDC_END]).value)
for y in range(NDC_END + 1, LT_YEAR + 1):
    v = path(c35, clk, y)
    write(r_clk, y, v, 'ECU-M201', 'clinker per unit of cement, straight line from the 2035 NDC value')
    write(r_raw, y, 1 - v, 'ECU-M201', 'other materials per unit of cement: 1 minus the clinker factor')

# emission factors of ceramics and lime: new LTS rows
bau = L.read_folder(BASE / 'Ecuador' / 'ECU_IPPU' / 'B1_Output_Params' / 'BAU')
for vid, tech in (('ECU-M202', 'CERAMICS'), ('ECU-M203', 'LIME_PROD')):
    cut = val(vid)
    ear = {L.year_of(k): v for k, v in bau.items() if k[0] == 'EmissionActivityRatio' and dict(k[1]).get('TECHNOLOGY') == tech}
    r = find('EmissionActivityRatio', tech)
    if r is None:
        last += 1
        r = last
        tmpl = find('EmissionActivityRatio', 'PROD_CLK_TRAD') or [q for q in range(2, last) if ws.cell(q, pc).value == 'EmissionActivityRatio'][0]
        for c in range(1, max(h.values()) + 1):
            ws.cell(r, c).value = ws.cell(tmpl, c).value
        ws.cell(r, sc).value = 'LTS'
        ws.cell(r, st).value = tech
        for y, c in ycols.items():
            ws.cell(r, c).value = float(ear[y])
    for y in range(NDC_END + 1, LT_YEAR + 1):
        write(r, y, float(ear[y]) * (1 - cut * (y - NDC_END) / (LT_YEAR - NDC_END)), vid,
              f'emission factor of {tech} times (1 - {cut} x share of the 2036-2050 path)')
if not DRY:
    ecu_xl.save(wb, f)
with open(M.JOB / 'measure_cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['model', 'workbook', 'sheet', 'cell', 'parameter', 'set', 'year', 'before', 'after', 'value_id', 'rule'])
    w.writerows(rows)
print(len(rows), 'cells')
