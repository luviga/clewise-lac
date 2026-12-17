# REPORT LAC_BAU_DRIVERS Jamaica (JAM), stamp 20261215T042003Z

Pull request: #44 (draft).
Base: `main` with the six demand trace merges (the start tree named in the brief). No model file, workbook, input table or config row changed.
Tools: Python 3.11.7 (pandas 2.1.4, openpyxl 3.0.10), GitHub CLI 2.107.0, git 2.49.0; a separate virtual environment for reading PDFs.

## 1. Main results

- With the sourced legs, road gasoline comes out at 36.2 PJ in every year, 35 to 56 percent above the national balance. Road diesel comes out at 7.6 PJ, 31 to 50 percent below.
- The Jamaica transport model as compiled today already uses 31.6 PJ of gasoline in 2021, 36 percent above the balance. The 20.9 PJ typed in JAM_ENERGY comes from an older run with cars at 12,000 km a year. The two models no longer agree.
- The GDP path in the brief is out of date. The finance ministry published a new one in November 2026: 1.0, 2.4, 1.5 and 1.5 percent. The rate to hold after it is 1.5 percent, not 1.0.
- Wood as main cooking fuel fell from 9.0 percent of households in 2011 to 5.0 percent in 2019; in 2022 it was 2.2 percent of household members. LPG gained most. The balance kept the same residential firewood in 2021, 2022 and 2024.
- No source was found for occupancy of private vehicles, truck loads, or wood use per household. Distances for motorcycles, minibuses and trucks need documents that must be downloaded by hand.

| Rows | national official | international official | no source | not yet sourced | Total |
|---|---|---|---|---|---|
| parameters.csv | 113 | 13 | 1 | 1 | 128 |
| transport_legs.csv | 31 | 44 | 8 | 4 | 87 |

## 2. What the model holds (step A1)

Demand in the base year equals the sum of fleet times occupancy times km in all four road demands, to nine decimals:

| Demand | Sum over classes | Typed 2021 | Compiled 2021 |
|---|---|---|---|
| Private passenger, Gpkm | 12.849770 | 12.849770 | 13.9019 |
| Public passenger, Gpkm | 0.743695 | 0.743695 | 0.8046 |
| Heavy freight, Gtkm | 12.352613 | 12.352613 | 13.3641 |
| Light freight, Gtkm | 0.762507 | 0.762507 | 0.8249 |

The compiled 2021 value is the typed value times 1.0819, because the compiler grows the base year once.

Activity times fuel per km in 2021 gives 29.19 PJ of gasoline and 8.93 PJ of diesel with the typed activity, and 31.58 and 9.66 PJ with the compiled activity. The lower limits of the compiled files give 31.20 and 9.54 PJ, 1.2 percent less, which is the slack the limits leave. JAM_ENERGY holds 20.87 PJ (`E5TROGSL`) and 9.33 PJ (`E5TRODSL`). Diesel is close; gasoline is not, because the car and jeep distance was raised from 12,000 to 20,000 km after those rows were copied. With 12,000 km the compiled activity gives 20.9 PJ.

Fuel per km is the same in the compiled file and in sheet `Transport` of `A-O_AR_Model_Base_Year.xlsx` for every road technology, and it is constant from 2021 to 2050. The base-year split by fuel (from `ResidualCapacity.csv`) is gasoline only for cars, taxis and motorcycles, 31 percent diesel for pickups and jeeps, 61 percent for minibuses, 56 percent for light trucks, and diesel only for public buses and heavy trucks.

Origin of the fuel per km values: they equal Figure 49 of the Strategic Framework for Electric Mobility (9 L/100 km for cars and motorcycles, 19 L/100 km for trucks and buses) at 33.49 MJ per litre of gasoline and 37.64 MJ per litre of diesel. The diesel heavy truck (6.3631) carries the gasoline factor; the diesel factor gives 7.1516, the value of the diesel bus.

