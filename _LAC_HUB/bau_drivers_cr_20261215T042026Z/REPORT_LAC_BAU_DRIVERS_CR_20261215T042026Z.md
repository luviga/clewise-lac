# REPORT LAC_BAU_DRIVERS CR (stamp 20261215T042026Z)

Pull request: PRNUM (draft).

Model: CR_ENERGY, base year 2021, BAU compiled files on `main` after the six LAC_DEMAND_TRACE merges. The start tree is the one the brief expects. No model file, workbook, input table or config row changed. Tools: Python 3.11.7, pandas 2.1.4, openpyxl 3.0.10, git 2.49.0, GitHub CLI 2.107.0.

## Main results

- National official sources give the fleet, the distance and the fuel split of all eight road classes, and the gasoline and diesel use per km. Average passengers on board of buses and average truck load have no national source.
- With the sourced legs, 2022 road diesel is 35.3 PJ against 34.4 PJ in the balance (2.6 percent above). With the model's legs it is 44.3 PJ (28.5 percent above).
- With the sourced legs, 2022 gasoline is 38.7 PJ against 43.5 PJ (11.1 percent below). With the model's legs it is 42.6 PJ (2.2 percent below).
- The official GDP path runs to 2031 (3.7 percent), and that rate is held to 2050.
- Households leaving firewood move to LPG: from 2019 to 2025 the wood share fell from 3.99 to 2.13 percent of dwellings, the gas share rose from 45.8 to 51.6 percent and the electricity share fell from 49.7 to 45.8 percent.

## Central values

| Parameter | Central value | Source |
|---|---|---|
| Real GDP growth, observed | 8.2 (2021), 5.5, 4.8, 4.1, 4.6 (2025) percent | finance ministry, framework of September 2026, p.63, central bank data |
| Real GDP growth, projected | 3.2 (2026), 3.3, 3.6 (2028) | central bank, October 2026, p.1 |
| | 3.6 (2029), 3.8, 3.7 (2031), then 3.7 held | finance ministry, September 2026, p.56 |
| Population | 5,077,667 (2021), 5,303,115 (2030), peak 5,439,639 (2044), 5,405,872 (2050) | statistics institute, projection of July 2024 |
| Persons per household | 3.09 (2021), 3.00, 2.94, 2.91, 2.8 (2025) | statistics institute, household survey |
| Electricity sales, medium case | 11,598 GWh (2024), 13,695 (2030), 16,327 (2040), then 1.2 percent a year held | ICE generation expansion plan 2024-2040, p.77 and 78 |
| Electricity sales in 2040, low and high | 14,544 and 17,575 GWh; 0.6 and 1.4 percent held | same |
| Firewood use per dwelling that uses wood | 2,350.6 kg a year (195.88 kg a month) | national residential survey of 2018, p.89 |
| Heating value of firewood | 18.18 MJ per kg | 2022 balance, p.43 |
| Transport elasticity | none printed in the national plans read | regional table |

Low and high stay empty where the publisher prints none.

## Step A1: the model

- The four road transport demands equal the sum of fleet times occupancy or load times km (plus the rail rows) within 0.001 percent: 4.4422, 21.6513, 19.5769 and 7.8414.
- Road fuel in 2021 at the model's activity floors is 41.65 PJ diesel, 40.69 PJ gasoline, 0.87 PJ LPG and 0.05 PJ electricity. Rebuilt from fleet, km, share and fuel per km it is the same within 0.16 percent.
- The compiled fuel per km comes from sheet `Transport` of `A-O_AR_Projections.xlsx`, where every gasoline and diesel value agrees. The base-year sheet differs from the compiled file for SUV diesel (2.3757 against 2.9131), heavy freight diesel hybrid (0.48 against 2.21 for each fuel), heavy freight natural gas (0.6048 against 2.7846) and, by rounding, SUV LPG (1.9844 against 1.98).
- Passenger rail and freight rail hold placeholders and are left out of the road estimate.

## Legs chosen

Fleet is for 2021; 2022 to 2025 are in `transport_legs.csv`. Fuel per km is diesel or gasoline in MJ per km.

