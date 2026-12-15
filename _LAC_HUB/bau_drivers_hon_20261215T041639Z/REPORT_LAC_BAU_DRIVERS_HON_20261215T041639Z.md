# REPORT LAC_BAU_DRIVERS Honduras (HON), stamp 20261215T041639Z

Pull request: #41 (draft). Branch `job/drivers-hon` from `origin/main`, the six demand trace merges; the start tree matched the brief. No model file, workbook, input table or config row changed.

Tools: Python 3.11.7 with pandas 2.1.4 and openpyxl 3.0.10, GitHub CLI 2.107.0, Git 2.49.0. PDF and SPSS readers were installed in the job's own virtual environment.

## 1. Main results

1. The origin of most Honduras vehicle values is an official document: the energy secretariat's study on electromobility (SEN-ELECTROMOV, Tabla 1). It prints the motorcycle, pick-up, bus, minibus and taxi fleets and the fuel per km the model holds. Its fleet is of 2019; the model labels it 2018.
2. With sourced legs, bottom-up road fuel is above the national balance in every year: 29.0 percent in 2018 and 32.1 percent in 2025. With the model's legs it goes from 12.8 percent above (2018) to 23.2 percent below (2025).
3. The gap most plausibly sits in the fleet. The registry counts 1.5 to 1.9 times the cars and motorcycles that households say they own.
4. The finance ministry's framework for 2027 to 2030 could be opened. It gives an official GDP path to 2046.
5. Households leaving wood move to LPG. From 2018 to 2025 wood lost 15.3 points as main cooking fuel, LPG gained 16.3, and electricity did not change.
6. These legs have no national source: km of buses and taxis, fuel per km of trucks, load of trucks, fuel split of trucks, and everything on tourism buses.

## 2. Central values in short

| Parameter | Central value | Source |
|---|---|---|
| GDP growth, observed | 3.8 (2018), 2.6, -9.0, 12.6, 4.1, 3.6, 3.6, 3.8 percent (2025) | BCH-HC2018-2020 p.15; BCH-BE2025 Cuadro 105 |
| GDP growth, projected | 3.5 (2026), 3.7, 3.9, 3.9, 3.8 (2030), 3.9 (2031), then 3.9 to 2046; held to 2050 | SEFIN-MMFMP2027-2030 p.84 and p.87 |
| GDP range | 3.0 to 4.0 percent, 2026 to 2030 | same, p.62 |
| Population | 9.01 million (2018), 10.04 (2025), 10.77 (2030), 11.46 (2035), 13.30 (2050) | INE-TOMO9 |
| Households | 2.15 million (2018), 2.78 (2025), 2.99 (2026); projected 3.08 (2030), 4.70 (2050) | INE housing tables; SEN-PROSP-F1 p.8 |
| Electricity demand growth | 3.90 percent (2025), 3.65, 3.27, 3.68, 3.61, 3.25 (2030) to 3.05 (2040); 3.05 held to 2050 | ODS-PIEG2026-ANX Tabla C-2 |
| Wood use | 2.52 kg per person a day in households that cook with wood | SEN-BEN2025 p.47 |
| Energy in firewood | 15.07 GJ per tonne | SEN-BEN2025 p.49 and p.51 |

Pages are PDF pages. All 264 rows are in `parameters.csv`.

## 3. Transport legs

### Inventory and identities (step A1)

- Base-year demand equals the sum of fleet times occupancy times km in all four demands: 19.502756 and 14.214309 Gpkm (private, public), 7.211592 and 1.201932 Gtkm (heavy, light). Workbook, compiled file and sum agree to six decimals.
- Fleet times km times fuel split times compiled fuel per km gives 31.37 PJ gasoline, 29.94 PJ diesel and 0.95 PJ LPG in 2018. The compiled activity gives the same numbers. The compiled activity floors give 31.06, 29.51 and 0.94 PJ, 1 to 1.5 percent lower, because the floors sit just under the demand.
- Compiled fuel per km equals sheet `Transport` of `A-O_AR_Model_Base_Year.xlsx` for every technology, and is the same in 2018, 2030 and 2050. No difference to name. Table: `model_inventory.csv`.
- Growth inputs as they are (`A-Xtra_Projections.xlsx`): GDP 3.87 (2019), -1.52 (2020), then 3.5 percent; passenger and freight elasticity equal, 0.82, 16.06, 5.25, 1.80, 0.63, then 0.62 (2024) falling to 0.30 (2050).
- No rail, tramway or sea row exists in this model. `E6TRNOMOT` is zero and left out.

