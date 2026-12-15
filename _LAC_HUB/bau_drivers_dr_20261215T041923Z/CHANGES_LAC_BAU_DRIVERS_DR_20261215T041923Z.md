# CHANGES LAC_BAU_DRIVERS Dominican Republic (DR), stamp 20261215T041923Z

Counts by class: transport legs 198 rows (171 national official, 17 international official, 10 no source), growth parameters 166 rows (129 national official, 33 international official, 3 not yet sourced, 1 no source). No model file, workbook, input table or configuration row changes.

Files of the job folder `_LAC_HUB/bau_drivers_dr_20261215T041923Z/`:

- `BRIEF_LAC_BAU_DRIVERS.md`: the brief, as received.
- `REPORT_LAC_BAU_DRIVERS_DR_20261215T041923Z.md`: results, bottom-up road fuel against the balance, growth paths, firewood, gates.
- `GAPS_LAC_BAU_DRIVERS_DR_20261215T041923Z.md`: choices and reasons, documents not opened, values without a source, known-limitation candidates.
- `CHANGES_LAC_BAU_DRIVERS_DR_20261215T041923Z.md`: this list.
- `PROGRESS.md`: steps done.
- `parameters.csv`: GDP, population, households, electricity and firewood, one row per value and year.
- `transport_legs.csv`: fleet, km a year, fuel per km, occupancy or load and fuel split by vehicle class, every candidate and the chosen one.
- `transport_bottom_up.csv`: road fuel by fuel and year with the model's legs and the chosen legs beside the balance.
- `sources.csv`: 34 sources with URL, file name and pages used.
- `manual_downloads.csv`: 15 documents to download by hand and what each would settle.
- `work/inventory_a1.csv`: vehicle classes and technologies of the model with fuel per km, activity and shares.
- `work/identity_demand.csv`: base-year demand against the sum of the legs.
- `work/road_fuel_compiled.csv`: road fuel of the compiled model by year to 2050.
- `work/model_growth_inputs.csv`: transport growth inputs of the model as they are.
- `work/energy_content.csv`: energy per litre implied by the ministry's fuel tables.
- `work/bottom_up_by_class.csv`: chosen legs estimate by class and fuel.
- `work/firewood.csv`: homes using wood times use per home beside the balance and the model row.
- `work/build_log.txt`, `work/gates_log.txt`: output of the table and gate scripts.
- `scripts/build_tables.py`, `scripts/write_sources.py`, `scripts/gates.py`: tables, source lists and gates.
- `scripts/pdf2txt.py`, `scripts/pgrep.py`, `scripts/html2txt.py`, `scripts/render.py`: reading aids for the downloaded documents.
