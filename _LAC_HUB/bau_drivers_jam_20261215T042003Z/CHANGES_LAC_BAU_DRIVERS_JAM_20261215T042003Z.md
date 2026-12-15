# CHANGES LAC_BAU_DRIVERS Jamaica (JAM), stamp 20261215T042003Z

Counts by class: parameters.csv 113 national official, 13 international official, 1 no source, 1 not yet sourced; transport_legs.csv 31 national official, 44 international official, 8 no source, 4 not yet sourced.

No model file, workbook, input table or config row changed. Everything is in the job folder `_LAC_HUB/bau_drivers_jam_20261215T042003Z/`.

Main points for the reader:

- The sourced legs give road gasoline 35 to 56 percent above the balance and road diesel 31 to 50 percent below (2021 to 2024). The most plausible places are the 20,000 km a year of cars and the fuel split of light trucks.
- The transport model already gives 31.6 PJ of gasoline in 2021, while JAM_ENERGY holds 20.9 PJ from an older run.
- The official GDP path is newer than the one in the brief (November 2026): the rate to hold after 2029/30 is 1.5 percent.

Files:

- `BRIEF_LAC_BAU_DRIVERS.md`: the brief.
- `REPORT_LAC_BAU_DRIVERS_JAM_20261215T042003Z.md`: results and gates.
- `GAPS_LAC_BAU_DRIVERS_JAM_20261215T042003Z.md`: choices, missing sources, known-limitation candidates, incidents.
- `CHANGES_LAC_BAU_DRIVERS_JAM_20261215T042003Z.md`: this file.
- `PROGRESS.md`: log of the steps.
- `parameters.csv`: GDP, population, households, electricity, firewood and conversion values, one row per year or period.
- `transport_legs.csv`: every candidate for fleet, km a year, fuel per km, fuel split, occupancy and load, with the choice and its reason.
- `transport_bottom_up.csv`: road fuel with the model legs and with the chosen legs beside the balance, by fuel and year.
- `transport_bottom_up_by_class.csv`: the same estimate by vehicle class.
- `sources.csv`: the 42 documents read, with address, file and pages.
- `manual_downloads.csv`: 8 documents to obtain by hand and what each would settle.
- `scripts/`: download, reading, table building and gate scripts (`model_legs.py`, `build_legs.py`, `build_parameters.py`, `sources_data.py`, `gates.py`, `check_claims.py`, `check_printed.py`, `statin_get.py`, `pioj_get.py`, `totext.py`, `dump.py`, `dl.sh`).
