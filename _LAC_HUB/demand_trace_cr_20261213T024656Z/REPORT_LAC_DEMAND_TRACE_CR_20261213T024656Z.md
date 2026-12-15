# REPORT LAC_DEMAND_TRACE CR (stamp 20261213T024656Z)

Pull request: #38 (draft).

Follow-up (second pass, same branch): the World Bank GDP series was the only international source. It is replaced by the central bank's (BCCR) annual reports in every table; sources.csv now holds national official documents only. Counts by class are unchanged.

Model: CostaRica/CR_ENERGY/t1_confection, BAU compiled files at the brief's start commit (main had not moved). No model file, workbook, input table or config row changed.

## Counts by class and mode

49 rows in sheet `Demand_Projection` of `A-O_Demand.xlsx`: 34 User defined, 11 Flat (10 vehicle share rows and DEMTRNNOMOT), 4 GDP coupling.

| Mode | sourced | method recoverable | unexplained | Total |
|---|---|---|---|---|
| User defined | 0 | 14 | 20 | 34 |
| Flat | 0 | 1 | 10 | 11 |
| GDP coupling | 0 | 0 | 4 | 4 |
| Total | 0 | 15 | 34 | 49 |

The 15 method recoverable rows are the three electricity demands, electricity exports (E5EXPELE), ten rows held at zero, and DEMTRNNOMOT (zero). Every row that emits is unexplained: 7,989 kt CO2 eq in 2024 and 13,735 kt in 2050 at the model's own factors (transport rows sized at their 2024 fuel per unit of demand).

## Which workbook reaches the compiled file

`A-O_Demand.xlsx` equals `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv` for all 39 demand rows, within the 4-decimal rounding of the compiled file (largest difference 0.0001 PJ). Two steps write these values:

- The A2 compiler reads `A-O_Demand.xlsx` (yaml key Print_Demand), fills the Flat rows and computes the four transport demands for 2022-2050 from their 2021 value (the workbook holds only 2021 for them).
- The B1 runner replaces every BAU E5 demand with the BAU rows of `B1_Scenario_Config.xlsx`, sheet Efficiency (method Exact, 34 rows), and rounds them to 4 decimals. Those rows hold exactly the workbook's values, so the compiled value equals the workbook value.

`A-O_Demand_COMPLETED.xlsx` and `A-O_Demand_CostaRica.xlsx` differ from the workbook only in E5INDCOA 2021 (0.675 against 0.00667 PJ) and reach no compiled file.

## History check

Tolerance: 2 percent or 0.05 PJ, whichever is larger. The last observed year is 2022 for the E5 rows (2024 for E5EXPELE) and 2021 for the transport demands. The 2022 values are the cells of the 2022 national energy balance (CR-BEN2022), TJ divided by 1,000; its electricity cells equal the GWh by sector of PDF p.39 times 0.0036.

- 31 E5 rows match the 2022 balance (matrix PDF p.57, rows 32 to 35 and 33-d). Category mapping: E5INDBMS is coffee husk, other vegetable residues and industrial residues (339.44 + 2,832.82 + 817.80 TJ), and E5INDIWA stays zero; public services sit inside the commercial row; E5AGRPURGSL is Gasolina Regular of row 35 (0.3119 against 0.31028 PJ). E5TAEAVG matches only by the 0.05 PJ floor (0.0027 against 0.0350 PJ).
- E5EXPELE matches the operator's total physical exports at the interconnections in all four years 2021-2024 (CENCE annual reports, Intercambio Regional: 1,641,154.91; 1,386,812.48; 433,626.92; 844,496.01 MWh).
- Rows that do not match:
  - E5TAEJTF 2022: model 0.8376 PJ against 10.6527 PJ of aviation jet fuel in the balance (difference -9.82 PJ). The balance does not split domestic and international aviation.
  - Electricity 2021: the three electricity rows add to 35.807 PJ against the operator's 2021 sales of 10,239 GWh (36.860 PJ, PEG 2024-2040 Table 6.2), difference -1.05 PJ (-2.9 percent). In 2022 they add to 38.339 PJ against 10,644 GWh (38.318 PJ), a match.
- Not checked: the 2021 values of the other E5 rows. The 2021 balance could not be downloaded (manual_downloads.csv). E5INDSUG, E5INDBMS and E5INDCOA hold the 2022 balance value in 2021 as well.
- E5TOTGSL (other transport gasoline) has no balance row: the balance puts all transport gasoline in road vehicles.
- Transport demands (passenger-km and tonne-km) have no balance row. Road fuel at the vehicle activity floors in 2022 against the balance road row (33-a): diesel 44.26 against 34.44 PJ (+28.5 percent), gasoline 42.56 against 43.50 PJ (-2.2 percent), LPG 0.92 against 1.45 PJ (-36.6 percent); rail diesel 0.056 against 0.044 PJ.

