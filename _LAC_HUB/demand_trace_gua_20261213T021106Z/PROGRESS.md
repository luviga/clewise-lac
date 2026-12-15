# PROGRESS LAC_DEMAND_TRACE GUA (stamp 20261213T021106Z)

Branch job/demand-gua from main at the #34 merge; start tree checked equal to the brief.

- [x] Setup: sparse clone (Guatemala energy model, config, results, this folder), job folder, brief copied.
- [x] Step 1 inventory: scripts/inventory.py writes work/inventory_*.csv. A-O_Demand.xlsx equals compiled BAU demand (737 typed cells, 0 differences); the COMPLETED variant differs (395 cells), the Guatemala variant differs in 1 cell.
- [x] Sources gathered: MEM balances 2018, 2021, 2023, 2024 and the 2010 balance with its conversion table (archive); AMM statistical reports 2018 to 2025; CNEE compendia 2022 and 2024; MEM expansion plans; Banguat GDP table; World Bank GDP. MEM site blocks scripts and the browser (balances 2019, 2020, 2022 go to manual_downloads); SAT fleet page blocks scripts.
- [x] Key findings so far: (1) model rows equal balance kBEP converted at 6.1178 GJ per BEP, MEM's own factor is 0.6196 BEP per MWh (5.810 GJ per BEP): every balance-derived row is 5.3 percent high in PJ; (2) transport diesel in the solved BAU is about half of the balance transport diesel; (3) no distribution loss (ELE_DIST 1.0) while the balance losses are about 12 to 13 percent; ELE_TRANS matches AMM transmission losses; (4) GDP driver of transport is A-Xtra_Projections.xlsx (3.2 then 3.8 percent), _GDP_Ref.xlsx feeds only an output column.
- [x] Step 2 to 6 tables: scripts/build_tables.py and scripts/sources_tables.py (balance values transcribed in work/balance_values.csv); value check 163 of 163 found.
- [x] REPORT, GAPS, CHANGES.
- [x] Gates 2 to 4 and text checks pass (scripts/gates.py).
- [x] Commit, push, draft pull request #36; PR number written into REPORT in a second commit (recorded in GAPS).
- [x] Source order follow-up: World Bank GDP replaced by Banguat tables 1.1 and 5 (GDP level row now method recoverable); downloads/ checked, nothing added by hand; value check 166 of 166; tables, REPORT, GAPS, CHANGES updated; gates 1 to 5 rerun; third commit pushed.
