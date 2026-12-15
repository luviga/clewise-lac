# CHANGES LAC_BAU_DRIVERS Guatemala

No model file, workbook, input table or config row changes. The pull request adds one job folder.

| Table | national official | international official | no source | not yet sourced |
|---|---|---|---|---|
| parameters.csv (150 rows) | 146 | 2 | 2 | 0 |
| transport_legs.csv (82 rows) | 34 | 19 | 19 | 10 |

Point for review: with the sourced legs, road gasoline is about twice the balance. The distance of cars and pick-ups (14,900 km a year, a Mexican value applied by CEPAL) causes it. See REPORT and GAPS.

- `BRIEF_LAC_BAU_DRIVERS.md`: the brief of this job.
- `PROGRESS.md`: progress notes for a restart.
- `REPORT_LAC_BAU_DRIVERS_GUA_20261215T041553Z.md`: results, differences against the balance, gates.
- `GAPS_LAC_BAU_DRIVERS_GUA_20261215T041553Z.md`: choices, documents not opened, known-limitation candidates.
- `CHANGES_LAC_BAU_DRIVERS_GUA_20261215T041553Z.md`: this list.
- `parameters.csv`: GDP, population, households, electricity, cooking fuel: one row per parameter and year.
- `parameter_candidates.csv`: values read and not chosen.
- `transport_legs.csv`: fleet, km, fuel per km, occupancy or load and fuel split by class: model value, candidates, choice.
- `transport_inventory.csv`: every vehicle technology of the model: fuel, fuel per km in 2018, 2030 and 2050, share of class activity.
- `transport_bottom_up.csv`: road fuel by fuel and year with the model legs and the chosen legs, beside the balance.
- `transport_bottom_up_detail.csv`: the same by vehicle technology, with the origin of each leg.
- `firewood_table.csv`: households cooking with wood beside the balance and the model row.
- `gdp_inputs_in_model.csv`: workbooks that hold GDP values, what reads them, what replaces them.
- `sources.csv`: 34 sources with URL, file and pages.
- `manual_downloads.csv`: 15 documents to download by hand and what each would settle.
- `work/survey_cooking_fuel.csv`: weighted shares by survey, area and fuel.
- `scripts/`: build_transport.py, build_parameters.py, build_sources.py, surveys.py and gates.py make and check the tables; dump.py, grep_pdf.py, pages.py, render.py and unsd.py read documents.
