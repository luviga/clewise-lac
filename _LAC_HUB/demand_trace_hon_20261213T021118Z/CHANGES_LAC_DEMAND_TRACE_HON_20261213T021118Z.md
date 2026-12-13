# CHANGES LAC_DEMAND_TRACE Honduras (HON), stamp 20261213T021118Z

Counts by class: 0 sourced, 14 method recoverable, 43 unexplained (57 rows of `Demand_Projection`: 43 User defined, 10 Flat, 4 GDP coupling). History 2018-2024: 271 of 280 compared row-years match the national energy balances; 9 do not, in 6 rows. No model file, workbook, input table or config row changed; only this job folder is added.

## Files of the job folder

- `BRIEF_LAC_DEMAND_TRACE.md`: the brief, copied unchanged.
- `PROGRESS.md`: step log for a restart.
- `REPORT_LAC_DEMAND_TRACE_HON_20261213T021118Z.md`: results, counts, history, projection basis, losses, GDP basis, candidates, gates.
- `GAPS_LAC_DEMAND_TRACE_HON_20261213T021118Z.md`: judgement calls, documents not opened, known-limitation candidates, unchecked items, incidents.
- `CHANGES_LAC_DEMAND_TRACE_HON_20261213T021118Z.md`: this list.
- `demand_basis.csv`: one line per demand row (57): mode, rates, history result, class, rule, sources, 2024/2035/2050 values, fuel and kt CO2 eq.
- `loss_basis.csv`: model loss ratios 2018-2050 against the balance matrix losses and the published loss percentages.
- `gdp_basis.csv`: GDP growth, elasticities, km variation, `_GDP_Ref.xlsx` and the growth_formula sheet against World Bank and UN series.
- `sources.csv`: 14 official sources with URL, file name and pages or tables.
- `manual_downloads.csv`: 5 documents that could not be fetched and what each would settle.
- `recalculation_candidates.csv`: 44 candidates ranked by 2050 emissions, with a plain method and proposed 2035 and 2050 values.
- `scripts/read_ben_matrix.py`: reads a balance matrix from the PDF word positions into a long table.
- `scripts/ben_canon.py`: maps the read matrices to plain row and fuel keys (`work/ben_canon.csv`).
- `scripts/history_check.py`: history check of every E5 row and year against the balances.
- `scripts/build_tables.py`: inventory, growth, classes, fuel and emissions, electricity rule check, `demand_basis.csv`, `loss_basis.csv`.
- `scripts/build_gdp.py`: `gdp_basis.csv` and the transport coupling check.
- `scripts/build_candidates.py`: `recalculation_candidates.csv`, road fuel check, electricity sum check.
- `scripts/write_sources.py`: `sources.csv` and `manual_downloads.csv`.
- `work/ben2018_matrix.csv`, `work/ben2020_matrix.csv` to `work/ben2025_matrix.csv`: matrices as read from the PDFs.
- `work/ben2019_matrix_read_by_eye.csv`: the 2019 matrix cells read from the picture.
- `work/ben_overrides.csv`: five cells checked on the rendered page.
- `work/ben_canon.csv`: all read cells with plain keys.
- `work/history_check_long.csv`: model against balance, one line per row and year.
- `work/inventory_values.csv`: workbook and compiled values of every demand row and year.
- `work/workbook_vs_compiled.csv`: workbook against compiled and against the two workbook variants.
- `work/ele_rule_check.csv`: the electricity rule against the compiled values 2025-2050.
- `work/electricity_sum_check.csv`: model final electricity against the balance, 2018-2024.
- `work/road_fuel_model.csv`, `work/road_fuel_check.csv`: road fuel at the vehicle activity floors against the balance.
- `work/gdp_coupling_check.csv`: transport demands recomputed with the compiler rule.
- `work/check_2025.csv`: first projected year against the 2025 balance (information).
- `work/gates.py`: source and class gates.
- `work/pages.py`, `work/show.py`: helpers to find a phrase's PDF page and to print a read matrix.

Run order (Anaconda Python, each with `-I`): `read_ben_matrix.py` per edition, `ben_canon.py`, `history_check.py <clone root>`, `build_tables.py <clone root>`, `build_gdp.py <clone root>`, `build_candidates.py`, `write_sources.py`, `work/gates.py`. `downloads/` stays out of Git.