## Projection basis

- Electricity (E5COMELE, E5INDELE, E5RESELE): method recoverable. The 2022 balance value grows at the operator's medium electricity demand growth of PEG 2024-2040 Table 6.3: 3.6 percent in 2023 (generation column), the sales column for 2024-2040 (4.2, 3.4, 3.0, 2.6 ... 1.2), and 2.3 percent from 2041, the table's 2023-2040 average. The rule stays within tolerance in every year (largest difference 0.136 PJ). The model's rate is 0.1 point above the table in 2025, 2028, 2032, 2033 and 2034. The earlier plan (PEG 2022-2040, long-term 1.6 percent) does not fit.
- E5EXPELE: method recoverable. Held from 2025 at 3.8755 PJ, the mean of the operator's 2021-2024 physical exports. These flows include regional transit; ICE's own export sales were 1,009, 774, 108 and 132 GWh, and the balance prints 2,786.35 TJ of electricity exports for 2022.
- Ten rows held at zero and DEMTRNNOMOT: method recoverable (zero in the balance).
- Other E5 rows (20): unexplained. From 2023 each sector shares one year path of rates that falls over time: industry 8.40, 5.46, 4.22 percent in 2023-2025 falling to 0.19 from 2044; commercial 3.54, 3.94, 3.80 falling to 0.13; agriculture 3.68, 2.01, 1.84 falling to -0.57 in 2050; residential LPG 1.99, 1.61, 2.15 falling to 0.11; the transport rows 5.09, 7.76, 7.59 falling to 0.18, with E5TOTGSL on its own path down to -3.07 in 2050. No official document read prints these rates.
- Transport demands (4): unexplained. The compiler rule demand(y) = demand(y-1) x (1 + elasticity x GDP growth / 100) reproduces the compiled values exactly, but its inputs have no source (next section) and the 2021 base values have none.
- Vehicle share rows (10): unexplained, held at the 2021 share; no official modal split was read.

## Grid losses

ELE_TRN 1.04 and ELE_DTR 1.06 in every year 2021-2050: 3.85 percent of input lost in transmission and 5.66 percent in distribution, 9.29 percent of generation in total. The operator's factors come from PEG 2024-2040 Table 6.2 (generation, transmission and sales energy; historical to 2023, medium projection after):

| Year | Operator transmission | Operator distribution | Operator total | Model total |
|---|---|---|---|---|
| 2018 | 3.03 | 8.21 | 10.99 | |
| 2019 | 1.39 | 9.97 | 11.21 | |
| 2020 | 1.39 | 10.17 | 11.42 | |
| 2021 | 1.51 | 9.78 | 11.14 | 9.29 |
| 2022 | 1.66 | 8.81 | 10.32 | 9.29 |
| 2023 | 2.40 | 7.21 | 9.44 | 9.29 |
| 2024 (projection) | 2.40 | 7.22 | 9.44 | 9.29 |

Transmission losses are percent of generation energy, distribution losses percent of transmission energy. The 2022 balance prints electricity losses of 4,210.55 TJ, 9.90 percent of final consumption plus losses. The model's total is 1.9 points low in 2021, 1.0 point low in 2022 and 0.15 point low from 2023. The operator projects 9.44 percent through 2040, so the model's held total has a near source; its split has none (transmission 1.4 to 2.3 points above the operator, distribution 1.6 to 4.1 points below).

## GDP basis

The four transport demands read `A2_Extra_Inputs/A-Xtra_Projections.xlsx`. `_GDP_Ref.xlsx` is read by the B1 runner only to divide results by GDP; its GDP sheet is not Costa Rica data (+3.87 percent in 2019 and -1.52 in 2020, against 2.1 and -4.1 printed by the central bank in its 2019 and 2021 annual reports).

| Year | Model GDP growth | Official | Source |
|---|---|---|---|
| 2022 | 4.551 | 4.6 | central bank, annual report 2023 (estimate of March 2024) |
| 2023 | 5.112 | 5.1 | central bank, annual report 2024 (estimate of March 2025) |
| 2024 | 4.321 | 4.1 | central bank, annual report 2025 (4.3 in the 2024 report) |
| 2025 | 3.443 | 4.6 | central bank, annual report 2025 |
| 2026 | 3.434 | 3.2 | central bank, October 2026 |
| 2027 | 3.536 | 3.3 | central bank, October 2026 |
| 2028 | 3.529 | 3.6 | central bank, October 2026 |
| 2029-2050 | 3.509, then 3.5 | none read | |

