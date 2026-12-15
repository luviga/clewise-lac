# REPORT LAC_BAU_DRIVERS Guatemala

Pull request #42 (draft). Branch `job/drivers-gua`, base `main` at `825b537`. The start check gave the tree the brief expects. No model file changed.

Tools: Python 3.11.7 (Anaconda), pandas 2.1.4, openpyxl 3.0.10; gh 2.107.0; git 2.49.0. PDF text was read with PyMuPDF in a separate virtual environment.

## Main findings

1. With the sourced legs, road gasoline comes out at 1.8 to 2.05 times the balance in every year from 2018 to 2024. The excess sits in the distance of cars and pick-ups. The only printed value, 14,900 km a year, was measured in Mexico; about 6,000 km would match the balance. Under the rule that the bottom-up estimate prevails, this leg needs a decision before the input job uses it.
2. Road diesel with the sourced legs is within 1 to 19 percent of the UN balance, through two errors that offset each other: a truck distance that is likely high and a truck fuel use that is too low (3.5 MJ per km is about 10 km per litre).
3. The official GDP path ends in 2027 at 4.0 percent, and that rate is held to 2050. The model uses 3.8.
4. About half of households still cook mainly with wood (54.4 percent in 2018, 52.5 percent in 2022-23). The small net move out of wood goes to LPG.
5. The balances of the energy ministry (MEM) and the registry page of the tax office (SAT) refused every download. The UN energy statistics stand in for the balance, and SAT counts reprinted by the transit directorate supply the fleet from 2021.

## Parameters in short

| Parameter | Central | Low | High | Source |
|---|---|---|---|---|
| Real GDP growth, 2018 to 2025, percent | 3.41, 4.02, -1.79, 8.04, 4.15, 3.52, 3.72, 4.28 | | | Banguat, cuadro 1.1 |
| Real GDP growth, 2026 | 4.3 | 3.3 | 5.3 | Banguat, Informe de Politica Monetaria, September 2026, PDF p.33 |
| Real GDP growth, 2027, held 2028 to 2050 | 4.0 | 3.0 | 5.0 | same page |
| Population, million | 16.35 (2018), 17.84 (2024), 19.20 (2030), 22.70 (2050) | | | INE projection, every year in `parameters.csv` |
| Households; persons per household, 2018 | 3,275,931; 4.5 | | | INE census 2018, PDF p.286 and p.78 |
| Electricity demand growth, 2024 to 2054, percent | 3.02 | | 4.38 | MEM, PEG 2024-2054, PDF p.82 |
| Households cooking mainly with wood, 2022-23, percent | 52.45 (urban 30.80, rural 81.11) | | | INE, ENIGH household file |
| Wood use per household | no source | | | regional table |
| Transport elasticity to GDP | no source | | | regional table |

## Inventory and the two identities

- Demand equals fleet times occupancy times km in all four transport demands of 2018: 85.376721 and 14.464800 Gpkm, 17.364569 and 23.722777 Gtkm. The differences from the compiled demand are zero to six decimals.
- Activity times compiled fuel per km gives 36.13 PJ of diesel and 75.18 PJ of gasoline in 2018, as expected (36.1 and 75.2). The activity is the lower limit of each technology.
- The compiled fuel per km comes from sheet `Transport` of `A-O_AR_Projections.xlsx`, where all values match. Sheet `Transport` of `A-O_AR_Model_Base_Year.xlsx` differs in six cells, in MJ per km, compiled value first: gasoline cars 2.1551 and 1.1551; hybrid cars 0.96 and 2.6526; plug-in cars on gasoline 1.9101 and 1.69; motorcycles 1.155 and 2.36; public diesel bus 3.28 and 3.24; diesel heavy truck 3.28 and 3.24.
- Transport growth inputs as they are: GDP 3.2 percent to 2023 and 3.8 percent after; e_Passenger 2.4 (2019), 1.7 (2020 to 2024), 2.4 (2025), falling to 0.43 (2050); e_Freight 1.6 (2019 to 2024), 1.8 (2025), 1.7, 1.7, 1.0, 0.8, 0.6 (2030) and 0.12 (2050), the years between left blank.
- Rail, freight rail and the aerial tramway hold placeholders with share 0 and are left out.

## Legs chosen by class

