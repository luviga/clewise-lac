# Finds, by value, which workbook cells hold the compiled fuel per km of 2021, and every GDP cell. Read only.
import openpyxl,glob,pandas as pd,warnings,re
warnings.filterwarnings('ignore')
i=pd.read_csv('B1_Output_Params/BAU/InputActivityRatio.csv');i=i[(i.YEAR==2021)&i.TECHNOLOGY.str.match(r'TRN.*(DSL|GSL|LPG|ELE|HYD|NGV)$')]
a=pd.read_csv('A2_Output_Params/BAU/InputActivityRatio.csv');a=a[a.YEAR==2021]
am={(r.TECHNOLOGY,r.FUEL):r.Value for r in a.itertuples()}
want={(r.TECHNOLOGY,r.FUEL):r.Value for r in i.itertuples()}
print('B1 vs A2 2021 differences:',{k:(v,am.get(k)) for k,v in want.items() if abs(v-am.get(k,0))>1e-4})
for f in ['A1_Outputs/A-O_AR_Model_Base_Year.xlsx','A1_Outputs/A-O_AR_Projections.xlsx','B1_Scenario_Config.xlsx','A2_Extra_Inputs/A-Xtra_Scenarios.xlsx','A1_Outputs/A-O_AR_Model_Base_Year_CostaRica.xlsx','A1_Outputs/A-O_AR_Projections_COMPLETED.xlsx','A1_Outputs/A-O_AR_Projections_CostaRica.xlsx']:
    wb=openpyxl.load_workbook(f,data_only=True)
    print('##',f,[w.title for w in wb])
    hits={}
    for ws in wb:
        for r in ws.iter_rows(values_only=True):
            t=[x for x in r if isinstance(x,str)]
            for (tec,fu),v in want.items():
                if tec in t:
                    n=[x for x in r if isinstance(x,(int,float))]
                    hits.setdefault((tec,fu),[]).append((ws.title,any(abs(x-v)<6e-5 for x in n),[round(x,4) for x in n[:6]],[x for x in t][:5]))
    for k in list(hits):
        if re.search('DSL|GSL',k[0]) and 'HYB' not in k[0]: print(k,round(want[k],4),hits[k][:4])
