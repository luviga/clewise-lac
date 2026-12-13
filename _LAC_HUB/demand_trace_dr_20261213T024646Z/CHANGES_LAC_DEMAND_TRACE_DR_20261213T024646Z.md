# CHANGES LAC_DEMAND_TRACE Dominican Republic (DR), stamp 20261213T024646Z

Counts by class: 16 method recoverable, 38 unexplained, 0 sourced (54 rows of RD_ENERGY `Demand_Projection`: 34 User defined, 15 Flat, 5 GDP coupling). No model file, workbook, input table or configuration row changed.

Files of the job folder `_LAC_HUB/demand_trace_dr_20261213T024646Z/`:

- `BRIEF_LAC_DEMAND_TRACE.md`: copy of the brief.
- `PROGRESS.md`: step log of the job.
- `REPORT_LAC_DEMAND_TRACE_DR_20261213T024646Z.md`: counts, history check, projection basis, losses, GDP basis, refinery note, candidates, gates.
- `GAPS_LAC_DEMAND_TRACE_DR_20261213T024646Z.md`: judgement calls, documents not opened, known-limitation candidates, unchecked items, incidents.
- `CHANGES_LAC_DEMAND_TRACE_DR_20261213T024646Z.md`: this list.
- `demand_basis.csv`: one line per workbook row with mode, rates, history result, class, rule, sources, 2024/2035/2050 values, fuel and kt CO2 eq.
- `loss_basis.csv`: transmission and distribution ratios 2018-2050 against the operator, PEN and UNSD loss figures.
- `gdp_basis.csv`: GDP growth, elasticities and distance changes of the GDP coupling, and the `_GDP_Ref.xlsx` sheets, against BCRD and the finance ministry.
- `hydrocarbon_chain.csv`: refinery limits, crude input and exports of the model against UNSD and the PEN refinery yield.
- `recalculation_candidates.csv`: unexplained rows and loss steps ranked by 2050 kt CO2 eq, with a plain method and proposed 2035 and 2050 values.
- `sources.csv`: the nine cited documents with URL, file and pages.
- `manual_downloads.csv`: four documents to fetch by hand (CNE matrix and series, SieLAC matrix, CNE document library).
- `scripts/inventory.py`: workbook against A2 and B1 compiled demand; writes `work/inventory_values.csv` and `work/workbook_vs_compiled.csv`.
- `scripts/read_unsd.py`: reads the Dominican Republic pages of the UNSD balances into `work/unsd_dr_long.csv`.
- `scripts/build_tables.py`: writes the demand, loss, refinery and candidate tables and `work/history_check_long.csv`, `work/road_fuel_model.csv`, `work/rule_check.csv`.
- `scripts/build_gdp.py`: writes `gdp_basis.csv`.
- `scripts/write_sources.py`: writes `sources.csv` and `manual_downloads.csv`.
- `scripts/gates.py`: gates 2 to 4 and the page check of every cited printed value.
- `work/inventory_values.csv`: workbook, variant, A2 and B1 value of every row and year.
- `work/workbook_vs_compiled.csv`: every cell where the variants, A2 or B1 differ from their reference.
- `work/unsd_dr_long.csv`: UNSD balance values for 2018-2022 as printed.
- `work/history_check_long.csv`: the 129 history checks.
- `work/road_fuel_model.csv`: road and rail fuel at the vehicle activity lower limits, 2018-2024.
- `work/rule_check.csv`: the electricity rule against the compiled values, 2023-2050.
