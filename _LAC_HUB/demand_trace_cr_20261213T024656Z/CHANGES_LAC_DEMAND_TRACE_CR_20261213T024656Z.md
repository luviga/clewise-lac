# CHANGES LAC_DEMAND_TRACE CR (stamp 20261213T024656Z)

Files of the job folder (downloads/ is not tracked):

- BRIEF_LAC_DEMAND_TRACE.md: copy of the brief.
- PROGRESS.md: step log.
- REPORT_LAC_DEMAND_TRACE_CR_20261213T024656Z.md: results, counts by class and mode, history check, losses, GDP basis, candidates, gates.
- GAPS_LAC_DEMAND_TRACE_CR_20261213T024656Z.md: judgement calls, unopened documents, known-limitation candidates, unchecked items, incidents.
- CHANGES_LAC_DEMAND_TRACE_CR_20261213T024656Z.md: this list.
- demand_basis.csv: one row per demand workbook row (49), with history check, class, rule, values, fuel and kt CO2 eq.
- loss_basis.csv: ELE_TRN and ELE_DTR ratios by year against the operator's loss factors.
- gdp_basis.csv: GDP growth, elasticities and the _GDP_Ref.xlsx tables against official values.
- sources.csv: the nine official documents read, with URLs and pages.
- manual_downloads.csv: five documents that could not be read.
- recalculation_candidates.csv: 35 candidates ranked by 2050 emissions at the model's factors.
- scripts/build_tables.py: builds demand_basis.csv, loss_basis.csv, gdp_basis.csv and the work checks.
- scripts/build_candidates.py: builds recalculation_candidates.csv.
- scripts/write_sources.py: writes sources.csv and manual_downloads.csv.
- scripts/check_values.py: checks every transcribed value on its cited PDF page (work/value_check.csv).
- work/compare_wb.py: first comparison of the demand workbooks with the compiled A2 and B1 files.
- work/inventory_values.csv: compiled B1, A2 and workbook value of every demand row and year.
- work/workbook_vs_compiled.csv: largest differences between workbook, A2, B1, the B1 Efficiency rows and the two workbook variants.
- work/history_check_long.csv: every history comparison with the value as printed.
- work/ele_rule_check.csv: electricity rule against the compiled values, 2023-2050.
- work/gdp_rule_check.csv: transport demand rule against the compiled values, 2022-2050.
- work/road_fuel_check.csv: road and rail fuel at the vehicle activity floors against the 2022 balance.
- work/transport_sizing.csv: fuel and emissions at the vehicle activity floors by transport demand.
- work/value_check.csv: result of scripts/check_values.py.
