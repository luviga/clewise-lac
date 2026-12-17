# CHANGES LAC_BAU_DRIVERS CR (stamp 20261215T042026Z)

Counts by class: `parameters.csv` 147 rows (146 national official, 1 no source); `transport_legs.csv` 170 rows (152 national official, 18 no source), 96 chosen. 665 printed values cited, 665 read on the cited page. 22 sources, all national official.

No model file, workbook, input table or config row changed.

Main results: with sourced legs, 2022 road diesel is 2.6 percent above the national balance (28.5 percent above with the model's legs) and gasoline 11.1 percent below (2.2 percent below with the model's legs). Official GDP growth runs to 2031 and 3.7 percent is held after. Households leaving firewood move to LPG.

Files of the job folder (downloads/ is not tracked):

- BRIEF_LAC_BAU_DRIVERS.md: copy of the brief.
- PROGRESS.md: step log.
- REPORT_LAC_BAU_DRIVERS_CR_20261215T042026Z.md: results and gates.
- GAPS_LAC_BAU_DRIVERS_CR_20261215T042026Z.md: choices, unopened documents, missing values, known-limitation candidates.
- CHANGES_LAC_BAU_DRIVERS_CR_20261215T042026Z.md: this list.
- parameters.csv: GDP, population, households, electricity, firewood and energy content values with their sources.
- transport_legs.csv: every candidate for fleet, km, fuel split, fuel per km, occupancy and load, with the chosen one marked.
- transport_bottom_up.csv: road fuel with the model's and the chosen legs beside the balance, 2021 to 2024.
- transport_bottom_up_by_class.csv: the same road fuel by vehicle class.
- sources.csv: the 22 documents cited.
- manual_downloads.csv: ten documents that could not be opened and what each would settle.
- model_inventory.csv: the model's legs, fuel per km in 2021, 2030 and 2050 and shares, by technology.
- identity_check.csv: the two identities of step A1.
- gdp_cells.csv: the model cells that hold GDP and what replaces them.
- gdp_model_against_sourced.csv: the model's transport growth inputs as they are, beside the sourced GDP growth.
- firewood_check.csv: dwellings times use beside the balance and the model row.
- value_check.csv: result of the page check for each printed value.
- scripts/build.py: builds every table.
- scripts/check_values.py: checks printed values, classes, reasons and sources.
- scripts/explore.py, scripts/find_values.py: first reading of the compiled files and workbooks.
- scripts/pdfgrep.py, scripts/pdfpage.py: search and print pages of the downloaded documents.
