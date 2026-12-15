# Step A1: base-year identities of JAM_TRANSPORT from its own files (read only)
import openpyxl,pandas as pd,sys
R=sys.argv[1]+'/areas/Jamaica/JAM_TRANSPORT/'
ws=openpyxl.load_workbook(R+'A1_Outputs/A-O_Demand.xlsx',data_only=True,read_only=True)['Demand_Projection']
rows=list(ws.iter_rows(values_only=True)); cur=None; S={}; D={}
for r in rows[1:]:
    if r[0]=='Demand': cur=r[1]; D[cur]=r[10]
    elif r[0]=='Share': S[r[1]]=dict(demand=cur,name=r[2],fleet=r[3],occ=r[4],km=r[5],share=r[10])
B=R+'B1_Output_Params/BAU/'
rd=lambda f:pd.read_csv(B+f+'.csv')
dem=rd('SpecifiedAnnualDemand').set_index(['FUEL','YEAR'])['Value']
print('identity: demand = sum fleet x occupancy x km / 1e9')
for d in ['E6TDPASPRI','E6TDPASPUB','E6TDFREHEA','E6TDFRELIG']:
    s=sum(v['fleet']*v['occ']*v['km'] for v in S.values() if v['demand']==d)/1e9
    print(d,round(s,6),'typed',round(D[d],6),'diff',round(s-D[d],9),'compiled 2021',round(dem[(d,2021)],6),'ratio',round(dem[(d,2021)]/D[d],6))
iar=rd('InputActivityRatio'); iar=iar[iar.TECHNOLOGY.str.startswith('TR')].pivot_table(index=['TECHNOLOGY','FUEL'],columns='YEAR',values='Value')
rc=rd('ResidualCapacity').set_index(['TECHNOLOGY','YEAR'])['Value']; lo=rd('TotalTechnologyAnnualActivityLowerLimit').set_index(['TECHNOLOGY','YEAR'])['Value']
C={'Techs_Auto':('TRAUTDSL','TRAUTGSL'),'Techs_Motos':('TRMOTGSL',),'Techs_SUV':('TRSUVDSL','TRSUVGSL'),'Techs_Taxi':('TRTAXGSL',),'Techs_Buses_Micro':('TRMBSDSL','TRMBSGSL'),'Techs_Buses_Pub':('TRBPUDSL','TRBPUGSL'),'Techs_He_Freight':('TRYTKDSL',),'Techs_Li_Freight':('TRYLFDSL','TRYLFGSL')}
out=[]; 
for y in (2021,2022,2023,2024):
    for basis in ('typed','compiled'):
        if basis=='typed' and y>2021: continue
        tot={'GSL':0,'DSL':0}
        for c,ts in C.items():
            v=S[c]; act=v['fleet']*v['km']/1e9*(1 if basis=='typed' else dem[(v['demand'],y)]/D[v['demand']])
            res={t:rc.get((t,2021),0) for t in ts}; tt=sum(res.values()); lows={t:lo.get((t,y),0) for t in ts}; ll=sum(lows.values())
            for t in ts:
                f=t[-3:]; e=iar.loc[t][y].iloc[0]; sh=res[t]/tt; sl=lows[t]/ll
                pj=act*sh*e; tot[f]+=pj
                out.append(dict(basis=basis,year=y,cls=c,tech=t,fleet=v['fleet'],km=v['km'],occ=v['occ'],activity=act,share_resid=sh,share_lower=sl,mj_km=e,pj=pj,mj2030=iar.loc[t][2030].iloc[0],mj2050=iar.loc[t][2050].iloc[0]))
        print(basis,y,{k:round(x,4) for k,x in tot.items()},'sum lower-limit fuel',{f:round(sum(lo.get((t,y),0)*iar.loc[t][y].iloc[0] for ts in C.values() for t in ts if t.endswith(f)),4) for f in('GSL','DSL')})
df=pd.DataFrame(out); df.to_csv(sys.argv[2],index=False); print(df[(df.year==2021)].to_string())
