"""Step A1 for Ecuador: model rows, transport technologies, fuel per unit, GDP inputs. Read only."""
import sys, pandas as pd, openpyxl, warnings, glob, os
warnings.filterwarnings('ignore')
M = sys.argv[1]
d = pd.read_excel(M + '/A1_Outputs/A-O_Demand.xlsx', sheet_name=None, header=0)
print({k: v.shape for k, v in d.items()})
p = d['Demand_Projection']; print(list(p.columns)[:20])
key = [c for c in p.columns if 'Fuel' in str(c) or 'Tech' in str(c)][0]
tr = p[p.astype(str).apply(lambda r: r.str.contains('E5T|E6T|RESFIR|INDFIR').any(), axis=1)]
cols = list(p.columns[:12]) + [c for c in p.columns if str(c) in ('2021', '2022', '2023', '2024', '2025', '2030', '2050')]
print(tr[cols].to_string(max_colwidth=32))
for f in glob.glob(M + '/B1_Output_Params/BAU/*.csv'):
    n = os.path.basename(f)
    if n in ('InputActivityRatio.csv', 'OutputActivityRatio.csv'):
        a = pd.read_csv(f); print(n, list(a.columns), len(a))
        t = [c for c in a.columns if c.upper().startswith('TECH')][0]; y = [c for c in a.columns if c.upper().startswith('YEAR')][0]
        b = a[a[t].astype(str).str.contains('T5T|TRA|TRO|TCA') & a[y].isin([2021, 2030, 2050])]
        print(b.to_string())