### Where the model values come from

| Class | Model fleet | Printed value | Match |
|---|---|---|---|
| Motorcycle | 848,800 | 848.8 thousand, 2019, SEN-ELECTROMOV | exact |
| Pick up and jeep | 585,400 | 165.9 + 26.2 + 240.2 + 153.1 thousand, same table | exact |
| Bus public | 32,700 | 32.7 thousand diesel buses, same table | exact |
| Minibus | 18,800 | 11.2 + 7.6 thousand, same table | exact |
| Taxi | 50,100 | 38.0 + 12.1 thousand, same table | exact |
| Heavy truck | 71,800 | Vehículos pesados 2019, SEN-ENME2023 Tabla 1 (INE) | exact |
| Light truck | 71,800 | Camión 2019 is 74,510 in that table | no, the heavy value is repeated |
| Automobiles | 326,670 | 311.8 thousand (2019) | no printed value equals it |
| Bus tourism | 3,118 | none | no printed value |

The fuel per km of the model equals the printed kWh per 100 km times 0.036 for motorcycles (42.2), pick-ups (103.1 gasoline, 100.1 diesel), buses (460.6), minibuses (330.4 and 187.4) and taxis (93.7 and 90.6). It does not for gasoline cars: the table prints 93.7, that is 3.3732 MJ per km, and the model has 2.4362. The study took the upper end of its references because 66 percent of the fleet is older than ten years.

The category "Vehículos pesados" includes trailers and semitrailers, which have no engine. The model's heavy truck fleet is therefore too large as a count of trucks.

### Legs chosen per class

| Class | Fleet 2018, 2025 | km a year | MJ per km | Persons per vehicle |
|---|---|---|---|---|
| Automobiles | 318,811; 473,491 | 10,950 | 3.3732 | 2.0 |
| Motorcycle | 757,617; 1,802,663 | 7,300 | 1.5192 | 2.0 |
| Pick up and jeep | 552,866; 987,304 | 10,950 | 3.7116 gasoline, 3.6036 diesel | 2.0 |
| Bus public | 31,216; 38,466 | no source (model 26,000) | 16.5816 | 45 |
| Minibus | 11,730; 12,684 | 21,900 | 11.8944 diesel, 6.7464 gasoline | 25 |
| Taxi | 30,511; 29,558 | no source (model 25,000) | 3.3732 gasoline, 3.2616 LPG | 4 |
| Heavy truck | 27,520; 32,302 | 18,250 | no source (model 8.8335) | load: no source |
| Light truck | 77,659; 108,153 | 18,250 | no source (model 3.7142, 4.4768) | load: no source |
| Bus tourism | no source (model 3,118) | no source (model 44,000) | no source (model 3.3732) | no source |

- Fleet: central bank, Honduras en Cifras, "vehicles in circulation" by plate and type, from the property registry, every year 2018 to 2025. The statistics institute's series for 2015 to 2021 and the 2019 study are the candidates not chosen.
- km: the system operator's plan prints average daily distances (30 km private vehicle, 20 motorcycle, 60 minibus, 50 cargo truck), used there to size electric vehicle demand. Times 365.
- Fuel per km, fuel split and occupancy: SEN-ELECTROMOV Tabla 1.
- Occupancy needs care. The study calls it load factor and the values 45, 25 and 4 look like seats. With the chosen legs the 2022 passenger activity is 96 billion passenger-km, while the secretariat's later plan prints 37.93 (SEN-PROSP-F1 p.22). With the model's occupancies and the chosen fleet and km it is 46. Fuel does not depend on occupancy.

## 4. Bottom-up road fuel beside the balance (step A3)

PJ. Balance values converted with 0.6196 kBEP per GWh, the secretariat's own factor (5.810 GJ per BEP).

