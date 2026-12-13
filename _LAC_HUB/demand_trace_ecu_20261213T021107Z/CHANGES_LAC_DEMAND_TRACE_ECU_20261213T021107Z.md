# CHANGES LAC_DEMAND_TRACE ECU (stamp 20261213T021107Z)

All files are new and sit in this job folder. No model file, workbook, input table or configuration row changed.

- BRIEF_LAC_DEMAND_TRACE.md: copy of the brief, verbatim.
- PROGRESS.md: step log for a restart.
- REPORT_LAC_DEMAND_TRACE_ECU_20261213T021107Z.md: counts, history, projection basis, losses, GDP, hydrocarbon chain, emissions by activity, candidates, gates.
- GAPS_LAC_DEMAND_TRACE_ECU_20261213T021107Z.md: judgement calls, documents not opened, known-limitation candidates, unchecked items, incidents.
- CHANGES_LAC_DEMAND_TRACE_ECU_20261213T021107Z.md: this list.
- demand_inventory.csv: every Demand_Projection row with compiled values 2021-2050, growth statistics, 2024/2035/2050 PJ and kt CO2 eq.
- workbook_check.txt: which demand workbook reaches the compiled file.
- ben_matrix.csv: the balance matrices (BEN 2023 edition 2021-2023, BEN 2024 edition 2014 and 2018-2024) read from their pages, kBEP.
- history_check.csv: model against the balance by row, year and edition.
- sector_sum_check.csv: model rows summed by balance sector against the sector totals.
- demand_basis.csv: one row per demand row with history result, projection class, rule or what is known, sources, PJ and kt.
- lead_reproduction.csv: how closely each row's growth follows the PLANMICC model table (a lead, not a source).
- loss_basis.csv: model loss ratios against ARCONEL losses and PME targets.
- gdp_basis.csv: `_GDP_Ref.xlsx` against the central bank's GDP.
- hydrocarbon_chain.csv: crude, refinery, imports, exports, own use and bunkers of the balance beside the model's limits and demands; forced output against fixed demand.
- emissions_by_activity.csv: model demand-side emissions against the balance's emissions by activity, 2021-2023.
- recalculation_candidates.csv: unexplained rows and loss steps ranked by 2050 emissions, with an official method and its 2035 and 2050 values.
- sources.csv: the nine official documents cited.
- manual_downloads.csv: one document for Luis to look for by hand.
- value_check.csv: every official value hard-coded in the scripts found on its cited page or sheet row.
- scripts/pdf_rows.py: prints PDF pages as rows rebuilt from word positions.
- scripts/ben_parse.py: writes ben_matrix.csv.
- scripts/trace_common.py: paths, readers, unit factor and the model-to-balance map.
- scripts/inventory.py: writes demand_inventory.csv, history_check.csv and workbook_check.txt.
- scripts/sector_sums.py: writes sector_sum_check.csv.
- scripts/basis.py: writes the basis, loss, GDP, chain, emissions, lead and candidate tables.
- scripts/check_values.py: writes value_check.csv.