Transport growth inputs (`A-Xtra_Projections.xlsx` of JAM_TRANSPORT): GDP 8.19 percent in 2021 and 2022, 4.67, 1.92, 1.94, then 2.35 (2026 to 2030), 2.11, 1.90, 2.61 and 2.31 percent by five-year block. Both elasticities are 1 to 2025, then between 0.76 and 1.14. Maritime, maritime freight and aviation rows hold placeholders (fleet 1, distance 1) and are left out of the road estimate.

## 3. The legs chosen (step A2)

Every candidate is in transport_legs.csv. "Model" marks a leg that keeps the model value because no source prints it.

| Class | Fleet | km a year | Fuel per km | Gasoline / diesel split | Occupancy or load |
|---|---|---|---|---|---|
| Automobiles | 459,826 (2018) | 20,000 | 9 L/100 km | 91 / 9 | no source |
| Pick up and jeep | 61,913 (2018) | 20,000 | 9 L/100 km | 91 / 9 | no source |
| Motorcycle | 20,680 (2018) | model 12,000 | model 3.0141 MJ | gasoline (model) | no source |
| Taxi | 14,840 (March 2017) | 69,000 | 8.85 km per litre | gasoline | 3.48 |
| Minibus | 5,650 (March 2017) | model 40,000 | 19 L/100 km | 9 / 90 | no source |
| Bus public | 212 (2021), 183, 169, 209 | 76,161 | 19 L/100 km | diesel | 19.6 |
| Heavy truck | 15,964 (2018) | model 27,000 | 19 L/100 km | 9 / 90 | no source |
| Light truck | 106,155 (2018) | model 10,000 | 9.0 L/100 km | 91 / 9 | no source |

Main sources:

- Fleet: registry count of 2018 printed by the Office of Utilities Regulation (motor cars 536,579, trucks 122,119, motorcycles 20,680), licensed vehicles counted by the Auditor General (2017), buses in daily service from the Public Bodies Estimates. The counts are registered vehicles for cars, trucks and motorcycles, licensed vehicles for taxis and minibuses, and vehicles in service for public buses.
- Distance: Office of Utilities Regulation for cars (2021, p.82) and route taxis (2009), public bus company data printed by UNICEF.
- Fuel per km: Strategic Framework for Electric Mobility (IDB, on the website of the energy ministry, approved by Cabinet in March 2021), the regulator for taxis, the NREL transport plan for light trucks.

How the registry maps onto the model: the registry counts jeeps and taxis as motor cars, so both are taken out of the car count; pickups and vans are trucks in the registry and go to light trucks. The import record of 2016 and 2017 splits cars from jeeps and light trucks from heavy ones. It does not support equal fleets of light and heavy trucks: heavy trucks are about 13 percent of trucks.

## 4. Bottom-up road fuel beside the balance (step A3)

PJ. Balance values at 6.0 GJ per BOE, the factor its own electricity rows imply (2,582.0 thousand BOE for 4,303,955 MWh). No leg was changed to match the balance.

| Fuel, year | Model legs | Chosen legs | Balance | Model minus balance | Chosen minus balance | JAM_ENERGY row |
|---|---|---|---|---|---|---|
| Gasoline 2021 | 31.58 | 36.16 | 23.23 | +8.35 (+36.0%) | +12.93 (+55.7%) | 20.87 |
| Gasoline 2022 | 34.17 | 36.16 | 26.51 | +7.66 (+28.9%) | +9.65 (+36.4%) | 22.58 |
| Gasoline 2023 | 35.76 | 36.16 | 26.81 | +8.95 (+33.4%) | +9.35 (+34.9%) | 23.63 |
| Gasoline 2024 | 36.45 | 36.16 | 24.67 | +11.78 (+47.7%) | +11.49 (+46.6%) | 24.08 |
| Diesel 2021 | 9.66 | 7.63 | 13.41 | -3.75 (-27.9%) | -5.77 (-43.1%) | 9.33 |
| Diesel 2022 | 10.45 | 7.62 | 13.71 | -3.26 (-23.8%) | -6.09 (-44.4%) | 10.09 |
| Diesel 2023 | 10.94 | 7.61 | 15.22 | -4.28 (-28.1%) | -7.61 (-50.0%) | 10.56 |
| Diesel 2024 | 11.15 | 7.63 | 11.10 | +0.05 (+0.5%) | -3.46 (-31.2%) | 10.76 |