| Year | Gasoline: model, sourced, balance | Diesel: model, sourced, balance | Total: model, sourced, balance | Difference in total, percent: model, sourced |
|---|---|---|---|---|
| 2018 | 31.4, 39.1, 27.1 | 29.9, 31.5, 28.1 | 62.3, 71.2, 55.2 | 12.8, 29.0 |
| 2019 | 32.4, 41.9, 30.3 | 30.9, 32.9, 28.2 | 64.2, 75.4, 58.8 | 9.2, 28.1 |
| 2020 | 24.5, 45.4, 25.4 | 23.4, 37.3, 22.9 | 48.6, 83.3, 49.2 | -1.3, 69.4 |
| 2021 | 29.0, 48.8, 32.7 | 27.6, 39.3, 29.3 | 57.5, 88.6, 63.2 | -9.0, 40.3 |
| 2022 | 30.8, 52.0, 34.1 | 29.4, 37.4, 28.9 | 61.1, 90.0, 64.0 | -4.6, 40.6 |
| 2023 | 31.5, 55.8, 38.5 | 30.0, 42.2, 32.9 | 62.4, 98.5, 71.8 | -13.0, 37.3 |
| 2024 | 32.1, 61.6, 43.4 | 30.7, 41.9, 36.6 | 63.8, 104.0, 81.1 | -21.4, 28.2 |
| 2025 | 32.8, 68.8, 45.6 | 31.3, 42.7, 38.2 | 65.1, 112.1, 84.9 | -23.2, 32.1 |

LPG is below 1.3 PJ in every series and is in `transport_bottom_up.csv`. Balances 2018, 2019 and 2023 print no road row, so all transport is used. For 2020 the road row holds 134 kBEP of diesel and 3,806 sit under unspecified transport; both are counted. Only the fleet changes by year; km, fuel per km and fuel split are held at their single printed year. Activity therefore does not fall in 2020, which explains the peak of that year.

Where the difference most plausibly sits: the fleet of cars, pick-ups and motorcycles.

- These three classes burn 35.8 of the 39.1 PJ of gasoline in 2018.
- The national household survey counts 549,676 cars in 2018 and 814,682 in 2025. The registry has 871,677 and 1,460,795 private cars, camionetas, jeeps and pick-ups. The share falls from 63 to 56 percent.
- For motorcycles the survey counts 451,540 and 966,348; the registry 757,617 and 1,802,663. The share falls from 60 to 54 percent.
- Firms and the state own part of the rest, but the falling share fits a registry that keeps vehicles after they stop running.
- As a test only, household counts in place of the registry give 25.6 PJ of gasoline in 2018 against 27.1 in the balance, and 39.5 against 45.6 in 2025. No leg was changed for this. Table: `fleet_check.csv`.
- A second cause is fuel per km: the study states it used the upper end of its references.
- Diesel: public buses are the largest item (13.5 of 31.5 PJ in 2018) and rest on a distance with no source. Trucks add 9.5 PJ on fuel per km with no source. The diesel difference cannot be placed until the regional table gives both.

With the model's legs the difference grows because model activity rises 4.6 percent from 2018 to 2025 while the balance rises 54 percent.

## 5. Growth parameters

### GDP (step B1)

Last official year: 2046, rate 3.9 percent, held to 2050. The yearly values come from the base case of the ministry's debt analysis; the headline table of the same document prints only the range. Their average for 2026 to 2030, 3.76, agrees with the 3.8 the text states.

| File and sheet | What it holds | What reads it | Replaced by |
|---|---|---|---|
| `A2_Extra_Inputs/A-Xtra_Projections.xlsx`, Projections | GDP growth and elasticities | `A2_Compiler_Honduras.py`, drives the four transport demands | GDP growth series of `parameters.csv` |
| `_GDP_Ref.xlsx`, GDP | GDP level and growth | `B1_Base_Scenarios_Adj_Parallel_Honduras.py`, cost results as a share of GDP | BCH levels (Cuadro 105), then the same growth series |
| `A1_Outputs/A-O_Demand.xlsx` and `A-O_Demand_Honduras.xlsx`, growth_formula | GDP, GDP per person, population | nothing in the compile | the same series and INE population |
| `A1_Outputs/A-O_Parametrization.xlsx`, growth_formula | same table | nothing, the compiler drops the sheet | the same |

### Electricity (step B3)

The plan has one projection, taken as the central case, with a 95 percent band of 4.13 percent on each side (low and high). It is grid demand: billed sales of all sectors plus losses, with new self-generation and electric vehicles. No table splits it by sector. 12,777.84 GWh in 2024 (projected, not recorded), 15,761.50 in 2030, 21,451.77 in 2040.

### Firewood (step B4)

