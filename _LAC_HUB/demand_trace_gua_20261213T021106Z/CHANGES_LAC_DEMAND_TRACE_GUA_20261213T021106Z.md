# CHANGES LAC_DEMAND_TRACE Guatemala (GUA), stamp 20261213T021106Z

Counts by class (43 rows of the demand workbook): sourced 0, method recoverable 19, unexplained 24. Every row with a material value is unexplained.
GDP inputs (9 rows of gdp_basis.csv): sourced 2, method recoverable 1, unexplained 6.

Source order follow-up: the one international citation (World Bank GDP in constant 2015 US dollars, for the _GDP_Ref.xlsx levels of 2018 to 2020) is replaced by Banguat tables 1.1 and 5, which rebuild those levels within 0.22 percent. That row moves from sourced to method recoverable. All 20 sources are now national official. The demand and loss tables did not use the World Bank and are unchanged. Files changed: sources.csv, gdp_basis.csv, gdp_basis_years.csv, work/value_check.csv, scripts/sources_tables.py, scripts/build_tables.py, scripts/check_values.py, REPORT, GAPS, CHANGES, PROGRESS.md.

Main findings:
- The demand rows equal the national energy balance in kBEP, but they were converted at 6.1178 GJ per BEP instead of MEM's own 0.6196 BEP per MWh (5.810 GJ per BEP). Every balance-derived row is 5.3 percent high in PJ in every year.
- Every typed row grows at one constant rate from 2024 (petcoke 7.5 percent, LPG and gasoline 6.88, electricity 2.91 to 4.58, firewood 3.34), with no official source for any rate. The expansion plans give national electricity growth of 2.85 to 3.02 percent, and no plan projects fuels.
- Solved BAU road transport diesel is 40 to 47 percent below the balance transport column; gasoline is 10 to 12 percent above it. Transport history is GDP coupled from 2018 with an unobserved 3.2 percent GDP growth.
- ELE_TRANS follows the AMM transmission losses (about 3 percent). ELE_DIST is 1.0, while the balance implies a distribution loss of 9.4 to 10.4 percent.
- The transport GDP driver is A-Xtra_Projections.xlsx (3.8 percent from 2024 is the PEGT 2020-2034 high case). _GDP_Ref.xlsx feeds only an output column.

No model file, workbook, input table or configuration row changed. All files below are new, in the job folder.

- BRIEF_LAC_DEMAND_TRACE.md: copy of the brief.
- PROGRESS.md: step log for a restart.
- REPORT_LAC_DEMAND_TRACE_GUA_20261213T021106Z.md: counts, history check, projection basis, GDP basis, losses, country notes, candidates, gates.
- GAPS_LAC_DEMAND_TRACE_GUA_20261213T021106Z.md: judgement calls, documents not opened, known-limitation candidates, unchecked items, incidents.
- CHANGES_LAC_DEMAND_TRACE_GUA_20261213T021106Z.md: this list.
- demand_basis.csv: one row per demand workbook row: mode, last observed year, rates, history check, class, rule, sources, 2024 / 2035 / 2050 values, fuel and emissions.
- history_check.csv: each row against the balance for 2018, 2021, 2023 (and 2024 as a projected year), at MEM's and the model's conversion; transport group and aviation rows.
- loss_basis.csv: model transmission and distribution loss ratios each year against AMM transmission losses and the balance's total losses.
- gdp_basis.csv: class and basis of each GDP, elasticity, intensity and transport base input.
- gdp_basis_years.csv: the GDP inputs year by year beside Banguat's real growth and GDP in constant 2015 US dollars built from Banguat's tables 1.1 and 5.
- conversion_check.csv: balance electricity imports and exports in kBEP against the regulator's GWh, the evidence for MEM's conversion.
- recalculation_candidates.csv: candidates ranked by 2050 emissions at the model's factors, with proposed methods and 2035 and 2050 values.
- sources.csv: every cited document with issuer, URL, file name and pages.
- manual_downloads.csv: documents to fetch by hand (balances 2019, 2020, 2022; vehicle registry).
- scripts/inventory.py: step 1 inventory from the model workbooks and compiled BAU tables.
- scripts/build_tables.py: steps 2 to 6 tables.
- scripts/sources_tables.py: sources, manual downloads, GDP basis and conversion check tables.
- scripts/check_values.py: searches every transcribed value on its cited page or file.
- scripts/gates.py: gates 2 to 4 and text checks (no em dash, machine path, hash-like token or CRLF).
- scripts/render_pages.py: renders PDF pages to images for reading tables.
- work/balance_values.csv: balance values transcribed from the table pages (kBEP).
- work/inventory_demand.csv: every workbook row with compiled yearly values, growth, fuel use and emissions.
- work/inventory_losses.csv: compiled loss ratios each year.
- work/inventory_gdp_ref.csv: the GDP reference table with computed growth.
- work/inventory_projection_drivers.csv: the transport projection drivers.
- work/workbook_vs_compiled.csv: the three demand workbooks against the compiled demand.
- work/value_check.csv: result of the value check (166 of 166 found).
