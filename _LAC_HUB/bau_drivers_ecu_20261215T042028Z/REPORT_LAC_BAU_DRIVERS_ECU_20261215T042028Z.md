# REPORT LAC_BAU_DRIVERS ECU (stamp 20261215T042028Z)

Pull request: PRNUMBER (draft). Branch job/drivers-ecu from `main` with the six trace merges; the tree check passed. No model file, workbook, input table or configuration row was changed.

Tools: Python 3.11.7 (own virtual environment for the PDF reader), GitHub CLI 2.107.0, Git 2.49.0.

## 1. Result in short

- The growth parameters are complete from national official sources: GDP to 2030, population to 2050, electricity sales to 2032, and cooking fuel in the censuses of 2010 and 2022.
- The road transport legs are not complete. The fleet is fully sourced for 2021 to 2025. Km a year and fuel per km are sourced for buses, taxis and vans for hire; km a year also for trucks for hire. No official document that could be opened prints km a year for private cars, SUVs, pickups or motorcycles, or fuel per km for trucks, SUVs, pickups or motorcycles.
- So the bottom-up covers 2.6 percent of the gasoline vehicles and 8.9 percent of the diesel vehicles in 2025. It cannot replace the balance for Ecuador until those legs are set.
- Between 2010 and 2022 the share of households cooking with wood fell from 6.8 to 3.5 percent. Electricity gained most of that share (0.4 to 3.3 percent); LPG gained little (91.0 to 91.7 percent).
- The latest balance is now BEN 2025 (published September 2026). The trace job used BEN 2024.

Counts by class: parameters.csv has 194 rows (191 national official, 3 no source). transport_legs.csv has 413 rows (379 national official, 4 international official, 13 no source, 17 not yet sourced); 357 rows are chosen, almost all of them fleet counts.

## 2. Central values

| Parameter | Central value | Low and high | Source |
|---|---|---|---|
| Real GDP growth, observed | 9.422 (2021), 5.868 (2022), 1.833 (2023), -1.944 (2024, provisional), 3.7 (2025, preliminary) percent | | Central bank, ECU-G01 and ECU-G02 |
| Real GDP growth, official path | 2.7, 2.5, 2.8, 2.3, 2.2 percent (2026 to 2030) | 2027 low 1.1 (strong El Nino) | Central bank, September 2026, ECU-G02 |
| Real GDP growth, 2031 to 2050 | 2.2 percent, last official rate held | | ASSUMPTION in parameters.csv |
| Population | 17.61 million (2021), 18.10 (2025), 18.82 (2030), 19.52 (2035), 21.14 (2050) | | INEC, ECU-P01 |
| Households | 3,810,548 (2010), 5,188,827 (2022) | | Census, ECU-P02 |
| Persons per household | urban 3.7 and rural 3.9 (2010); urban 3.2 and rural 3.3 (2022) | | Census, ECU-P02 |
| Electricity sales, base case | 25,203 (2023), 28,973 (2025), 37,201 (2030), 40,444 GWh (2032) | none printed | Plan Maestro de Electricidad, ECU-E01 |
| Electricity growth, 2033 to 2050 | 4.22 percent, last rate of the plan held | | ASSUMPTION in parameters.csv |
| Energy of one BEP | 5.8102 GJ | | BEN 2025, PDF p.158 |
| Firewood use per household | no source, regional table | | |
| Transport activity elasticity | no source, regional table | | |

## 3. Step A1: what the model holds

Ecuador has no vehicle classes. Every transport technology takes 1 PJ of fuel for 1 PJ of demand in 2021, 2030 and 2050, so there is no fuel per km and no occupancy to compare. The two identities of step A1 (fleet times occupancy times km, activity times fuel per km) do not apply. The check used instead: the model's road rows equal the road rows of the balance.

