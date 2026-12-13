# PROGRESS LAC_DEMAND_TRACE HON (stamp 20261213T021118Z)

- Setup done: clone on branch job/demand-hon from origin/main, tree matches the brief (deb9b9ff...). Brief copied.
- Step 1 inventory: workbook read. 57 rows (43 User defined, 10 Flat incl. 9 vehicle share rows and E6TRNOMOT, 4 GDP coupling). Every typed row is observed to 2024, then one constant rate per sector from 2025 (EXP and IND 4.1, TAC/TOT 3.5, COM 3.4, AGR 3.0, RES 1.6), electricity rows on one shared year path (3.90 in 2025 to 3.05 from 2041). E5EXPELE flat 0.023 from 2025.
- GDP coupling in the Honduras compiler reads A2_Extra_Inputs/A-Xtra_Projections.xlsx (Variation_GDP, e_Passenger, e_Freight), not _GDP_Ref.xlsx. _GDP_Ref.xlsx (identical GDP sheet in CR, DR, GUA, HON) is read by the B1 runner only for results per GDP. To trace both.
- Downloads: BEN 2018 to 2025 from sen.hn (all eight editions), ODS PIEG 2026-2035 report and annexes (archive copy, original cnd.enee.hn URLs). Text in downloads/text.
- Conversion: model uses 1 kBEP = 3.6/0.62 TJ = 5.8065 TJ; BEN 2025 p.37 and p.39 (PDF 51, 53) print 0.6196 kBEP/GWh (OLADE 2017), i.e. 5.8102 TJ. Difference 0.07 percent.
- Matrix reading: scripts/read_ben_matrix.py writes work/ben<year>_matrix.csv for 2018, 2020-2025; 2019 matrix is a picture, read by eye into work/ben2019_matrix_read_by_eye.csv (BEN 2019 PDF p.90, printed p.63, Cuadro 6).
- Next: canonical mapping and history comparison script (scripts/history_check.py).
- History check (scripts/ben_canon.py, scripts/history_check.py, work/ben_overrides.csv): 301 row-years 2018-2024 of 43 E5 rows; 292 match, 9 do not (E5EXPELE 2019, 2020; E5INDBIM 2018; E5INDELE 2018-2020; E5INDGSL 2018; E5INDCOK 2018, 2019). TACKER maps to all transport kerosene.
- Next: projection basis (PIEG demand forecast for electricity; sector rates 4.1/3.5/3.4/3.0/1.6), GDP inputs, losses.
- Projection basis done: ELE rows = ODS PIEG 2026-2035 annex Table C-2 (2025-2040) then 3.05 held (method recoverable, rule reproduces all years); E5EXPLPG compiled from B1_Scenario_Config Efficiency BAU Exact (2018-2024 balance mean held), workbook does not reach compiled for that row; zero rows method recoverable; other typed rows unexplained; E6 GDP rows unexplained (GDP column not Honduras, elasticities unsourced, rule reproduced exactly); share rows unexplained.
- Losses, GDP, candidates done: loss_basis.csv, gdp_basis.csv, recalculation_candidates.csv (44 lines), sources.csv (14), manual_downloads.csv (5). Source gates pass (work/gates.py).
- REPORT, GAPS, CHANGES written; gates 1 to 5 pass; job folder committed and pushed; draft PR #37 opened; PR number added in a second commit. Done.
