# CHANGES LAC_BAU_DRIVERS ECU (stamp 20261215T042028Z)

Counts by class. parameters.csv: 191 national official, 3 no source. transport_legs.csv: 379 national official, 4 international official, 13 no source, 17 not yet sourced. Cited values: 574, all read on their page.

Growth parameters are complete from national sources. The road legs are not: km a year and fuel per km are missing for private cars, SUVs, pickups, motorcycles and most trucks, so the bottom-up covers 2.6 percent of gasoline and 8.9 percent of diesel vehicles in 2025. GAPS opens with the decision this needs.

No model file changed. New files, all in the job folder:

- `REPORT_LAC_BAU_DRIVERS_ECU_20261215T042028Z.md`: results and gates.
- `GAPS_LAC_BAU_DRIVERS_ECU_20261215T042028Z.md`: choices, missing sources, limitations.
- `CHANGES_LAC_BAU_DRIVERS_ECU_20261215T042028Z.md`: this list.
- `PROGRESS.md`: state of the job after each step.
- `BRIEF_LAC_BAU_DRIVERS.md`: copy of the brief.
- `parameters.csv`: GDP, population, households, cooking fuel, electricity, factors.
- `transport_legs.csv`: every candidate value by class and leg, with the choice.
- `transport_bottom_up.csv`: road fuel by fuel and year beside the model rows and the balance.
- `transport_class_check.csv`: buses and taxis beside the balance's own split by vehicle type.
- `firewood_check.csv`: census households, balance firewood and the model row.
- `fleet_registered.csv`: registered vehicles by class, fuel and service, 2021 to 2025.
- `balance_road.csv`: road, industry and residential rows of the balance, 2021 to 2025.
- `sources.csv`: 19 sources with URL and pages.
- `manual_downloads.csv`: 9 documents to download by hand.
- `scripts/`: `fleet.py`, `balance.py`, `build_parameters.py`, `build_transport.py` and `gates.py` make and check the tables; `inventory.py`, `gdp_scan.py`, `pdf_text.py` and `show_sheet.py` are readers.
