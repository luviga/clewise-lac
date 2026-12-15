# CHANGES LAC_BAU_DRIVERS REG

Counts by class in `parameters.csv`: 35 rows, 21 international official, 9 national official, 5 literature, 0 no source, 0 not yet sourced. 38 sources, 172 cited places, 172 pages opened.

No model file, workbook, input table or config row changed. All files are new and sit in `_LAC_HUB/bau_drivers_reg_20261215T041702Z/`.

- `parameters.csv`: the chosen value, range, source, page and reason of every shared parameter.
- `candidates.csv`: every estimate read, chosen or not, and the origin of the values that repeat across the models.
- `sources.csv`: the 38 documents cited, with URL and pages used.
- `manual_downloads.csv`: 10 documents that a person would have to open, and what each would settle.
- `firewood_calc.csv`: wood per household worked out step by step from printed tables.
- `page_check.csv`: for every citation, the page and whether the value was found on it.
- `REPORT_LAC_BAU_DRIVERS_REG_20261215T041702Z.md`: results, gates and the search list.
- `GAPS_LAC_BAU_DRIVERS_REG_20261215T041702Z.md`: choices, documents not opened, limitation candidates.
- `CHANGES_LAC_BAU_DRIVERS_REG_20261215T041702Z.md`: this list.
- `PROGRESS.md`: state of the job after each step.
- `BRIEF_LAC_BAU_DRIVERS.md`: copy of the brief.
- `scripts/fetch.py`, `scripts/cepal.py`: download a document into `downloads/`, which Git ignores.
- `scripts/find.py`, `scripts/page.py`: search and print PDF pages.
- `scripts/scan_workbooks.py`: reads the notes of the model workbooks for leads.
- `scripts/firewood_calc.py`: writes `firewood_calc.csv`.
- `scripts/source_list.py`, `scripts/build_tables.py`: write the other tables and check every citation on its page.
- `scripts/compare_c2.py`: transport growth with the typed and the sourced elasticities.
