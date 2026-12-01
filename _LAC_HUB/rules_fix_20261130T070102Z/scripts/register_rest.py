"""Step 8.8: value_register.csv carries every value this job wrote. The edits made through wb_edit.Book are logged
when saved; this script adds
  - the cells of the Dominican sector workbooks (RD_IPPU, RD_WASTE), written by dr_scale.py, rd_measures.py and
    dr_waste_lts.py: every cell that differs between the workbook of main (git HEAD) and the working copy;
  - the values of the input tables written by this job: fuel_heating_values.csv (new), the basis and the new source
    ids of blend_shares.csv, the scaling tables of Ecuador and the Dominican Republic.
Usage: py -I register_rest.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import io
import subprocess
import tempfile

import openpyxl

REG = M.JOB / 'value_register.csv'
FIELDS = ['model', 'file', 'sheet', 'tech', 'parameter', 'year', 'before', 'after', 'unit', 'source_id', 'page',
          'derivation', 'assumption_sentence', 'range_low', 'range_high', 'step']
rows = []
STEP7 = '5 Dominican sector measures (D7)'
for model, src in (('DominicanRepublic/RD_IPPU', 'DR-01'), ('DominicanRepublic/RD_WASTE', 'DR-01')):
    rel = f'{model}/B1_Scenario_Config.xlsx'
    head = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=M.ROOT, capture_output=True).stdout
    tf = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False, dir=M.TMP)
    tf.write(head)
    tf.close()
    a = openpyxl.load_workbook(tf.name)
    b = openpyxl.load_workbook(M.ROOT / rel)
    for ws in b.worksheets:
        if ws.title not in a.sheetnames:
            continue
        wa = ws.parent[ws.title] if False else a[ws.title]
        h = [c.value for c in ws[1]]
        if 'Scenario' not in h:
            continue
        for r in range(2, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                va, vb = wa.cell(r, c).value, ws.cell(r, c).value
                if va == vb or (isinstance(va, (int, float)) and isinstance(vb, (int, float))
                                and abs(va - vb) <= 1e-12 * max(1, abs(va))):
                    continue
                sc = ws.cell(r, h.index('Scenario') + 1).value
                par = ws.cell(r, h.index('Parameter') + 1).value if 'Parameter' in h else ''
                st = ws.cell(r, h.index('Set') + 1).value if 'Set' in h else ''
                rows.append(dict(model=model, file='B1_Scenario_Config.xlsx', sheet=ws.title, tech=f'{sc}|{st}',
                                 parameter=par, year=h[c - 1], before=va, after=vb, source_id=src, step=STEP7,
                                 derivation='rule 1c scaling at the refitted factor, the exact measures of D7 and the '
                                            'LTS continuation after 2035 (scripts dr_scale.py, rd_measures.py, '
                                            'dr_waste_lts.py)'))
    a.close() if hasattr(a, "close") else None  # the temporary copy stays in the temporary folder
for r in csv.DictReader(open(M.ROOT / 'inputs/scenarios/fuel_heating_values.csv', encoding='utf-8')):
    rows.append(dict(model='inputs', file='scenarios/fuel_heating_values.csv', sheet='', tech=r['fuel'],
                     parameter='lower heating value', year='', before='', after=r['printed_value'],
                     unit=r['printed_unit'], source_id=r['source_id'], page=r['page'],
                     derivation='new table; the rule converts to MJ per litre', step='2 blend energy shares (D3)'))
head = subprocess.run(['git', 'show', 'HEAD:inputs/scenarios/blend_shares.csv'], cwd=M.ROOT, capture_output=True).stdout.decode('utf-8')
old = list(csv.DictReader(io.StringIO(head)))
new = list(csv.DictReader(open(M.ROOT / 'inputs/scenarios/blend_shares.csv', encoding='utf-8')))
for o, n in zip(old, new):
    key = f"{n['country']}|{n['scenario']}|{n['fuel']}"
    rows.append(dict(model='inputs', file='scenarios/blend_shares.csv', tech=key, parameter='basis', year=n['year'],
                     before='', after=n['basis'], source_id=n['source_id'], step='2 blend energy shares (D3)',
                     derivation='basis of the published share (volume or energy) read from the source text'))
    if o['source_id'] != n['source_id']:
        rows.append(dict(model='inputs', file='scenarios/blend_shares.csv', tech=key, parameter='source_id',
                         year=n['year'], before=o['source_id'], after=n['source_id'], step='2 blend energy shares (D3)',
                         derivation='Ecuador blend instrument cited'))
for t in ('sector_scaling_ecu.csv', 'sector_scaling_dr.csv'):
    head = subprocess.run(['git', 'show', f'HEAD:inputs/scenarios/{t}'], cwd=M.ROOT, capture_output=True).stdout.decode('utf-8')
    old = list(csv.DictReader(io.StringIO(head)))
    new = list(csv.DictReader(open(M.ROOT / 'inputs/scenarios' / t, encoding='utf-8')))
    for o, n in zip(old, new):
        for c in n:
            if c in ('assumption', 'assumption_sentence'):
                continue
            if str(o.get(c, '')) != str(n[c]):
                rows.append(dict(model='inputs', file=f'scenarios/{t}', tech=f"{n['model']}|{n['scenario']}",
                                 parameter=c, before=o.get(c, ''), after=n[c],
                                 step='5 sector models (D4)' if 'ecu' in t else '5 sector models (D7)',
                                 assumption_sentence=n.get('assumption_sentence') or n.get('assumption', '')))
with open(REG, 'a', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator='\n', extrasaction='ignore')
    w.writerows(rows)
print(len(rows), 'rows added')