| Fuel | Passenger row | Freight row | Model total 2021 (PJ) | Balance 2021 (PJ) |
|---|---|---|---|---|
| Gasoline | E5TROGSL 95.124 | E5TCAGSL 32.412 | 127.536 | 127.536 |
| Diesel | E5TRODSL 13.343 | E5TCADSL 110.888 | 124.230 | 124.231 |
| LPG | E5TROLPG 0.553 | | 0.553 | 3.687 |
| Electricity | E5TROELE 0.040 | | 0.040 | 0.040 |

Two points for the input job:

- The E5TRO rows are passenger transport only. Road freight sits in E5TCADSL and E5TCAGSL, which hold 89 percent of the road diesel. A fleet estimate covers both, so it has to be compared with, and has to replace, both sets of rows.
- BEN 2025 raises the road LPG of 2021 from 95.1 to 634.5 kBEP. The model holds the older value.

Growth inputs as they are: `A-Xtra_Projections.xlsx`, sheet Projections, holds Variation_GDP 3.5, e_Passenger 1 and e_Freight 1 in every year from 2021 to 2050. No demand row of Ecuador uses them; all transport rows are typed year by year.

## 4. Step A2: the legs by class

Fleet: INEC, yearly transport statistics, with the registry of the national transit agency. The count is vehicles that were registered in the year. Vehicles that did not renew are left out.

| Class of the registry | 2021 | 2022 | 2023 | 2024 | 2025 | Km a year | Fuel per km |
|---|---|---|---|---|---|---|---|
| Automobile | 746,983 | 812,193 | 854,154 | 846,052 | 831,342 | taxis 44,001; private not yet sourced | 3.531 MJ (35 km per gallon) |
| SUV | 435,962 | 516,588 | 576,344 | 607,960 | 661,733 | not yet sourced | not yet sourced |
| Pickup | 423,445 | 487,378 | 498,334 | 501,253 | 511,620 | not yet sourced | not yet sourced |
| Motorcycle | 722,381 | 815,518 | 869,329 | 914,464 | 1,027,569 | not yet sourced | not yet sourced |
| Van | 51,853 | 51,913 | 60,052 | 59,998 | 63,037 | for hire 21,966; private not yet sourced | for hire, diesel 3.958 MJ (35 km per gallon) |
| Bus | 22,193 | 26,853 | 27,092 | 27,684 | 29,683 | 55,490 | 25.168 MJ (5.50 km per gallon) |
| Truck | 102,112 | 128,492 | 136,107 | 136,670 | 141,383 | for hire 79,680; private not yet sourced | not yet sourced |
| Tractor trailer | 12,013 | 16,046 | 17,262 | 17,308 | 18,650 | for hire 79,680; private not yet sourced | not yet sourced |
| Tanker | 2,441 | 2,801 | 2,809 | 2,739 | 3,302 | for hire 79,680; private not yet sourced | not yet sourced |
| Dump truck | 10,716 | 13,496 | 13,152 | 12,513 | 14,502 | not yet sourced | not yet sourced |
| Other | 5,754 | 9,632 | 11,332 | 11,921 | 10,569 | no source | no source |
| Total | 2,535,853 | 2,880,910 | 3,065,967 | 3,138,562 | 3,313,390 | | |

By fuel in 2025: gasoline 2,793,794, diesel 452,342, hybrid 55,826, electric 11,141, LPG 116, other 171.

- Buses, taxis and vans for hire: fare study of the canton Cayambe, published by its municipal transport company. It is official and recent, but it covers one canton.
- Trucks for hire: the national transit agency asked 165 freight operators in 2022 and prints a mean of 6,640 km a month on routes longer than 100 km.
- Occupancy and load: the registry prints seats and tonnes of capacity, which are upper limits, not the load carried. The bottom-up does not need them. Class: no source.

## 5. Step A3 and A4: bottom-up road fuel beside the balance

Km and fuel per km are held at their source year (2024) for all years. No leg was changed to match the balance.

