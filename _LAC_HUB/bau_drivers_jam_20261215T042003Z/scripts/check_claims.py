# Re-checks of statements in the REPORT against the model files (read only). Usage: python -I scripts/check_claims.py <repository>
import pandas as pd, openpyxl, sys, csv
A = sys.argv[1] + '/areas/Jamaica/'
B = A + 'JAM_TRANSPORT/B1_Output_Params/BAU/'
i = pd.read_csv(B + 'InputActivityRatio.csv')
i = i[i.TECHNOLOGY.str.startswith('TR')]
ws = openpyxl.load_workbook(A + 'JAM_TRANSPORT/A1_Outputs/A-O_AR_Model_Base_Year.xlsx', data_only=True)['Transport']
d = 0
for r in list(ws.iter_rows(values_only=True))[1:]:
    v = i[(i.TECHNOLOGY == r[8]) & (i.FUEL == r[0])]
    if not v.empty and (abs(v.Value - r[2]) > 1e-3).any(): d += 1; print('differs', r[8], r[2], v.Value.unique()[:3])
print('technologies of sheet Transport that differ from the compiled file in any year:', d)
s = 0
for f, k, e, x in ((386709, 12000, 3.0141, 1), (27372, 12000, 3.7116, .6869), (28227, 12000, 3.0141, 1), (17897, 45000, 3.0141, 1), (2508, 40000, 5.62632, .39376), (40995, 10000, 4.476816885, .44444)):
    s += f * k * e * x * 1.08188 / 1e9
print('compiled 2021 gasoline with cars and jeeps at 12,000 km:', round(s, 2))
for m in ('JAM_ENERGY', 'JAM_TRANSPORT'):
    q = pd.read_csv(A + m + '/B1_Output_Params/BAU/InputActivityRatio.csv')
    print(m, q[q.TECHNOLOGY.isin(['ELE_TRANS', 'ELE_DIST']) & (q.YEAR == 2021)][['TECHNOLOGY', 'Value']].values.tolist())
print('framework figures in MJ per km:', [round(x, 4) for x in (9 * .33490, 19 * .33490, 9 * .37640, 19 * .37640)])
