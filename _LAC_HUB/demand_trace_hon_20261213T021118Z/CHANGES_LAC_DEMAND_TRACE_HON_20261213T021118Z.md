# CHANGES LAC_DEMAND_TRACE Honduras (HON), stamp 20261213T021118Z

Counts by class: 0 sourced, 14 method recoverable, 43 unexplained (57 rows of `Demand_Projection`: 43 User defined, 10 Flat, 4 GDP coupling). History 2018-2024: 271 of 280 compared row-years match the national energy balances; 9 do not, in 6 rows. No model file, workbook, input table or config row changed; only this job folder is added.

Follow-up commit (source order): every international source is replaced by a national one. GDP from the central bank (Boletin Estadistico Edicion Especial 2025, Cuadro 105; Programa Monetario 2026-2027), population from the statistics institute (Proyecciones de Poblacion 2013-2050). World Bank GDP and population are dropped; the UN population file stays only to name the origin of the model's side-sheet population. Counts by class unchanged: 0 sourced, 14 method recoverable, 43 unexplained. Changed: the notes of 33 unexplained rows in `demand_basis.csv` (29 typed rows and the 4 GDP-coupled transport rows), the official values and source ids in `gdp_basis.csv`, the GDP-driven and population-driven proposals in `recalculation_candidates.csv` (central bank growth 3.75 percent in 2025, then 3.5 held; statistics institute population), `sources.csv` (15), `manual_downloads.csv` (3), REPORT sections 4, 7, 8 and 9, GAPS items 12, 14, 15 and 16.

## Files of the job folder

- `BRIEF_LAC_DEMAND_TRACE.md`: the brief, copied unchanged.
- `PROGRESS.md`: step log for a restart.
- `REPORT_LAC_DEMAND_TRACE_HON_20261213T021118Z.md`: results, counts, history, projection basis, losses, GDP basis, candidates, gates.
- `GAPS_LAC_DEMAND_TRACE_HON_20261213T021118Z.md`: judgement calls, documents not opened, known-limitation candidates, unchecked items, incidents.
- `CHANGES_LAC_DEMAND_TRACE_HON_20261213T021118Z.md`: this list.
- `demand_basis.csv`: one line per demand row (57): mode, rates, history result, class, rule, sources, 2024/2035/2050 values, fuel and kt CO2 eq.
- `loss_basis.csv`: model loss ratios 2018-2050 against the balance matrix losses and the published loss percentages.
- `gdp_basis.csv`: GDP growth, elasticities, km variation, `_GDP_Ref.xlsx` and the growth_formula sheet against the central bank GDP series and projection range and the statistics institute population projection.
- `sources.csv`: 15 sources (14 national official, 1 international kept only as the origin of the side-sheet population) with URL, file name and pages or tables.
- `manual_downloads.csv`: 3 documents that could not be fetched and what each would settle.
- `recalculation_candidates.csv`: 44 candidates ranked by 2050 emissions, with a plain method and proposed 2035 and 2050 values.
- `scripts/read_ben_matrix.py`: reads a balance matrix from the PDF word positions into a long table.
- `scripts/ben_canon.py`: maps the read matrices to plain row and fuel keys (`work/ben_canon.csv`).
- `scripts/history_check.py`: history check of every E5 row and year against the balances.
- `scripts/build_tables.py`: inventory, growth, classes, fuel and emissions, electricity rule check, `demand_basis.csv`, `loss_basis.csv`.
- `scripts/build_gdp.py`: `gdp_basis.csv` and the transport coupling check.
- `scripts/build_candidates.py`: `recalculation_candidates.csv`, road fuel check, electricity sum check.
- `scripts/write_sources.py`: `sources.csv` and `manual_downloads.csv`.
- `scripts/read_ine_population.py`: total population by year from the statistics institute projection (`work/ine_population.csv`).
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
- `work/bch_cuadro105_read_by_eye.csv`: central bank GDP and value added by activity at constant prices 2019-2025, read from the picture of Cuadro 105.
- `work/ine_population.csv`: statistics institute total population 2013-2030 and 2035-2050.
- `work/gates.py`: source and class gates.
- `work/pages.py`, `work/show.py`: helpers to find a phrase's PDF page and to print a read matrix.

Run order (Anaconda Python, each with `-I`): `read_ben_matrix.py` per edition, `ben_canon.py`, `history_check.py <clone root>`, `read_ine_population.py`, `build_tables.py <clone root>`, `build_gdp.py <clone root>`, `build_candidates.py`, `write_sources.py`, `work/gates.py`. `downloads/` stays out of Git.
