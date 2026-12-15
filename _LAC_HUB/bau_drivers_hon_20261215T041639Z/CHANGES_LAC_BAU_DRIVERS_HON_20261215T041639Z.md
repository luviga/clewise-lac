# LAC_BAU_DRIVERS Honduras: transport legs and growth parameters traced, no model change

Counts by class: `parameters.csv` 264 rows (243 national official, 21 international official); `transport_legs.csv` 141 rows (125 national official, 16 no source). Not yet sourced: 0. No model file, workbook, input table or config row changes.

In short: most vehicle values of the model come from one official study whose fleet is of 2019. With sourced legs, road fuel is 28 to 69 percent above the national balance, most plausibly because the registry counts more vehicles than are running. An official GDP path to 2046 was read. Households leaving wood move to LPG.

All files are in the job folder `_LAC_HUB/bau_drivers_hon_20261215T041639Z/`:

- `BRIEF_LAC_BAU_DRIVERS.md`: the brief, copied.
- `REPORT_LAC_BAU_DRIVERS_HON_20261215T041639Z.md`: results and gates.
- `GAPS_LAC_BAU_DRIVERS_HON_20261215T041639Z.md`: choices, missing values, limitation candidates, incidents.
- `CHANGES_LAC_BAU_DRIVERS_HON_20261215T041639Z.md`: this list.
- `PROGRESS.md`: steps done, for a restart.
- `parameters.csv`: GDP, population, households, electricity, cooking fuel and firewood values with sources.
- `transport_legs.csv`: every candidate and chosen value of each vehicle leg.
- `transport_bottom_up.csv`: road fuel by fuel and year with the model's legs, the chosen legs and the balance.
- `transport_bottom_up_detail.csv`: the chosen-leg estimate by class, with the legs that keep the model value.
- `model_inventory.csv`: classes, technologies and compiled fuel per km of the model.
- `firewood_check.csv`: households cooking with wood times use, beside the balance and the model row.
- `fleet_check.csv`: registry fleet beside the vehicles households own, a test only.
- `ephpm_cooking.csv`, `ephpm_vehicles.csv`: results computed from the household survey databases.
- `sources.csv`: 35 sources with URL and pages.
- `manual_downloads.csv`: 4 documents to download by hand.
- `scripts/`: the scripts that read the documents, build the tables and run the gates.
