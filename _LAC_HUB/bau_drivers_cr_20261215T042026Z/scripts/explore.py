import pandas as pd,sys
b=sys.argv[1]
g=lambda f:pd.read_csv(f'{b}/{f}.csv')
i=g('InputActivityRatio');i=i[i.TECHNOLOGY.str.startswith('TR')]
o=g('OutputActivityRatio');o=o[o.TECHNOLOGY.str.startswith('TR')]
p=i.pivot_table(index=['TECHNOLOGY','FUEL','MODE_OF_OPERATION'],columns='YEAR',values='Value')
pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',30)
print(p[[2021,2022,2024,2030,2040,2050]])
print(o.pivot_table(index=['TECHNOLOGY','FUEL','MODE_OF_OPERATION'],columns='YEAR',values='Value')[[2021,2022,2030,2050]])
for f in ['ResidualCapacity','TotalTechnologyAnnualActivityLowerLimit','TotalTechnologyAnnualActivityUpperLimit','TotalAnnualMaxCapacity','CapacityToActivityUnit','CapacityFactor','AvailabilityFactor']:
    d=g(f);d=d[d.TECHNOLOGY.str.startswith('TR')]
    if 'YEAR' in d and d.YEAR.notna().any():
        q=d.pivot_table(index='TECHNOLOGY',columns='YEAR',values='Value'); print(f);print(q[[c for c in (2021,2022,2023,2024,2030,2050) if c in q]])
    else: print(f,d[['TECHNOLOGY','Value']].to_string())
d=g('SpecifiedAnnualDemand');print(d[d.FUEL.str.contains('TRN|TRO')].pivot_table(index='FUEL',columns='YEAR',values='Value')[[2021,2022,2024,2030,2050]])
