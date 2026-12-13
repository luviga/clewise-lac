# CHANGES LAC_DEMAND_TRACE Dominican Republic (DR), stamp 20261213T024646Z

Counts by class: 16 method recoverable, 38 unexplained, 0 sourced (54 rows of RD_ENERGY `Demand_Projection`: 34 User defined, 15 Flat, 5 GDP coupling). No model file, workbook, input table or configuration row changed.

## Follow-up commit: history against the CNE balance

- History source is now the national balance of the CNE: original sieDO exports, 2018-2022 in terajoules and 2023-2024 by sector in physical units, converted with the CNE's own factor per fuel. The UN balances stay only for domestic aviation and aviation bunkers, which the CNE does not separate.
- Result:
  - 159 of 165 E5 row-years 2018-2022 match;
  - the six that do not are industrial coal 2022, industrial biomass 2022 and charcoal exports 2019-2022;
  - for 2023-2024, 40 of 66 model projection values match the CNE observed values.
- Classes unchanged.
- Changed values:
  - `recalculation_candidates.csv`:
    - proposals start from the CNE 2024 value where published;
    - 2050 proposals are now held after 2036, as their method says;
    - E5EXPNGS uses the CNE 2023-2024 exports;
    - E5INDCOA and E5INDBIM now include setting their 2022 value to the CNE value;
    - E5EXPBIM is added (zero from 2019);
    - the distribution loss line uses the CNE technical losses.
  - `loss_basis.csv`: the UN loss share is replaced by the CNE technical losses 2018-2024.
  - `hydrocarbon_chain.csv`: refinery and export rows 2018-2022 come from the CNE.

## Files of the job folder `_LAC_HUB/demand_trace_dr_20261213T024646Z/`

- `BRIEF_LAC_DEMAND_TRACE.md`: copy of the brief.
- `PROGRESS.md`: step log of the job.
- `REPORT_LAC_DEMAND_TRACE_DR_20261213T024646Z.md`: counts, history check, projection basis, losses, GDP basis, refinery note, candidates, gates.
- `GAPS_LAC_DEMAND_TRACE_DR_20261213T024646Z.md`: history source, judgement calls, documents not opened or not used, known-limitation candidates, unchecked items, incidents.
- `CHANGES_LAC_DEMAND_TRACE_DR_20261213T024646Z.md`: this list.
- `demand_basis.csv`: one line per workbook row with mode, rates, history result (CNE first), class, rule, sources, 2024/2035/2050 values, fuel and kt CO2 eq.
- `history_check.csv` (new, replaces `work/history_check_long.csv`): the 267 history checks, each with the CNE cell, the conversion and the source id.
- `loss_basis.csv`: transmission and distribution ratios 2018-2050 against the operator, PEN and the CNE technical losses.
- `gdp_basis.csv`: GDP growth, elasticities and distance changes of the GDP coupling, and the `_GDP_Ref.xlsx` sheets, against BCRD and the finance ministry.
- `hydrocarbon_chain.csv`: refinery limits, crude input, product output and exports of the model against the CNE balance, PEN refinery yield and, for bunkers only, UNSD.
- `recalculation_candidates.csv`: unexplained rows, rows whose observed years differ from the CNE, and loss steps, ranked by 2050 kt CO2 eq, with a plain method and proposed 2035 and 2050 values.
- `sources.csv`: the 18 cited documents (9 sieDO exports added) with URL, file and pages or cells.
- `manual_downloads.csv`: two documents to fetch by hand (CNE matrix 2023-2024, hydrocarbon centre balance as exported).
- `scripts/inventory.py`: workbook against A2 and B1 compiled demand; writes `work/inventory_values.csv` and `work/workbook_vs_compiled.csv`.
- `scripts/read_unsd.py`: reads the Dominican Republic pages of the UNSD balances into `work/unsd_dr_long.csv`.
- `scripts/read_cne.py` (new): reads the sieDO exports into `work/cne_balance_long.csv` and `work/cne_sector_long.csv`, and compares the matrix with the series (`work/cne_matrix_vs_series.csv`).
- `scripts/cne_values.py` (new): CNE value per model row and year, the conversion factors, and the check that the sector exports reproduce the series (`work/cne_sector_vs_series.csv`).
- `scripts/build_tables.py`: writes the demand, history, loss, refinery and candidate tables and `work/road_fuel_model.csv`, `work/rule_check.csv`.
- `scripts/build_gdp.py`: writes `gdp_basis.csv`.
- `scripts/write_sources.py`: writes `sources.csv` and `manual_downloads.csv`.
- `scripts/gates.py`: gates 2 to 4, the page check of every cited printed value, a second reading of every CNE value from the raw exports, and a check for machine paths in tracked files.
- `work/inventory_values.csv`: workbook, variant, A2 and B1 value of every row and year.
- `work/workbook_vs_compiled.csv`: every cell where the variants, A2 or B1 differ from their reference.
- `work/unsd_dr_long.csv`: UNSD balance values for 2018-2022 as printed.
- `work/cne_balance_long.csv` (new): CNE series values 2018-2022, TJ.
- `work/cne_sector_long.csv` (new): CNE sector, loss, own use and export values 2018-2024, physical units.
- `work/cne_matrix_vs_series.csv` (new): cells where the matrix and the series differ (none).
- `work/cne_sector_vs_series.csv` (new): the 175 aggregate cells of 2018-2022 rebuilt from the sector exports, all equal to the series.
- `work/road_fuel_model.csv`: road and rail fuel at the vehicle activity lower limits, 2018-2024.
- `work/rule_check.csv`: the electricity rule against the compiled values, 2023-2050.