From 2024 the balance shows the ethanol in gasoline apart (253.2 thousand BOE). With it, gasoline in 2024 is 26.19 PJ and the chosen legs are 38.1 percent above.

The chosen legs give a flat line because the fleets of 2017 and 2018 are held; only the public buses change by year. The estimate by class is in transport_bottom_up_by_class.csv.

Where the gasoline difference most plausibly sits: the distance of private cars. Cars and jeeps burn 28.3 of the 36.2 PJ. The 20,000 km is the regulator's figure for what an individual drives, used in a cost comparison, not a survey of the fleet. The NREL study, working back from fuel sales, gives about 16,000 km for light vehicles; at that distance cars and jeeps would burn 5.6 PJ less. That figure cannot be used as a leg, because it comes from the fuel it would have to test. The registry also counts registered cars, not cars on the road.

Where the diesel difference most plausibly sits: the fuel split of light trucks. The import record gives one split for all light vehicles, 9 percent diesel, and cars dominate it. ECLAC prints 18 percent diesel for the whole registered fleet, about 127,000 vehicles, close to the registry's count of trucks; the chosen splits give about 76,000. If the light trucks were diesel, road diesel would rise by 3.2 PJ. The unsourced truck distances come second.

## 5. Growth parameters (steps B1 to B5)

### GDP

| | Values, percent |
|---|---|
| Observed, calendar years (STATIN; value added for 2024 and 2025, PIOJ) | 2021 6.1, 2022 7.6, 2023 2.8, 2024 -0.5, 2025 0.1 |
| Outturn, fiscal years (finance ministry) | 2020/21 -11.1, 2021/22 8.2, 2022/23 4.7, 2023/24 1.9, 2024/25 -0.5, 2025/26 -1.2 |
| Official projection, fiscal years (November 2026) | 2026/27 1.0 (range 1.0 to 3.0), 2027/28 2.4, 2028/29 1.5, 2029/30 1.5 |
| The same path in calendar years | 2026 0.45, 2027 2.05, 2028 1.73, 2029 1.50 |

Last official year: fiscal year 2029/30, 1.5 percent. Under the hold rule, 1.5 percent applies to 2050. The March 2026 paper (-0.5, 3.3, 2.6, 1.0) is kept as a superseded candidate.

Transport demand should follow the calendar-year series. The energy balance, the vehicle fuel and the model years are calendar years, and the two series differ much in single years (2022: 7.6 by calendar year, 8.2 for fiscal year 2021/22, which the model uses). The calendar path takes a quarter of the fiscal year that ends in March and three quarters of the one that starts in April.

GDP values in the two models, and what replaces them:

| File and sheet | Holds | Read by | Replacement |
|---|---|---|---|
| JAM_TRANSPORT `A2_Extra_Inputs/A-Xtra_Projections.xlsx`, `Projections` | GDP growth and elasticities 2021 to 2055 | `A2_Compiler.py`; grows the seven transport activity demands | calendar-year series above |
| JAM_TRANSPORT `_GDP_Ref.xlsx`, `GDP` | 71,995.6 in 2021, then 3.5 percent a year | `B1_Base_Scenarios_Adj_Parallel.py`; divides results by GDP | GDP level of STATIN, grown with the same series |
| JAM_ENERGY `A2_Extra_Inputs/A-Xtra_Projections.xlsx`, `Projections` | 3.87, -1.52, then 3.5 | `A2_Compiler_Jamaica.py`; no demand row uses it | calendar-year series above |
| JAM_ENERGY `_GDP_Ref.xlsx`, `GDP` | 68,004 in 2018, then 3.5 percent a year from 2021 | `B1_Base_Scenarios_Adj_Parallel_Jamaica.py`; divides results by GDP | GDP level of STATIN, grown with the same series |

