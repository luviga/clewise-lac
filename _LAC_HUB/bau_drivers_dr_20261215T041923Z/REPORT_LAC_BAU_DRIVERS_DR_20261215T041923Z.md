# REPORT LAC_BAU_DRIVERS Dominican Republic (DR), stamp 20261215T041923Z

Pull request: #PRNUM (draft).

Start state: `main` at the six trace merges, tree `d278ea390bed7b8fb1335c60d7ae910bb51f18fc` as the brief states. Tools: Anaconda Python 3.11.7 (pandas 2.1.4, openpyxl 3.0.10), own virtual environment with PDF readers, GitHub CLI 2.107.0, Git 2.49.0. No model file, workbook, input table or configuration row was changed.

## 1. Findings for the input job

1. The model's km a year are sourced. All six values (7,500 cars and jeeps, 10,500 motorcycles, 44,000 buses, 9,000 trucks, 45,000 conchos) are in the electric mobility plan of INTRANT of 2020. The 9,000 km for trucks, 30 km a day times 300 days, also sits in the Guatemala and Honduras models. That they took it from this plan is an inference.
2. The model's heavy truck fleet (23,013) is the registry row "Máquinas Pesadas" of 2018, which counts heavy machinery. Trucks are 34,193 and dump trucks 20,746 in the same year.
3. With the sourced legs, road oil products in 2018 are 101.8 PJ against 101.6 PJ in the UN balance. That agreement comes from gaps that cancel: gasoline is 27.6 percent above the national balance, diesel 24.4 percent and LPG 36.0 percent below.
4. The estimate then grows faster than the balance: 5.6 percent above in 2021, 9.2 in 2022 and 14.2 in 2023. The registry count grew 34 percent from 2018 to 2023 and drops no scrapped vehicle.
5. The current edition of the national balance by fuel could not be downloaded. A lead says its road diesel of 2018 is about half the value printed in 2020 (section 4). This download comes first in `manual_downloads.csv`.
6. GDP: the official path now ends at 5.00 percent in 2030 (revision of 25 August 2026), and that rate is held to 2050.

## 2. Central values in short

| Parameter | Central | Low / high | Source |
|---|---|---|---|
| GDP growth, observed 2019 to 2025 | 4.90, -7.64, 13.66, 5.27, 2.16, 4.77, 2.35 percent | | Central bank, GDP by origin, reference 2018 |
| GDP growth 2026 / 2027 / 2028 to 2030 | 4.50 / 4.75 / 5.00 percent | 2027: 4.50 / 5.00 | Finance ministry, Panorama Macroeconómico, August 2026, p.9 and p.6 |
| GDP growth 2031 to 2050 | 5.00 percent, held | | same, column 2030 |
| Population 2018 / 2025 | 10,266,149 / 10,878,267 | | Central bank, GDP per person |
| Population 2026 / 2050 | 10.8 / 12.3 million | | Statistics office, revision of June 2026, released by the finance ministry |
| Population growth 2026 to 2050 | 0.54 percent a year | | from the two printed values |
| Households 2018; persons per household | 3,214,540; 3.2 | | Central bank, ENGIH 2018, p.19 |
| Electricity demand 2018 / 2024 / 2030 / 2036 | 1,495.59 / 1,770.21 / 2,198.08 / 2,733.09 ktep | high: 1,885.03 / 2,534.39 / 3,411.25 | Energy plan 2022-2036, Tablas 75 and 76 |
| Electricity growth held after 2036 | 3.70 percent a year | high 5.08 | same, period 2030 to 2036 |
| Firewood per household that uses wood | 26.9 GJ a year | | Ministry of energy, BNEU 2018, Tomo II |
| Households that use wood, 2018 | 14.4 percent | | same, Cuadro 8.2 |

## 3. Transport legs

### Identities of step A1

Base-year demand against the sum of fleet times occupancy or load times km (`work/identity_demand.csv`):

