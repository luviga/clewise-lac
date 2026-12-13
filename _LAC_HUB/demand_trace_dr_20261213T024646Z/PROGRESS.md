# PROGRESS LAC_DEMAND_TRACE DR (stamp 20261213T024646Z)

- Setup done: new clone on branch job/demand-dr from origin/main; tree matches the brief; main has not moved. Brief copied.
- Step 1 inventory: scripts/inventory.py writes work/inventory_values.csv and work/workbook_vs_compiled.csv. 54 rows (34 User defined, 15 Flat: E5EXPBIM, E6TRNOMOT and 13 vehicle share rows, 5 GDP coupling). The 34 typed rows reach A2 and B1 BAU unchanged. E5EXPBIM: workbook grows, mode Flat makes A2 hold the 2018 value 0.1033 PJ. E6 rows: workbook holds 2018 only; A2 grows them with A2_Extra_Inputs/A-Xtra_Projections.xlsx (Variation_GDP times e_Passenger or e_Freight). E6TDPASPRI: B1 runner block 5 recomputes it from private vehicle-group capacity times occupancy (0.18 percent below A2).
- Observed to 2022 (CLG documentation cites the SieLAC balance, 2022 edition). From 2023 each sector follows one yearly path; electricity rows a constant 3.42 percent; firewood and commercial biomass held at 2022.
- Sources: SIEN (sien.cne.gob.do) balance and series reports fail on every request (server answers HTTP 473); SieLAC shows recent years only after sign-in. Used: PEN 2022-2036 (CNE) 2018 base tables by sector and fuel (ktep); UNSD Energy Balances editions 2019 to 2022 (TJ, product groups) for 2018 to 2022, parsed by scripts/read_unsd.py into work/unsd_dr_long.csv.
- Next: history check script, projection basis, losses, hydrocarbon chain, candidates, outputs.
- Steps 2 to 6 done: scripts/build_tables.py, build_gdp.py, write_sources.py; history checks 129 (PEN 2018 16 of 24 match, UNSD 24 of 105); classes 16 method recoverable, 38 unexplained; losses, GDP, refinery and candidate tables written. CNE methodology read: non-technical losses are booked as consumption.
- Step 7: gates 2 to 4 pass, 139 cited values found on their pages (scripts/gates.py). REPORT, GAPS, CHANGES written.
- Next: gate 1 and 5, commit, push, draft pull request, then a report-only commit with its number.