The sheets `Elasticities` and `Intensities` of both `_GDP_Ref.xlsx` are read by no script. The seven transport rows of `A-O_Demand.xlsx` name the GDP coupling and hold no GDP value.

### Population and households

Observed (PIOJ, 2025 survey): 2,719.4 thousand in 2021, 2,774.5, 2,767.1, 2,763.6, 2,764.2 in 2025. The national projection (STATIN, PIOJ and UWI, medium variant) prints growth of 0.28 percent a year to 2025, 0.19 to 2030, 0.08 to 2035, then -0.04, -0.15 and -0.25 to 2050. These rates apply from the 2025 estimate, which gives about 2,741 thousand in 2050. Low and high variants are in parameters.csv. Persons per household: 3.0 in 2017, 2.9, 2.7 in 2019, 2.8 in 2021, 2.9 in 2022 (another survey), 2.6 in 2023. Households: 881,089 in the census of 2011, about 1,064,000 in 2023.

### Electricity

The 2022 Integrated Resource Plan (August 2023), expected growth scenario, Table 4-1: 4,304 GWh in 2021, 4,515 in 2025, 4,610 in 2030, 4,667 in 2035, 4,916 in 2040. It is net generation, losses included, not sales. Last plan year 2040, growth 1.07 percent, held to 2050. The plan prints no low case, no values for its high case (twice the growth) and no split by sector. Observed generation was 4,413 GWh in 2025, 2.3 percent below the plan.

### Firewood

| Year | Source | Wood | Charcoal | LPG | Electricity | Households cooking with wood |
|---|---|---|---|---|---|---|
| 2011 | census, households | 9.0 | 6.1 | 80.5 | 1.8 | 78,987 |
| 2018 | living conditions survey, households | | | 84.5 | | |
| 2019 | living conditions survey, households | 5.0 | 6.2 | 85.8 | 1.5 | about 50,600 |
| 2022 | cluster survey, household members | 2.2 (urban 0.8, rural 3.6) | 2.3 | 89.0 | 3.0 | about 21,000 |

Do households leaving wood move to LPG? Yes, mostly. From 2011 to 2019 wood lost 4.0 points and LPG gained 5.3, while charcoal and electricity stayed where they were. By 2022 LPG gained 3.2 more and electricity 1.5. The 2022 survey counts members and not households, so its step from 2019 is less sure than the direction.

The balance holds 290.0 thousand BOE (1.74 PJ) of residential firewood in 2021, 2022 and 2024, from a study of 2014, and 352.8 (2.12 PJ) in 2023. The model row `E5RESFIR` holds 1.77 PJ in 2021 and 2.16 PJ from 2023 on. Divided by the households above, 1.74 PJ means 22 GJ a household with the count of 2011 and 83 GJ with that of 2022. The second is not plausible, so the balance row is too high for today's number of wood users. No source prints use per household, so households times use is not computed; it waits for the 2014 study or the regional table.

### Transport elasticity

No national transport or energy plan read prints one.

## 6. Gates

1. `git status --short` shows only the job folder.
2. 128 parameter rows and 87 leg rows, each with one class and a reason; 41 legs chosen.
3. 201 cited values, 201 read on the page of a document in `downloads/`; 42 source ids, all used, all with address and file. A script looked for the 386 printed numbers in the text of the documents: the only ones missing (14 rows) are read from pictures, that is Figure 45 of the framework, the bars of the fleet chart and the slices of the import chart.
4. No internal file, trace table, documentation page or repository of the model authors in sources.csv (0 hits).
5. Both identities hold (section 2); no leg was changed to match a balance.
6. `git diff --check` from `main` to the branch head is clean. The first commit had one trailing space in a script; the second removes it.
