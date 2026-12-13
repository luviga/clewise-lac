import sys, pandas as pd
from pathlib import Path
M = Path(__file__).resolve().parents[3] / 'areas/CostaRica/CR_ENERGY/t1_confection'
def comp(p):
    d = pd.read_csv(M / p)
    return d.pivot_table(index='FUEL', columns='YEAR', values='Value', aggfunc='first')
a2 = comp('A2_Output_Params/BAU/SpecifiedAnnualDemand.csv')
b1 = comp('B1_Output_Params/BAU/SpecifiedAnnualDemand.csv')
print('compiled fuels', len(b1), 'years', b1.columns.min(), b1.columns.max())
print('A2 fuels not in B1', set(a2.index) - set(b1.index), 'B1 not in A2', set(b1.index) - set(a2.index))
diff = (a2 - b1).abs()
for f in diff.index:
    m = diff.loc[f].max()
    if m > 1.01e-4:
        print('A2 vs B1 differ', f, 'max', m)
        print(pd.DataFrame({'A2': a2.loc[f], 'B1': b1.loc[f]}).T.round(4).to_string())
for wbn in ['A-O_Demand.xlsx', 'A-O_Demand_COMPLETED.xlsx', 'A-O_Demand_CostaRica.xlsx']:
    xl = pd.ExcelFile(M / "A1_Outputs" / wbn); print(wbn, xl.sheet_names); wb = xl.parse("Demand_Projection" if "Demand_Projection" in xl.sheet_names else xl.sheet_names[0])
    wb = wb[wb['Demand/Share'] == 'Demand'].set_index('Fuel/Tech')
    yrs = [c for c in wb.columns if str(c)[:2] == '20']
    nd = 0
    for f in wb.index:
        if f not in b1.index:
            print(wbn, 'not compiled:', f); continue
        w = wb.loc[f, yrs].astype(float)
        w.index = [int(y) for y in w.index]
        if w.isna().all():
            continue
        dd = (w.round(4) - b1.loc[f, w.index]).abs()
        if dd.max() > 1.5e-4:
            nd += 1
            print(wbn, 'differs', f, 'max', round(dd.max(), 4), 'years', list(dd[dd > 1.5e-4].index)[:6])
    print(wbn, 'rows', len(wb), 'differing', nd)
print('compiled fuels not in workbook', sorted(set(b1.index) - set(wb.index)))
