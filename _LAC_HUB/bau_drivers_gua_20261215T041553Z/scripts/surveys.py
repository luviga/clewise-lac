# Shares and numbers of households by cooking fuel from INE's household files (survey weights applied).
import pandas as pd, sys, json
sys.stdout.reconfigure(encoding='utf-8')
out=[]
def tab(name,year,df,area,w,var,lab,urban=1):
    df=df.copy()
    for c in (area,w,var): df[c]=pd.to_numeric(df[c],errors='coerce')
    for a,n in ((None,'national'),(urban,'urban'),('r','rural')):
        d=df if a is None else (df[df[area]==urban] if a==urban else df[df[area]!=urban])
        t=d[w].sum(); s=d.groupby(var,dropna=False)[w].sum()
        for k,v in s.items(): out.append((name,year,n,lab.get(k,str(k)),round(v),round(100*v/t,2),round(t),len(d)))
F={1:'electricity',2:'propane',3:'kerosene',4:'wood',5:'charcoal',6:'does not cook',98:'other'}
def rd(f):
    for e in ('utf-8-sig','latin-1'):
        try: return pd.read_csv(f,encoding=e,low_memory=False)
        except UnicodeDecodeError: pass
for f,y in (('INE_ENCOVI2011_hogares.csv',2011),('INE_ENCOVI2014_hogares.csv',2014)):
    tab('ENCOVI used wood last month',y,rd(f),'AREA','FACTOR','P01D27',{1:'yes',2:'no'})
for f,y in (('INE_ENEI2018_2_hogares.csv','2018 (2)'),('INE_ENEI2019_2_hogares.csv','2019 (2)'),('INE_ENEI2021_hogares.csv','2021')):
    d=rd(f); d.columns=[c.strip() for c in d.columns]; a=[c for c in d if c.upper().startswith(('AREA','ÁREA'))][0]
    w=[c for c in d if c.upper().startswith('FACTOR')][0]; tab('ENEI main fuel',y,d,a,w,'P02B05',F)
d=pd.read_excel('INE_ENIGH_hogares.xlsx'); print([c for c in d.columns][:12])
G={1:'propane',2:'wood',3:'electricity',4:'charcoal',5:'kerosene',6:'does not cook',98:'other'}
tab('ENIGH main fuel','2022-23',d,'AREA','PONDERADOR','B1P01C05',G)
r=pd.DataFrame(out,columns='survey year area fuel households share_pct all_households sample'.split())
r.to_csv('../work/survey_cooking_fuel.csv',index=False); print(r.to_string())
