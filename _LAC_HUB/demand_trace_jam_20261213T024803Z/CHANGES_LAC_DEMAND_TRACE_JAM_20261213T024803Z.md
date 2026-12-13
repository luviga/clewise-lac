# CHANGES LAC_DEMAND_TRACE Jamaica (JAM), stamp 20261213T024803Z

Counts by class: 120 demand rows (92 JAM_ENERGY, 28 JAM_TRANSPORT); 0 sourced, 45 method recoverable, 75 unexplained. History 2021-2023: 58 rows match the national energy balance, 18 do not, the rest have no balance row. Grid losses: model 21.3 percent of input against 26.8 to 28.4 percent of net generation published by JPS for 2021-2024. No model value changed.

Follow-up on source order: the one international source (World Bank calendar-year GDP growth, a comparison column of gdp_basis.csv) is replaced by the Statistical Institute of Jamaica (annual GDP table 50 for 2016-2023, fourth-quarter news releases for 2024 and 2025), and STATIN's fiscal-year value added (quarterly table 56) is added as a second check. Sources: 17, all national official, 0 international. Counts by class unchanged: 0 sourced, 45 method recoverable, 75 unexplained.

Files of the job folder `_LAC_HUB/demand_trace_jam_20261213T024803Z/` (only this folder is added):

- `BRIEF_LAC_DEMAND_TRACE.md`: copy of the brief.
- `PROGRESS.md`: step log for a restart.
- `REPORT_LAC_DEMAND_TRACE_JAM_20261213T024803Z.md`: findings, history check, losses, GDP, refinery note, candidates, gates.
- `GAPS_LAC_DEMAND_TRACE_JAM_20261213T024803Z.md`: judgement calls, unopened documents, known-limitation candidates, incidents.
- `CHANGES_LAC_DEMAND_TRACE_JAM_20261213T024803Z.md`: this list.
- `demand_basis.csv`: one line per demand row of both models: mode, rates, history check, class, rule, sources, 2024/2035/2050 values, fuel and kt CO2e.
- `loss_basis.csv`: model loss ratios against JPS losses and the balance's T&D losses, 2018-2024 and the held years.
- `gdp_basis.csv`: transport GDP column and elasticities against the Fiscal Policy Papers, with STATIN calendar-year and fiscal-year growth for comparison; `_GDP_Ref.xlsx` and the unused JAM_ENERGY GDP column.
- `hydrocarbon_chain.csv`: refinery output, imports, re-exports and domestic use of the balance against REF_* limits and export demands, 2021-2024.
- `recalculation_candidates.csv`: unexplained rows and the loss step ranked by 2050 kt CO2e, with a method from official sources and proposed 2035 and 2050 values.
- `sources.csv`: 17 national official sources with URL, download file and pages or tables.
- `manual_downloads.csv`: 2 documents to fetch by hand.
- `scripts/peek.py`: prints workbook sheets and headers.
- `scripts/dump_rows.py`: prints each demand row with yearly growth (work/rows_*.txt).
- `scripts/compare_compiled.py`: workbook variants against A2 and B1 BAU demand (work/compare_*.csv).
- `scripts/render.py`: renders PDF pages to images for reading by eye.
- `scripts/read_balance.py`: reads a balance page into work/balance_<year>.csv by word coordinates.
- `scripts/pivot_balance.py`: prints the parsed balances as tables (work/balance_pivot.txt).
- `scripts/ratios.py`: model value over balance cell for every row and year (work/ratios.csv).
- `scripts/index_paths.py`: groups rows that share one projection index.
- `scripts/build_tables.py`: writes demand_basis.csv.
- `scripts/build_other.py`: writes loss_basis.csv, gdp_basis.csv, hydrocarbon_chain.csv.
- `scripts/build_candidates.py`: writes recalculation_candidates.csv, sources.csv, manual_downloads.csv.
- `scripts/gates.py`: gates 2 to 4, with a count of international sources.
- `scripts/statin_postback.py`: opens a STATIN GDP table through the page's postback and saves the page.
- `scripts/statin_press_search.py`: lists STATIN news releases of one type and month through the page's search.
- `scripts/read_statin.py`: reads the saved STATIN tables into work/statin_gdp.csv.
- `work/balance_2020.csv` to `work/balance_2024.csv`: parsed balance matrices (kBOE).
- `work/balance_pivot.txt`, `work/ratios.csv`, `work/compare_JAM_ENERGY.csv`, `work/compare_JAM_TRANSPORT.csv`, `work/rows_JAM_ENERGY.txt`, `work/rows_JAM_TRANSPORT.txt`, `work/statin_gdp.csv`: intermediate tables.

Not committed: `downloads/` (ignored by the repository) and `work/img/` (page images of the documents).