| Class | Registry type | Fleet, December 2021 | Fleet, December 2024 | km a year | Fuel per km | Occupancy or load |
|---|---|---|---|---|---|---|
| Automobiles | cars, vans and SUVs, jeeps | 1,462,446 | 1,754,189 | 14,900 (CEPAL) | gasoline 4.452 MJ, from 7.37 km per litre (CEPAL); diesel no source | not yet sourced |
| Light truck | pick-ups | 683,435 | 791,091 | 14,900 (CEPAL) | gasoline 4.452 MJ; diesel no source | no source |
| Heavy truck | trucks, tractor units, freight | 188,864 | 238,120 | 51,000 (JICA and SIECA) | no source | no source |
| Motorcycle | motorcycles | 1,961,880 | 2,791,574 | no source | no source | not yet sourced |
| Private bus, minibus, public bus | one group: buses and minibuses | 117,382 | 123,864 | no source | no source | not yet sourced |

- The counts are vehicles in the fiscal registry, which is larger than the fleet on the road when old vehicles stay registered. Trailers, carts, cranes, tractors and "others" are left out.
- Fleet by type is printed from July 2021. For 2018 to 2020 only totals could be opened (3,478,158 in November 2018 and 4,096,800 in December 2020), so the model fleet stays for those years.
- The fuel split of each class and the split of the bus group have no source. `transport_legs.csv` proposes an ASSUMPTION sentence for each. The model split implies about 445 thousand diesel vehicles in 2018; the national communication on climate change prints 398 000 for 2017.

Rows of `transport_legs.csv` by class: 34 national official (30 chosen), 19 international official (5 chosen), 19 no source, 10 not yet sourced. Rows of `parameters.csv`: 146 national official, 2 international official, 2 no source.

## Bottom-up road fuel against the balance

PJ. Balance: UN energy statistics, road use, with the UN heating values of 44.3 (gasoline) and 43.0 (diesel) TJ per thousand tonnes. Distance and fuel per km are held at their source year in all years, because each is printed for one year only.

| Fuel | Year | Model legs | Chosen legs | Balance | Model minus balance | Chosen minus balance |
|---|---|---|---|---|---|---|
| Gasoline | 2018 | 75.2 | 129.8 | 69.1 | 6.1 (8.8%) | 60.7 (87.8%) |
| | 2019 | 79.5 | 138.1 | 76.8 | 2.8 (3.6%) | 61.3 (79.9%) |
| | 2020 | 76.4 | 141.0 | 70.9 | 5.5 (7.7%) | 70.0 (98.7%) |
| | 2021 | 91.3 | 157.6 | 82.9 | 8.4 (10.1%) | 74.7 (90.1%) |
| | 2022 | 95.9 | 167.0 | 81.5 | 14.4 (17.7%) | 85.5 (104.8%) |
| | 2023 | 93.3 | 175.8 | 87.2 | 6.2 (7.1%) | 88.6 (101.7%) |
| | 2024 | 98.9 | 188.6 | 94.6 | 4.3 (4.6%) | 94.0 (99.4%) |
| Diesel | 2018 | 36.1 | 54.4 | 50.2 | -14.1 (-28.0%) | 4.2 (8.3%) |
| | 2019 | 37.8 | 57.3 | 54.6 | -16.8 (-30.7%) | 2.7 (5.0%) |
| | 2020 | 39.2 | 59.7 | 50.1 | -10.9 (-21.8%) | 9.6 (19.1%) |
| | 2021 | 41.2 | 61.6 | 60.7 | -19.5 (-32.2%) | 0.9 (1.4%) |
| | 2022 | 42.7 | 63.2 | 58.7 | -16.0 (-27.3%) | 4.5 (7.7%) |
| | 2023 | 47.0 | 72.3 | 61.2 | -14.2 (-23.2%) | 11.1 (18.1%) |
| | 2024 | 47.7 | 74.1 | 65.3 | -17.7 (-27.0%) | 8.8 (13.5%) |

LPG and electricity are below 0.3 PJ in every year and stand in the table file. No leg was changed to close a difference.

Location of the gasoline difference:

- In 2021 cars and pick-ups take 127.2 of the 157.6 PJ. The other classes take 30.4 PJ, which leaves 52.5 PJ of the balance for cars and pick-ups. At 7.37 km per litre that is about 6,150 km per registered vehicle in 2021, and about 5,570 in 2024.
- The CEPAL paper shows the same gap with its own numbers. Its 27.1 billion km at 7.37 km per litre would burn about 121 PJ, against 56.0 PJ of road gasoline in the UN series for 2016.
- The registry count adds to the excess to the extent that it includes vehicles no longer driven. No source read here prints the active fleet.
- National gasoline consumption for all uses supports the balance: 83.7 PJ in 2022 and 96.5 PJ in 2024 (MEM data published by INE).
- The model lands near the balance because a long distance (19,220 km) meets a low fuel use (2.16 MJ per km, about 15 km per litre) and pick-ups on gasoline use 0.44 MJ per km, a tenth of the CEPAL value.

Location of the diesel difference:

- With the model legs, the shortfall sits in heavy trucks: 9,000 km a year against 51,000 printed for freight companies.
- With the chosen legs, trucks take 33.7 of 61.6 PJ in 2021 at 3.5 MJ per km. A realistic truck value would raise diesel well above the balance, so the truck distance is likely too high for the whole registry.
- The UN diesel series itself looks low. National diesel consumption for all uses was 82.6 PJ in 2022 and 92.1 PJ in 2024, against 58.7 and 65.3 PJ of road diesel in the UN series. The brief quotes 66.3 PJ for 2018 from the MEM balance, against 50.2 PJ in the UN series. The MEM balances would settle this.

## Growth paths

**GDP.** Last official year 2027, 4.0 percent, held after. The finance ministry's multiannual budgets 2026-2030 and 2027-2031 may carry a longer central bank path, but the site refused downloads. `gdp_inputs_in_model.csv` lists the two workbooks with GDP values: `A-Xtra_Projections.xlsx`, which drives the four transport demands, and `_GDP_Ref.xlsx`, which only divides cost outputs.

**Population.** The INE projection runs to 2050 and beyond. The years to 2030 were read in INE's own data file; 2031 to 2050 come from the INE report, opened on the site of Prensa Libre. The two agree in all years from 2018 to 2030. INE prints no projection of households. Persons per household fell from 5.1 in 2002 to 4.5 in 2018.

**Electricity.** The plan gives one average rate per case for 2024 to 2054 and a chart without a table. The rate describes demand of the national interconnected system at wholesale level, losses included, with no split by sector. The plan drops its low case as very unlikely.

## Firewood

| Year | Survey | Question | Wood, percent | Households with wood | UN balance, thousand m3 | UN balance, PJ | Model row, PJ |
|---|---|---|---|---|---|---|---|
| 2011 | ENCOVI | any use last month | 71.41 | 2,130,601 | 20,417 | 186.5 | |
| 2014 | ENCOVI | any use last month | 69.83 | 2,341,592 | 21,486 | 196.3 | |
| 2018 | Census | main fuel | 54.42 | 1,782,861 | 25,337 | 272.8 | 296.0 |
| 2018 | ENEI 2 | main fuel | 54.47 | 2,131,262 | 25,337 | 272.8 | 296.0 |
| 2019 | ENEI 2 | main fuel | 47.45 | 1,962,416 | 25,809 | 277.9 | 301.6 |
| 2021 | ENEI | main fuel | 52.35 | 2,064,765 | 27,822 | 299.6 | 320.1 |
| 2022-23 | ENIGH | main fuel | 52.45 | 2,056,521 | 28,660 | 308.6 | 329.8 |

- ENEI 2022 prints 49.6 percent wood and 48.2 percent propane.
- The two questions measure different things. The step from 69.8 percent (2014, any use) to 54.4 percent (2018, main fuel) is a change of question, so it cannot be read as a fall.
- Wood moved with no clear trend between 2018 and 2023: the five waves range from 47.5 to 54.5 percent.
- LPG: households that leave wood as their main fuel move to propane. From the census to ENIGH, wood lost 2.0 points and propane gained 2.7, while electricity went from 1.1 to 0.5 percent. Between ENEI 2018 and ENEI 2021, wood lost 2.1 points and propane gained 2.2.
- Many homes with gas keep using wood. In ENCOVI 2023, 57.8 percent of households that are not poor used wood, against 50.3 percent in ENCOVI 2014 as printed by CEPAL. The poverty lines changed between the two surveys.
- Use per household has no national source that could be opened. As a check, INAB's demand of 27.98 million m3, of which 98 percent is residential, divided by the households of 2011 gives 12.9 m3 a year. Multiplied by the households of each survey, it gives 22.9 to 30.1 million m3, against 20.4 to 28.7 in the UN series.
- The UN changed its heating value from 9.135 to 10.767 GJ per m3 in 2017. That step explains part of the rise in PJ.
- The model row grows 2.8 times from 2018 to 2050, while INE's population grows 1.4 times.

## Gates

1. `git status --short` shows the job folder only.
2. 150 parameter rows and 82 leg rows, each with one class; no row uses `literature`; no chosen row lacks a reason.
3. Cited values 210, values whose page or file was opened 210. The gate script found each printed number in the text of its page, or the number was read by eye where it sits in a chart (fleet 2025 and 2026, truck distance, persons per household). All 34 sources have a URL and a file in `downloads/`.
4. No internal file, trace table, CLG page or repository in `sources.csv`.
5. Both identities hold, with the numbers above. The distances used in the bottom-up estimate are the chosen rows; none was changed to match a balance.
6. `git diff --check` clean.