| Demand, 2018 | Workbook | Sum of the legs | Compiled | Sum of the share column |
|---|---|---|---|---|
| Passenger private, Gpkm | 43.214218 | 43.214218 | 43.136585 | 1.0042 |
| Passenger public, Gpkm | 22.588810 | 22.589423 | 22.588810 | 1.0882 |
| Passenger tourism, Gpkm | 0.710996 | 0.710996 | 0.710996 | 1.0000 |
| Heavy freight, Gtkm | 2.311426 | 2.311426 | 2.311426 | 1.0000 |
| Light freight, Gtkm | 7.600278 | 7.600278 | 7.600278 | 1.0000 |

The public total is short of the sum by 0.000613 Gpkm, one placeholder row (the efficient bus or the tramway, which hold the same legs).

Road fuel in 2018, PJ, from the compiled files and from the legs (fleet times km, split by base-year capacity, times compiled fuel per km):

| | Diesel | Gasoline | LPG | Natural gas | Electricity |
|---|---|---|---|---|---|
| Compiled activity floors times fuel per km | 29.73 | 41.15 | 14.32 | 0.67 | 0.21 |
| Model legs | 30.10 | 41.61 | 13.12 | 0.68 | 0.11 |

- The two agree within 1.5 percent for diesel, gasoline and natural gas.
- LPG differs because the compiled concho activity is 1.48 Gvkm against 0.79 from the legs. The workbook share of the conchos is 0.00878, and their legs give 0.00459.
- Electricity differs because the compiled electric car and motorcycle floors are twice their base-year capacity.
- Fuel per km is the same in the compiled file and in sheet `Transport` of `A-O_AR_Model_Base_Year.xlsx` for every technology, and is flat to 2050. `work/inventory_a1.csv` lists fuel, fuel per km in 2018, 2030 and 2050, and shares for each technology.
- Placeholders left out of the road estimate: Aerial Tramway (fleet 2), Rail (fleet 2), efficient bus (fleet 2), Rail Freight (share 0).
- The transport growth inputs are recorded in `work/model_growth_inputs.csv`.

### Legs chosen

| Class | Fleet 2018 / 2024 | km a year | Persons or tonnes | Fuel per km, MJ (gasoline / diesel / LPG) |
|---|---|---|---|---|
| Automobiles, conchos taken out | 893,420 / 1,141,870 | 7,500 | 1.4 | 3.10 / 2.75 / 3.01 |
| Taxi (conchos) | 16,000, held | 45,000 | no source | 3.10 / none / 3.01 |
| Jeep | 449,918 / 736,171 | 7,500 | 1.4 | 3.27 / 3.30 / 3.19 |
| Motorcycle | 2,398,511 / 3,531,967 | 10,500 | no source | 0.82 |
| Buses, three classes together | 101,149 / 139,043 | 44,000 | 20 (tourism: no source) | 4.57 / 8.42 / 3.43 |
| Light truck | 396,916 / 504,888 | 9,000 | no source | 5.23 / 4.76 / 3.94 |
| Heavy truck | 34,193 / 43,494 | 9,000 | no source | 4.90 / 8.79 / 3.94 |
| Dump trucks, part of heavy freight | 20,746 / 26,980 | 9,000 | no source | 5.88 / 8.06 / none |

- Fleet: the tax office's registry, every year 2018 to 2025. It counts registered vehicles with a definitive plate. The split of the cargo class into light and heavy is printed once, for 2018, and held.
- km: INTRANT, electric mobility plan 2020, Tabla 4 and Anexo 4.
- Fuel per km and fuel split: ministry of energy, BNEU 2018, Tomo V, Cuadros 2.4 and 2.1. Both exist for 2018 only and are held. The model's split follows the printed counts within about 2 points for cars, buses and heavy trucks. It departs for jeeps (29 percent gasoline against 69 printed) and light trucks (79 percent diesel against 58 printed).
- Occupancy: the mobility plan of Greater Santo Domingo, p.54.
- The model's taxi occupancy of 0.25 is the inverse of 4, the legal capacity of a concho (mobility plan, p.39). This reading is an inference.

No source, left to the regional table: occupancy of motorcycles, conchos and tourism buses; load of heavy and light trucks. No source and specific to the country, with an ASSUMPTION sentence: the split of buses into three classes, and the fuel of conchos.

## 4. Bottom-up road fuel against the balance

2018 by fuel, PJ. The balance is the national one of 2018 as printed in Tomo V, converted at 41.868 GJ per tep (see GAPS).