Main cooking fuel, share of all households, computed from the survey databases of INE:

| Year | Households with wood | Wood | LPG | Electricity | Kerosene | Does not cook or no answer |
|---|---|---|---|---|---|---|
| 2010 | 942,289 | 54.2 | 22.4 | 17.6 | 3.4 | 2.3 |
| 2011 | 947,270 | 54.5 | 22.7 | 18.0 | 3.0 | 1.6 |
| 2018 | 1,128,185 | 52.4 | 29.2 | 14.7 | 2.2 | 1.5 |
| 2019 | 1,127,448 | 51.1 | 30.7 | 14.6 | 2.1 | 1.5 |
| 2021 | 1,106,100 | 47.9 | 35.2 | 13.4 | 2.0 | 1.5 |
| 2022 | 1,110,965 | 44.2 | 36.5 | 15.3 | 1.9 | 2.1 |
| 2023 | 1,073,196 | 41.6 | 39.0 | 15.8 | 1.5 | 2.0 |
| 2024 | 988,349 | 37.7 | 43.8 | 15.8 | 1.2 | 1.4 |
| 2025 | 1,030,936 | 37.1 | 45.5 | 14.7 | 1.0 | 1.7 |

The 2013 census gives 54.7 percent and the 2016 survey 48.1 (CEPAL-BIOMASA-HN, Cuadro II.2). In 2025 wood is the main fuel of 13.7 percent of urban and 70.1 percent of rural households; in 2018 it was 26.2 and 86.6.

Answer on LPG: yes. Between 2018 and 2025 LPG gained 16.3 points and wood lost 15.3; electricity stayed at 14.7 percent and kerosene lost 1.2. In towns LPG went from 44.4 to 61.2 percent, in rural areas from 9.4 to 23.4. The number of households cooking with wood fell less than the share, from 1.13 to 1.03 million, because households grew.

| Year | Households with wood | Persons in each | kg per household a year | Computed PJ | Balance PJ | Model row PJ |
|---|---|---|---|---|---|---|
| 2018 | 1,128,185 | 4.49 | 4,133 | 70.3 | 58.8 | 57.9 |
| 2019 | 1,127,448 | 4.51 | 4,150 | 70.5 | 57.2 | 57.1 |
| 2021 | 1,106,100 | 4.35 | 4,005 | 66.8 | 56.3 | 56.3 |
| 2022 | 1,110,965 | 4.17 | 3,838 | 64.3 | 54.5 | 54.5 |
| 2023 | 1,073,196 | 4.17 | 3,833 | 62.0 | 52.6 | 52.6 |
| 2024 | 988,349 | 4.13 | 3,802 | 56.6 | 47.6 | 47.6 |
| 2025 | 1,030,936 | 3.95 | 3,634 | 56.5 | 46.0 | 48.4 |

The computed value is 18 to 23 percent above the balance in every year. The balance uses the same 2.52 kg and the same survey, then lowers the result for household size and for improved stoves, which save 22.61 percent (SEN-BEN2018 p.30). The balance therefore implies 2,963 to 3,456 kg per household. Firewood in the balance is an estimate of the secretariat and not a measurement, so the two are not independent.

### Transport elasticity (step B5)

No national plan read prints an elasticity. The secretariat's plan prints passenger-km and tonne-km growing 4.0 percent a year from 2022 to 2050, the same as its GDP (SEN-PROSP-F1 p.22, Tabla 3). From 2010 to 2022 it prints 5.5 and 3.5 percent beside GDP of 3.3.

## 6. Gates

1. `git status --short` before the commit shows only the job folder.
2. Classes: `parameters.csv` 264 rows, 243 national official and 21 international official. `transport_legs.csv` 141 rows, 125 national official and 16 no source. Every row has one class and a reason.
3. Cited values 389, values whose page or file was opened 389. A script looked for each printed number in the text of its page: 234 found, 8 are in tables printed as pictures and were read by eye, 147 come from workbooks or databases. 35 source ids used, 35 in `sources.csv`, all with a URL and a file in `downloads/`.
4. No documentation page or repository of the model builders and no internal file in `sources.csv` (0 hits).
5. Both identities of step A1 hold (section 3). No leg was changed to match a balance.
6. `git diff --check` over the whole branch against `main`: clean. The first commit alone had trailing spaces in two script lines; the second commit removed them.