| Class | Fleet, model | Fleet, chosen | km, model | km, chosen | Fuel per km, model | Fuel per km, chosen |
|---|---|---|---|---|---|---|
| Microbuses | 5,480 | 12,574 | 32,843 | 28,586 | diesel 12.78 | diesel 4.47 |
| Buses | 4,400 | 4,992 | 58,999 | 58,999 | diesel 2.61 | diesel 15.01 |
| Taxis | 11,647 | 10,005 | 46,880 | 46,880 | diesel 3.99, gasoline 4.23 | diesel 2.67, gasoline 2.51 |
| Motorcycles | 433,719 | 306,160 | 7,413 | 7,413 | gasoline 1.26 | gasoline 1.70 |
| Sedans | 551,681 | 760,229 | 12,095 | 12,095 | diesel 3.03, gasoline 3.03 | diesel 2.63, gasoline 2.48 |
| SUVs | 483,562 | 258,559 | 12,095 | 12,095 | diesel 2.91, gasoline 3.45 | diesel 3.03, gasoline 2.86 |
| Heavy freight | 48,072 | 42,914 | 26,979 | 31,944 | diesel 13.61 | diesel 12.30 |
| Light freight | 229,267 | 207,131 | 15,455 | 15,455 | diesel 5.29, gasoline 4.25 | diesel 3.25, gasoline 3.06 |

- Fleet: statistics institute yearbooks, transport ministry count of vehicles in circulation (those that paid the yearly insurance and circulation duty), not registered vehicles. The registry's "automobile" holds sedans and SUVs, split by the 2013 transport survey. Its "buses" holds buses and microbuses, split by the 2021 inspections.
- km: technical inspection yearbook 2021, from odometer readings. The model's distances are those of this yearbook to the unit. The two classes that group several printed types take a weighted mean.
- Fuel split: technical inspection yearbook 2021, vehicles by type and fuel.
- Fuel per km: energy ministry transport survey 2013 (km per gallon, p.36), except buses, where the regulator's 0.42 litres per km applies. The 2022 balance prints litres and terajoules, which give 35.74 MJ per litre of diesel and 33.66 of gasoline.
- Occupancy: the same survey prints 1.5 for cars, 1.6 for jeeps, 1.1 for motorcycles and 1.2 for taxis (model: 1.4, 1.5, 1.1 and 1.1).

No source: passengers on board of buses and microbuses (model 11.2 and 4.6365), load of heavy and light freight (13.737 and 2.213 t), and fuel per km of LPG, hybrid and electric vehicles other than buses. They are left to the regional table. The 2013 survey prints 11.16 t and 1.86 t as average capacity, so they are not loads.

## Step A3: road fuel against the balance (PJ)

| Fuel | Year | Model legs | Chosen legs | Balance | Model minus balance | Chosen minus balance |
|---|---|---|---|---|---|---|
| Diesel | 2021 | 41.65 | 33.63 | not opened | | |
| Diesel | 2022 | 44.26 | 35.32 | 34.44 | +9.82 (+28.5%) | +0.88 (+2.6%) |
| Diesel | 2023 | 43.99 | 35.21 | not opened | | |
| Diesel | 2024 | 44.86 | 37.14 | not opened | | |
| Gasoline | 2021 | 40.69 | 36.18 | not opened | | |
| Gasoline | 2022 | 42.56 | 38.67 | 43.50 | -0.94 (-2.2%) | -4.83 (-11.1%) |
| Gasoline | 2023 | 42.08 | 38.57 | not opened | | |
| Gasoline | 2024 | 42.84 | 41.57 | not opened | | |
| LPG | 2021 | 0.87 | 0.14 | not opened | | |
| LPG | 2022 | 0.92 | 0.15 | 1.45 | -0.53 (-36.6%) | -1.30 (-89.9%) |
| LPG | 2023 | 0.92 | 0.15 | not opened | | |
| LPG | 2024 | 0.94 | 0.16 | not opened | | |

The balance prints terajoules, so no conversion applies. Road electricity is 0.05 PJ with the model's legs and 0.01 with the chosen legs; the balance prints zero. Each year uses its own fleet, with km and fuel split held at 2021 and fuel per km held at 2013 (buses 2015). No leg was changed to match a balance.

Where the difference most plausibly sits:

- Gasoline: the distance of cars. Cars and SUVs burn 30.2 of the 38.7 PJ. The 2021 distance (12,095 km) reflects the travel restrictions of 2020 and 2021, and the same yearbook series prints 14,773 km for 2018. A distance of about 14,000 km would cover the whole 4.8 PJ. Fuel per km may add to it: the 2013 values are what drivers declared, and they match the 13 to 14 km per litre the energy plan gives for new imported cars.
- Diesel: the sum is close, but the classes are not independent checks. The heavy freight distance matters most: with rigid trucks only (26,979 km) diesel would be 32.6 PJ, 5.5 percent below the balance. The balance also leaves 5.50 PJ of diesel under uses not identified.
- LPG: the count of LPG vehicles. The inspections of 2021 show 3,874 vehicles on LPG or LPG and gasoline, while the balance sells 56.6 million litres to transport, about 14,600 litres per vehicle.
- The model's diesel excess sits in light freight (14.1 against 7.7 PJ) and SUVs (6.6 against 1.0 PJ).

## Step B1: GDP

The observed series is the revised one with reference year 2022. Its 2020 to 2024 rates average 3.7 percent, the average the central bank prints in its 2025 annual report. The last official year is 2031, at 3.7 percent.

| Year | Model | Sourced |
|---|---|---|
| 2022 | 4.551 | 5.5 |
| 2023 | 5.112 | 4.8 |
| 2024 | 4.321 | 4.1 |
| 2025 | 3.443 | 4.6 |
| 2026 | 3.434 | 3.2 |
| 2027 | 3.536 | 3.3 |
| 2028 | 3.529 | 3.6 |
| 2029 | 3.509 | 3.6 |
| 2030 | 3.5 | 3.8 |
| 2031 to 2050 | 3.5 | 3.7 |

Cells to replace (`gdp_cells.csv`): column Variation_GDP of `A-Xtra_Projections.xlsx`, which drives the four transport demands, and sheet GDP of `_GDP_Ref.xlsx`, which only divides costs by GDP and is not Costa Rica data. `NDC_CR_20250623.xlsx` holds a copy that no script names.

## Steps B2 and B3

- Population: one national projection, year by year to 2100. It peaks in 2044 and falls after. Household numbers are observed only (2021 to 2025); no official household projection was read.
- Electricity: the plan prints sales, transmission and generation. The table takes sales, medium case, which is the national total without a sector split. The plan adds a separate scenario for faster electric mobility and distributed generation; it is not in the table.

## Step B4: firewood

| Year | Dwellings cooking mainly with wood or charcoal | Wood share % | Gas share % | Electricity share % | Dwellings times use, PJ | Balance, PJ |
|---|---|---|---|---|---|---|
| 2018 | | | | | | 2.45 residential |
| 2019 | 62,982 | 3.99 | 45.76 | 49.73 | 2.69 | |
| 2020 | 65,758 | 4.16 | 47.11 | 48.27 | 2.81 | |
| 2021 | 64,455 | 3.91 | 48.16 | 47.38 | 2.75 | |
| 2022 | 59,796 | 3.47 | 48.13 | 48.02 | 2.56 | 3.71, all uses, not identified |
| 2023 | 54,413 | 3.06 | 48.92 | 47.59 | 2.33 | |
| 2024 | 45,820 | 2.53 | 50.08 | 47.02 | 1.96 | |
| 2025 | 39,884 | 2.13 | 51.64 | 45.82 | 1.70 | |

- The model has no firewood demand above zero. Dwellings times use gives 2.75 PJ in the base year. The 2019 result is 10 percent above the residential firewood of the 2018 balance.
- LPG: wood lost 1.9 points and electricity 3.9 points between 2019 and 2025, and gas gained 5.9. The net gain is all LPG. The survey compares totals and does not follow single households.
- Use per dwelling fell from 306.81 kg a month in the 2012 survey to 195.88 in the 2018 survey.

## Gates

1. `git status --short` shows only the job folder: pass.
2. One class per row: parameters.csv 147 rows (146 national official, 1 no source); transport_legs.csv 170 rows (152 national official, 18 no source). 96 legs are chosen, each with a reason and none chosen twice: pass.
3. 665 cited printed values, 665 found on the cited page (`value_check.csv`), counts equal. 22 sources, all cited, all with a URL, all in downloads: pass.
4. No internal file, CLG page or repository in sources.csv: pass.
5. Both identities hold (numbers above); no leg was changed to match a balance: pass.
6. `git diff --check` clean: pass.