| Fuel | Model, compiled | Chosen legs | Balance | Model difference | Chosen difference |
|---|---|---|---|---|---|
| Diesel | 29.73 | 31.82 | 42.11 | -29.4 percent | -24.4 percent |
| Gasoline | 41.15 | 56.82 | 44.53 | -7.6 | +27.6 |
| LPG | 14.32 | 13.20 | 20.64 | -30.6 | -36.0 |
| Natural gas | 0.67 | 0.39 | 0.73 | -7.5 | -46.4 |

All road oil products by year, PJ. The balance is the UN one, in terajoules as printed. From 2021 it is the sum of the rows Road and Transport n.e.s., because the UN moved about 21 PJ between them in its revised tables.

| Year | Model, compiled | Chosen legs | UN balance | Model difference | Chosen difference |
|---|---|---|---|---|---|
| 2018 | 85.21 | 101.84 | 101.58 | -16.1 percent | +0.3 percent |
| 2019 | 88.81 | 107.67 | 106.51 | -16.6 | +1.1 |
| 2020 | 82.10 | 112.12 | 96.04 | -14.5 | +16.7 |
| 2021 | 92.69 | 118.56 | 112.32 | -17.5 | +5.6 |
| 2022 | 98.61 | 124.84 | 114.37 | -13.8 | +9.2 |
| 2023 | 100.07 | 132.03 | 115.64 | -13.5 | +14.2 |
| 2024 | 103.29 | 140.00 | none opened | | |

### Location of the difference

Level in 2018: the km leg. The ministry's study uses the same fleet, fuel split and fuel per km as the chosen legs, and its km are fitted to the balance. The gaps by class are therefore gaps in km:

| Class | Chosen, PJ | Ministry's study, PJ | km chosen / study |
|---|---|---|---|
| Motorcycles | 20.6 | 5.6 | 10,500 / 2,865 |
| Buses | 26.9 | 12.4 | 44,000 / 19,102 to 30,721 |
| Light trucks | 16.9 | 32.8 | 9,000 / 13,372 to 24,577 |
| Automobiles with conchos | 22.7 | 30.7 | 7,500 / 9,079 to 16,590 |
| Jeeps | 11.0 | 16.1 | 7,500 / 9,551 to 15,000 |

Motorcycle km explain the gasoline excess. Short truck km explain the diesel deficit, partly hidden by long bus km. LPG and natural gas cars are driven about 50 to 80 percent more than gasoline cars in the study, and the INTRANT value is one for all fuels, which explains the LPG and gas deficits.

Growth after 2018: the fleet leg. Registered vehicles rise about 6 percent a year with km held. In the 2025-2026 season 1,784,234 vehicles renewed their circulation sticker on time, about 64 percent of the 2,794,177 registered vehicles other than motorcycles. The 2020 gap also holds the fall in travel of that year, which fixed km cannot show.

### Lead on the current edition of the balance

These figures were read by the earlier trace job in an export of the CNE and are a lead: road diesel 20.80 PJ in 2018 and 26.50 in 2022, gasoline 43.97 and 56.03, LPG 20.21 and 20.16. If the download confirms them, the chosen legs are about 53 percent above the balance in diesel in 2018 and 44 percent above in 2022, and the comparison by fuel above changes sign for diesel. The CNE's own method note says that its road diesel row moves earlier survey values with the vehicle fleet and multiplies by 0.90, so that row is itself an estimate.

## 5. Growth parameters

### GDP inputs of the model

| File and sheet | Content | Reader | Replacement |
|---|---|---|---|
| `A2_Extra_Inputs/A-Xtra_Projections.xlsx`, `Projections`, `Variation_GDP` | 3.87, -1.52, then 3.5 percent | A2 compiler, growth of the five E6 demands with `e_Passenger` and `e_Freight` | GDP rows of `parameters.csv`: observed 2019 to 2025, official 2026 to 2030, 5.00 held |
| same file, `Projection_Mode`, row `Variation_GDP` | mode "User defined" | A2 compiler | stays |
| `_GDP_Ref.xlsx`, `GDP`, `GDP` and `GDP_Growth` | 68,004 in 2018 and the same growth | B1 runner, divides results by GDP | the same sourced growth, with the central bank's GDP level |
| `A1_Outputs/A-O_Demand.xlsx`, `Demand_Projection` (and its two copies) | mode "GDP coupling" on the five E6 rows, no value | A2 compiler | stays |

