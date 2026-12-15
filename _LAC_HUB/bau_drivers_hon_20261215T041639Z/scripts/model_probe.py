"""Print the compiled transport chain of the model (exploration only)."""
import pandas as pd, sys, os
B=sys.argv[1]
rd=lambda n: pd.read_csv(os.path.join(B,n+'.csv'))
iar,oar,res,lo,up=[rd(n) for n in('InputActivityRatio','OutputActivityRatio','ResidualCapacity','TotalTechnologyAnnualActivityLowerLimit','TotalTechnologyAnnualActivityUpperLimit')]
Y=[2018,2019,2021,2024,2030,2050]
def pv(d,idx,ys=Y):
    d=d[d.YEAR.isin(ys)]
    return d.pivot_table(index=idx,columns='YEAR',values='Value')
pd.set_option('display.width',220,'display.max_rows',500)
o=oar[oar.FUEL.astype(str).str.startswith(('E6T','E7'))]
print(pv(o,['TECHNOLOGY','FUEL']))
moms=set(o.TECHNOLOGY)
i=iar[iar.TECHNOLOGY.isin(moms)]
print(pv(i,['TECHNOLOGY','FUEL']))
fu=set(i.FUEL)
o2=oar[oar.FUEL.isin(fu)]
print(pv(o2,['FUEL','TECHNOLOGY']))
d=set(o2.TECHNOLOGY)
print(pv(iar[iar.TECHNOLOGY.isin(d)],['TECHNOLOGY','FUEL']))
for n,x in(('RES',res),('LO',lo),('UP',up)):
    print(n);print(pv(x[x.TECHNOLOGY.isin(d|moms)],['TECHNOLOGY']))