Elasticities have no source: passenger 1.272 (2022), 0.01 (2023), 0.7264 from 2024; freight 1.782, 0.01, 0.6504; public transport 0.01, 0.01, then one tenth of the passenger value (a cell formula). The model's 2022-2024 values round to the rates the central bank printed in its 2023 and 2024 annual reports (4.6, 5.1, 4.3): the column was most likely taken from the central bank's national accounts series of early 2025, whose unrounded values sit in the central bank's database, which refused connections from this machine (manual_downloads.csv). The values from 2025 (3.443 to 3.509, then 3.5) match no central bank projection read: the monetary policy reports of January 2024 to October 2025 project 3.6 to 4.2 for 2025 (GAPS lists them). The 2025 annual report prints an average of 3.7 percent for 2020-2024, while the rates printed in the earlier reports (-4.1, 7.8, 4.6, 5.1, 4.1) average 3.5, so the central bank has since revised 2020-2023; the revised rates were not read.

## Country notes

No step 5 note applies to Costa Rica.

## Recalculation candidates

Ranked by 2050 emissions at the model's factors (recalculation_candidates.csv, 35 lines). Proposed values are in the row's own unit.

| Rank | Row or step | kt 2050 | Model 2050 | Proposed 2050 | Plain method |
|---|---|---|---|---|---|
| 1 | DEMTRNPASPRI | 6,047.5 | 45.38 | 45.58 | official GDP path in the compiler rule; check the base against road fuel |
| 2 | DEMTRNFREHEA | 2,438.3 | 39.07 | 39.24 | same |
| 3 | DEMTRNFRELIG | 2,407.5 | 15.65 | 15.72 | same |
| 4 | E5INDCOK | 593.1 | 6.07 | 10.00 | 2022 balance grown with official GDP, elasticity 1 |
| 5 | E5INDFOI | 403.5 | 5.20 | 8.57 | same |
| 6 | DEMTRNPASPUB | 374.8 | 4.76 | 4.77 | official GDP path in the compiler rule |
| 7 | E5INDLPG | 349.9 | 5.57 | 9.19 | 2022 balance grown with official GDP, elasticity 1 |
| 8 | E5RESLPG | 295.2 | 4.69 | 10.02 | same |
| 9 | E5INDPURDSL | 265.8 | 3.81 | 6.29 | same |
| 10 | E5COMLPG | 153.7 | 2.44 | 4.73 | same |
| 11 | E5TAEJTF | 102.1 | 1.42 | none | domestic aviation share needed first |

With the central bank's rates the 2050 proposals move by less than 1.5 percent from the first pass and the ranking is unchanged. Ranks 12 to 24 are the smaller fossil and biomass rows (98 kt and less), rank 25 is the loss steps (operator factors ELE_TRN 1.0245 and ELE_DTR 1.0778 from 2040, no direct emissions), and ranks 26 to 35 are the ten share rows. The GDP path of every proposal is the central bank's printed growth for 2022-2025 (4.6, 5.1, 4.1, 4.6 from the annual reports 2023 to 2025; 2022 and 2023 are earlier estimates, revised since), the central bank's projection for 2026-2028 and 3.5 percent held after (ASSUMPTION: 3.5 percent a year from 2029, the central bank's average of about 3.5 percent for 2027-2028 held; the October 2026 release prints it on p.1). Elasticity 1 for the E5 rows is an ASSUMPTION: no official sector elasticity was read, and equal growth with GDP is the plainest reference; the 2023 and 2024 balances, once read, would replace the first two projected years.

## Gates

1. `git status --short` shows only the job folder: pass.
2. 49 inventory rows, 49 rows in demand_basis.csv, each with one class (0 sourced, 15 method recoverable, 34 unexplained; 15 + 34 = 49): pass.
3. 12 source_ids in the tables, all in sources.csv with a URL and pages (sources.csv lists 14: the central bank's 2022 annual report backs the revision check in GAPS, and the earlier PEG 2022-2040 was read and not used); every source is national official; all 14 documents are in downloads/; 5 documents that could not be read are in manual_downloads.csv; scripts/check_values.py finds all 111 transcribed values on their cited pages: pass.
4. No internal file, CLG documentation page or CLG repository in sources.csv (search for readthedocs, github, repository paths): pass.
5. `git diff --check` clean on each commit: pass.