The two main sets differ most in 2020 (-1.52 against -7.64), 2021 (3.5 against 13.66) and from 2027 (3.5 against 4.75 to 5.00).

### Population, electricity and transport elasticity

- The yearly population table of the 2026 revision is not yet sourced. The UN medium variant is listed for every year 2018 to 2050 as a candidate. It stands at 13.0 million in 2050, against 12.3 million in the national revision.
- Persons per household fall across four surveys: 3.5 (2013), 3.4 (2014), 3.2 (2018), 3.0 (2019).
- Electricity values are final consumption plus the energy sector's own use, printed for 2018, 2024, 2030 and 2036. The trend case is central. Residential, commercial, industrial and transport splits are in `parameters.csv`; industry grows 3.77 percent and homes 2.82 percent a year in the last period.
- The next plan (2025-2038) is in its final stage and unpublished. Its release prints peak demand only: 3,940 MW in 2025, 5,070 in 2030 and 7,595 in 2038, about 5.2 percent a year.
- None of the three national plans read prints an elasticity of transport activity to GDP.

### Firewood

Main cooking fuel, percent of persons in households:

| Survey | Wood: all / urban / rural | LPG: all / urban / rural | Charcoal | Electricity |
|---|---|---|---|---|
| 2013 ENDESA | 5.7 / 2.0 / 15.8 | 88.5 / 92.8 / 76.4 | 3.5 | 0.3 |
| 2014 ENHOGAR-MICS | 7.2 / 2.0 / 22.8 | 85.8 / 91.5 / 68.8 | 3.1 | 1.5 |
| 2019 ENHOGAR-MICS | 4.5 / 1.3 / 14.0 | 90.1 / 94.1 / 78.3 | 1.6 | 1.0 |

Homes leaving wood move to LPG. Between the two surveys of the same family (2014 and 2019) wood lost 2.7 points, charcoal lost 1.5 and LPG gained 4.3, while electricity lost 0.5. In rural areas wood lost 8.8 points and LPG gained 9.5. The evidence stops in 2019; the surveys of 2021, 2022 and 2024 and the 2022 census could not be downloaded.

In 2013, 5.4 percent of households cooked mainly with wood and 15.5 percent more used it beside another fuel. In 2018, 14.4 percent of households had a wood cooking device in use. A count of homes by main fuel therefore misses most of the users.

| Year | Households using wood, percent | Homes times use, PJ | National balance, PJ | Model E5RESFIR, PJ |
|---|---|---|---|---|
| 2013 | 18.2 | 13.71 | | |
| 2014 | 23.0 | 18.01 | | |
| 2018 | 14.4 | 12.45 | 12.23 | 12.23 |
| 2019 | 14.4 | 13.37 | | 12.92 |

The share of users outside 2018 moves with the main fuel share. The ministry prescribes this update of firewood in BNEU Tomo I, p.23. The 2018 row differs from the balance because it uses the survey count of 3,214,540 households. The model row rises to 15.0 PJ in 2022 and stays there, although the survey share fell.

## 6. Gates

1. `git status --short` shows only the job folder: PASS.
2. One class per row and a reason for every chosen value: PASS. `transport_legs.csv` 198 rows: 171 national official, 17 international official, 10 no source; 126 chosen. `parameters.csv` 166 rows: 129 national official, 33 international official, 3 not yet sourced, 1 no source; 118 chosen.
3. Cited values 367, values found on their cited page or cell 367: PASS (`scripts/gates.py`, log in `work/gates_log.txt`). All 34 sources have a URL and a file in `downloads/`.
4. No internal file, trace table, CLG documentation page or CLG repository in `sources.csv`: PASS, 0 hits.
5. The demand identity holds for all five demands, and the fuel identity holds with the two named exceptions (concho activity, electric floors). No leg was changed to match a balance: PASS.
6. `git diff --check` on the commit: PASS.
