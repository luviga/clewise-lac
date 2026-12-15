"""Step 1 inventory of the Dominican Republic energy model demand rows.

Reads the demand workbook, the A2 and B1 BAU compiled demand files, and writes
work/inventory_values.csv (one line per row and year) and
work/workbook_vs_compiled.csv (differences between the workbook, A2 and B1).
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(JOB))
MODEL = os.path.join(ROOT, 'areas', 'DominicanRepublic', 'RD_ENERGY')
WORK = os.path.join(JOB, 'work')
YEARS = list(range(2018, 2051))


def compiled(path):
    d = pd.read_csv(path)
    d = d[d['Scenario'] == 'BAU'] if 'Scenario' in d.columns else d
    return d.pivot_table(index='FUEL', columns='YEAR', values='Value', aggfunc='first')


def main():
    wb = pd.read_excel(os.path.join(MODEL, 'A1_Outputs', 'A-O_Demand.xlsx'), 'Demand_Projection')
    wb_dr = pd.read_excel(os.path.join(MODEL, 'A1_Outputs', 'A-O_Demand_DominicanRepublic.xlsx'), 'Demand_Projection')
    comp = pd.read_excel(os.path.join(MODEL, 'A1_Outputs', 'A-O_Demand_COMPLETED.xlsx'), 'A-O_Demand')
    a2 = compiled(os.path.join(MODEL, 'A2_Output_Params', 'BAU', 'SpecifiedAnnualDemand.csv'))
    b1 = compiled(os.path.join(MODEL, 'B1_Output_Params', 'BAU', 'SpecifiedAnnualDemand.csv'))

    rows = []
    diffs = []
    for _, r in wb.iterrows():
        code = r['Fuel/Tech']
        kind = r['Demand/Share']
        rdr = wb_dr[wb_dr['Fuel/Tech'] == code]
        rcomp = comp[comp['Fuel/Tech'] == code]
        for y in YEARS:
            v_wb = r[y]
            v_dr = rdr.iloc[0][y] if len(rdr) else None
            v_comp = rcomp.iloc[0][y] if len(rcomp) else None
            v_a2 = a2.loc[code, y] if code in a2.index else None
            v_b1 = b1.loc[code, y] if code in b1.index else None
            rows.append(dict(kind=kind, code=code, name=r['Name'], mode=r['Projection.Mode'], year=y,
                             workbook=v_wb, workbook_dr=v_dr, completed=v_comp, a2=v_a2, b1=v_b1))
            for lab, v in (('workbook_dr', v_dr), ('completed', v_comp), ('a2', v_a2), ('b1', v_b1)):
                if kind != 'Demand' and lab in ('a2', 'b1'):
                    continue
                ref = {'a2': v_wb, 'b1': v_a2}.get(lab, v_wb)
                try:
                    bad = v is None or ref is None or pd.isna(ref) or abs(float(v) - float(ref)) > 1e-9 * max(1, abs(float(ref)))
                except (TypeError, ValueError):
                    bad = str(v) != str(ref)
                if bad and not (pd.isna(ref) and lab == 'completed'):
                    diffs.append(dict(code=code, year=y, compare=lab, against={'a2': 'workbook', 'b1': 'a2'}.get(lab, 'workbook'),
                                      value=v, reference=ref))
    pd.DataFrame(rows).to_csv(os.path.join(WORK, 'inventory_values.csv'), index=False, lineterminator='\n')
    pd.DataFrame(diffs).to_csv(os.path.join(WORK, 'workbook_vs_compiled.csv'), index=False, lineterminator='\n')
    extra = sorted(set(b1.index) - set(wb['Fuel/Tech']))
    print('rows', len(wb), 'demand rows', (wb['Demand/Share'] == 'Demand').sum(), 'B1 fuels', len(b1.index), 'B1 fuels not in workbook', extra)
    print('differences', len(diffs))
    if diffs:
        print(pd.DataFrame(diffs).groupby(['code', 'compare']).size().to_string())


if __name__ == '__main__':
    main()