| Fuel | Year | Model rows (PJ) | Chosen legs, covered classes (PJ) | Vehicles covered | Balance (PJ) | Model minus balance | Chosen minus balance |
|---|---|---|---|---|---|---|---|
| Gasoline | 2021 | 127.54 | 10.16 | 2.9% | 127.54 | 0.0% | -92.0% |
| Gasoline | 2022 | 130.82 | 10.51 | 2.7% | 130.82 | 0.0% | -92.0% |
| Gasoline | 2023 | 143.30 | 11.08 | 2.7% | 143.30 | 0.0% | -92.3% |
| Gasoline | 2024 | 141.11 | 11.38 | 2.7% | 148.67 | -5.1% | -92.3% |
| Gasoline | 2025 | 150.84 | 11.34 | 2.6% | 153.33 | -1.6% | -92.6% |
| Diesel | 2021 | 124.23 | 31.53 | 9.9% | 124.23 | 0.0% | -74.6% |
| Diesel | 2022 | 131.20 | 38.03 | 9.4% | 131.20 | 0.0% | -71.0% |
| Diesel | 2023 | 143.68 | 38.47 | 9.1% | 143.68 | 0.0% | -73.2% |
| Diesel | 2024 | 141.36 | 39.33 | 8.9% | 151.29 | -6.6% | -74.0% |
| Diesel | 2025 | 151.12 | 42.17 | 8.9% | 151.62 | -0.3% | -72.2% |
| LPG | 2025 | 1.19 | not computable | 0% | 2.35 | -49.4% | |
| Electricity | 2025 | 0.24 | not computable | 0% | 0.20 | +21.5% | |

The table for every fuel and year is transport_bottom_up.csv. The large negative differences are coverage, not a finding about the balance: the uncovered vehicles would have to use 52 GJ of gasoline or 266 GJ of diesel each in 2025 to reach it.

The balance also prints the share of each vehicle type, so the two covered classes can be compared directly (transport_class_check.csv):

| Class, 2025 | Bottom-up (PJ) | Balance (PJ) | Difference | Gallons per vehicle, bottom-up | Gallons per vehicle, balance |
|---|---|---|---|---|---|
| Buses | 41.3 | 19.0 | +117% | 10,080 | 4,637 |
| Taxis | 11.3 | 28.1 | -60% | 1,257 | 3,111 |

Years 2022 to 2024 give the same picture (buses +104 to +118 percent, taxis -55 to -56 percent). BEN 2021 splits vehicle types by another method and is left out.

Where the difference most plausibly sits:

- Taxis: km a year. At 35 km per gallon the balance needs about 109,000 km a year per taxi, against 44,001 in Cayambe. A small canton runs fewer km than Quito or Guayaquil, and fuel per km is unlikely to be wrong by a factor of 2.5.
- Buses: fuel per km more than km. The study prints km from the routes but fuel as one round figure, 30 gallons a day, which gives 5.50 km per gallon. With that figure the balance would leave only about 25,500 km a year per bus.
- Both comparisons rest on one canton, so they show that the Cayambe values should not stand for the country without a second source.

LPG: 116 registered vehicles cannot use 2.35 PJ. Most road LPG is burned by vehicles registered with another fuel, so a fleet estimate cannot reproduce E5TROLPG.

## 6. Step B1: GDP

Last official year: 2030, at 2.2 percent, held to 2050. The balance (Tabla 6.1) still prints an older edition of the national accounts: 113,123 million USD in 2024 and -3.0 percent, against 113,017 and -1.9 percent in the central bank's own series. Use the central bank.

Files of the energy model that hold GDP:

| File and sheet | What it holds | What reads it | Replace with |
|---|---|---|---|
| `_GDP_Ref.xlsx`, GDP | 99,658.8 in 2021, then 3 percent a year | `B1_Base_Scenarios_Adj_Parallel.py`, line 2011: denominator of results per unit of GDP | level and growth rows of parameters.csv |
| `_GDP_Ref.xlsx`, Elasticities and Intensities | 1.6 and 1.1 (2010), 0.8 and 1.0 (2035); 500 and 499 | nothing | not needed |
| `A2_Extra_Inputs/A-Xtra_Projections.xlsx`, Projections | Variation_GDP 3.5, elasticities 1 | `A2_Compiler_Ecuador.py`, line 316; used only by rows with GDP coupling, and Ecuador has none | growth rows of parameters.csv; elasticities from the regional table |
| `B1_Scenario_Config.xlsx`, T_Elasticity | elasticity settings | nothing (the code is commented out) | not needed |
| `A1_Outputs/A-O_Demand_PLANMICC.xlsx` and the workbooks in `A1_Outputs/reference_PLANMICC` | reference copies with GDP coupling and GDP series | nothing | not needed |

## 7. Step B2 and B3: population, households, electricity

- Population is INEC's projection, revision 2024, year by year to 2050.
- INEC's projection counts persons, and no household projection was read. parameters.csv proposes an ASSUMPTION that keeps the household size of 2022.
- Electricity: the plan's base case is its Hypothesis 2, which adds large new loads to the trend. Sales to final customers are chosen over energy at the substations because the model adds distribution losses itself. The plan prints GDP growth for a low and a high case (3 and 5 percent) but no demand for them, so there is no range.
- The plan splits consumption by group only for its trend case. In 2032: residential 10,561, commercial 5,621, industrial 13,330, other 4,132, public lighting 2,238, total 35,883 GWh.
- Check: BEN 2025 prints 31,228 GWh of electricity use in 2025, against 28,973 GWh of sales in the plan. The balance also counts electricity that companies generate for themselves.

## 8. Step B4: firewood

| | 2001 | 2010 | 2022 |
|---|---|---|---|
| Households cooking with wood or charcoal | 375,101 (13%) | 259,216 (6.8%) | 183,512 (3.5%) |
| Gas | 84.5% | 91.0% | 91.7% |
| Electricity | 0.8% | 0.4% | 3.3% |
| Urban households without clean fuel | | 18,751 (0.8%) | 12,585 (0.4%) |
| Rural households without clean fuel | | 240,910 (17.7%) | 171,245 (9.1%) |

Do households that leave wood move to LPG? From 2001 to 2010, yes: wood lost 6.2 points and gas gained 6.5. From 2010 to 2022, mostly not in shares: wood lost 3.3 points, electricity gained 2.9 and gas 0.7. In numbers gas still added the most households (1.29 million of 1.38 million new households), because the population grew. A census shows net shares, so it cannot show which household changed to which fuel.

The balance's residential firewood falls from 460 kton (6.93 PJ) in 2021 to 341 kton (5.14 PJ) in 2025; the model row E5RESFIR holds 5.65 PJ in 2025. Balance divided by census gives 2.35 tonnes per household in 2022. That is a check, not a source. No national source prints wood use per household.

## 9. Step B5

No national plan prints an elasticity of passenger or freight activity to GDP. BEN 2025 prints one for all energy use only (Tabla 6.8), and it swings from 0.09 to 29.95 between years.

## 10. Gates

1. `git status --short` shows only the job folder.
2. Every row has one class and one reason: 607 rows, 0 problems.
3. Cited values: 574. Values whose page was opened: 574. A script found 529 again on the cited page, row or chart; 45 were read from the image of one page (PME, PDF p.118), and their columns add up to the printed totals within 2 GWh. All 19 sources are in `downloads` and have a URL.
4. No internal file, CLG documentation page or CLG repository is a source.
5. The identities of step A1 do not apply (no vehicle classes). The model's road rows equal the balance in 2021 to 2023 for gasoline, diesel and electricity. No leg was changed to match a balance.
6. `git diff --check` is clean on the commits.
