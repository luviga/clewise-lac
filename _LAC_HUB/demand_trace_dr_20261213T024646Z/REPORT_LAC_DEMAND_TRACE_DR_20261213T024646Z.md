# REPORT LAC_DEMAND_TRACE Dominican Republic (DR), stamp 20261213T024646Z

Pull request: #40 (draft; the number was added in a second, report-only commit, see GAPS, incidents).

Start state: `main` at the commit of #34, tree as the brief states; `main` had not moved. No model file, workbook, input table or configuration row was changed.

## 1. Counts

54 rows in `Demand_Projection` of `areas/DominicanRepublic/RD_ENERGY/A1_Outputs/A-O_Demand.xlsx`: 41 demand rows and 13 vehicle group share rows.

| Mode | method recoverable | unexplained | sourced | Rows |
|---|---|---|---|---|
| User defined | 14 | 20 | 0 | 34 |
| Flat | 2 | 13 | 0 | 15 |
| GDP coupling | 0 | 5 | 0 | 5 |
| Total | 16 | 38 | 0 | 54 |

The 13 unexplained Flat rows are the vehicle group share rows; the two method recoverable Flat rows are E5EXPBIM and E6TRNOMOT.

## 2. Inventory

- Which file reaches the compiled demand: the A2 compiler reads `A-O_Demand.xlsx`. For all 34 User defined rows the A2 BAU `SpecifiedAnnualDemand.csv` equals the workbook cell for cell, and the B1 BAU file equals A2. `A-O_Demand_COMPLETED.xlsx` holds the same rows rounded to 4 decimals; `A-O_Demand_DominicanRepublic.xlsx` differs only in the E6 and share rows.
- Where the compiled value differs from the workbook (the compiled value is the inventory value):
  - E5EXPBIM: the workbook row grows to 0.2256 PJ in 2050; the A2 compiler step for mode Flat replaces every year by the 2018 cell, 0.1033 PJ.
  - The five E6 rows: the workbook holds 2018 only; the A2 compiler grows them with `A2_Extra_Inputs/A-Xtra_Projections.xlsx` (demand(y) = demand(y-1) x (1 + elasticity(y) x Variation_GDP(y) / 100)).
  - E6TDPASPRI: the B1 runner (block 5) rewrites the private passenger demand as the sum of the private vehicle groups' maximum capacity times occupancy; compiled values are 0.18 percent below A2 in every year (43.137 against 43.214 Gpkm in 2018, 86.950 against 87.106 in 2050).
- Last observed year: 2022 for every typed fuel row (the model documentation names the OLADE SieLAC balance as the source of history). From 2023:
  - electricity rows (residential, commercial, industrial) grow 3.42 percent every year;
  - residential firewood, commercial firewood and commercial biomass are held at 2022;
  - every other typed row follows one yearly path per sector: a first rate in 2023 (commercial -0.45, industrial -0.29, residential 1.48, construction 2.10, gas exports 2.36, aviation 3.62), then from 2024 the transport growth path times a constant: commercial 1.0596, industrial 1.1370, residential 1.2945, construction 1.4780, aviation 1.1303, gas exports 1.1694. The transport path is 3.22 in 2024, 3.12 in 2025, 2.62 in 2030, 1.83 in 2040 and 1.09 in 2050.
- Eight rows are zero in every year: the three agriculture rows, the three "other" rows (E5TOT), industrial hydrogen and kerosene exports.
- Size: the demand rows carry 12,381 kt CO2 eq in 2024 and 21,114 kt in 2050 at the model's own factors. Electricity rows carry 0 because their emissions sit in generation. E6 rows are sized at the 2024 fuel and emissions per unit of demand of the vehicle activity lower limits. Unexplained rows carry 20,972 kt in 2050.

## 3. History check

National sources: the CNE energy information system (sieDO) holds the balance matrix and the sector series for 2000 to 2022, but its report server answered HTTP 473 to every request, from scripts and from the browser pane. OLADE SieLAC shows years after 2010 only after sign-in. Both are listed in `manual_downloads.csv`. The checks therefore use:

1. the 2018 base year of the national energy plan, PEN 2022-2036 (CNE), by sector and fuel in ktep, converted at 0.041868 PJ per ktep (1 tep = 10^7 kcal);
2. the UNSD Energy Balances (international official) for 2018 to 2022, in terajoules, by sector and product group. UNSD gives all oil products as one column, so fuel rows are checked as sums (for example residential LPG plus kerosene against households oil products).

Match rule: within 2 percent or 0.05 PJ, whichever is larger (ASSUMPTION: a difference that small comes from rounding and unit conversion in a published balance).

PEN 2018: 16 of 24 checks match. Firewood, charcoal, kerosene, coke, coal, bagasse plus firewood in industry, and most commercial lines match PEN to the third decimal at 0.041868 PJ per ktep. Rows that do not match:

| Row | Model 2018 PJ | PEN 2018 PJ | Difference |
|---|---|---|---|
| E5INDFOI | 20.408 | 7.109 | +13.299 |
| E5RESELE | 21.242 | 18.446 | +2.796 |
| E5INDDSL | 2.436 | 4.923 | -2.487 |
| E5COMELE | 14.596 | 16.112 | -1.516 |
| E5RESLPG | 21.649 | 22.103 | -0.453 |
| E5INDNGS | 3.931 | 3.833 | +0.098 |
| E5COMDSL | 0.057 | 0.114 | -0.058 |
| road fuel at the vehicle floors (E6 rows) | 85.883 | 108.006 (Tabla 159, Carretero) | -22.122 |

The model's history follows a later edition of the CNE balance than the PEN base year, so a non-match here does not by itself make the row wrong; the CNE matrix (manual download) is needed to settle it.

UNSD 2018-2022: 24 of 105 group-years match. Groups that match in every year: commerce biofuels and waste, biomass exports, oil product exports (zero) and other consumers (zero). Construction oil products and road fuel match in 2 of 5 years. Every other group misses in every year, among them:

- households electricity: model 21.24 to 27.77 PJ against UNSD 17.64 to 21.90;
- industry electricity: model 25.86 to 33.48 against 19.76 to 24.53;
- industry oil products (UNSD manufacturing, construction and mining less construction): model 31.75 in 2018 and 29.03 in 2022 against 22.04 and 51.71;
- agriculture: model zero against 2.8 to 3.3 PJ of oil products and 3.7 to 4.6 PJ of electricity;
- industry coal: model 3.78 PJ in 2021 and 0.02 in 2022 against 3.25 in both years;
- gas exports: model 4.41 PJ in 2022 against 1.44.

Part of the electricity gap is method: the CNE methodology adds non-technical losses (unbilled energy) to residential, commercial and industrial consumption. UNSD may not do the same. `work/history_check_long.csv` holds all 129 checks.

## 4. Projection basis

- Electricity rows (3, method recoverable): the 2022 value grown at 3.41 percent a year, the PEN tendential growth of national electricity demand 2018-2036 (PDF p.225), reproduces every year 2023-2050 within the tolerance (the model uses 3.42). PEN's own sector lines grow differently (residential 2.66, commerce 2.68, industry 3.80 percent a year 2018-2036), and PEN ends in 2036.
- Held rows (3, method recoverable): held at the 2022 value. No document says firewood use stays constant; PEN grows residential firewood 0.9 percent a year.
- Zero rows (8) and E5EXPBIM, E6TRNOMOT (method recoverable): the rule is the value or the mode itself.
- Sector path rows (20, unexplained): the transport path equals the sector growth the model documentation lists (5.29 in 2019, 3.12 in 2025, 2.62 in 2030, 1.83 in 2040, 1.09 in 2050), which it attributes to BCRD and ONE without a table. No BCRD series holds it: transport and storage value added grew 6.05, -12.34, 8.38, 6.41 and 1.27 percent in 2019-2023, and real GDP 4.90, -7.64, 13.66, 5.27 and 2.16. The sector factors have no source. PEN tendential rates for 2024-2036 differ from the model's, for example industrial fuel oil 3.27 against 2.87 percent a year.
- E6 rows (5, unexplained): Variation_GDP is 3.87, -1.52, then 3.5 in every year, which matches neither BCRD nor the finance ministry path. The elasticities are set so that their product with 3.5 gives the documented sector path, and they have no source.
- Share rows (13, unexplained): mode Flat holds the 2018 fleet, occupancy and distance. These base values were not traced.

## 5. Grid losses

| Year | Model transmission loss (pct of input) | OC transmission loss (pct of injections) | Model distribution loss | Distributors unbilled (PEN) | Model total | UNSD losses (pct of electricity available) |
|---|---|---|---|---|---|---|
| 2018 | 1.62 | 1.82 | 12.91 | 32 | 14.33 | 12.97 |
| 2019 | 1.62 | 1.90 | 11.61 | 31 (losses 27, text) | 13.04 | 12.00 |
| 2020 | 1.62 | 1.75 | 11.79 | 33 | 13.23 | 10.29 |
| 2021 | 1.62 | 1.82 | 10.63 | | 12.08 | 10.71 |
| 2022 | 1.62 | 1.60 | 10.63 | | 12.08 | 9.71 |
| 2023 | 1.62 | 1.71 | 10.63 | | 12.08 | |
| 2024 | 1.62 | 1.73 | 10.63 | | 12.08 | |

- Transmission: the ratio 1.0165 sits 0.0 to 0.3 points below the operator's published losses for every year 2018-2024.
- Distribution: the CNE methodology books only technical losses as losses, so the step should hold technical losses only. The distributors' totals (27 to 33 percent) include non-technical losses and are not the right comparison. The model's two steps together (12.1 percent from 2021) are 1.4 to 2.4 points above the UNSD loss share of 2020-2022. No published technical distribution loss by year was read.
- Both ratios are held from 2021 to 2050 with no source.

## 6. GDP basis

- `A-Xtra_Projections.xlsx` drives the five E6 rows. Variation_GDP against official values:

  | Year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 to 2030 |
  |---|---|---|---|---|---|---|---|---|---|
  | Model | 3.87 | -1.52 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 |
  | Official | 4.90 | -7.64 | 13.66 | 5.27 | 2.16 | 4.77 | 2.35 | 3.75 | 5.00 |

  The official values are BCRD real GDP for 2019-2025 and the finance ministry's MFMP 2026-2030, Cuadro 5, for 2026-2030. No official path after 2030 was read.
- The elasticities (1.37 in 2019 to 0.31 in 2050) have no official source.
- `_GDP_Ref.xlsx`: the GDP sheet (68,004 in 2018, then the same growth as above, unit not recorded) is read by the B1 runner only to divide results by GDP. The Elasticities and Intensities sheets are read by no Dominican Republic script. See `gdp_basis.csv`.

## 7. Country note: refinery and exports

- Refinery output: the model forces REF_DSL 12.55, REF_GSL 10.61, REF_FOI 14.42 and REF_LPG 1.58 PJ (lower limits, held from 2021 to 2050), with 1.276 PJ of crude per PJ of product. That is 39.2 PJ of products and 50.0 PJ of crude in 2021. UNSD shows 47.9 PJ of refinery output from 52.8 PJ of crude in 2021, and 49.4 from 54.3 in 2022.
- The output gap is about the jet fuel the model's refinery does not make: PEN's REFIDOMSA yield (Grafico 47) is 16 percent jet, 27 fuel oil, 24 diesel, 21 gasoline, 6 LPG, 2 naphtha and 4 own use and losses. The model's shares of crude are diesel 25.1, gasoline 21.2, fuel oil 28.9 and LPG 3.2 percent.
- International aviation bunkers (15.6 to 24.0 PJ a year in UNSD) are outside the model.
- Forced output is below domestic use for every product (2021: diesel 12.6 PJ against 35.4 PJ of final and vehicle use; gasoline 10.6 against 46.0; LPG 1.6 against 41.1; fuel oil 14.4 against 17.9 of industrial use alone), so the model never has to discard refinery output.
- Exports: the Dominican Republic exports no oil products in UNSD for 2018-2022, and the model has none. Gas exports (re-exports of imported LNG) appear in UNSD only in 2021 (2.01 PJ) and 2022 (1.44 PJ), while the model has 1.20 to 4.41 PJ every year.
- See `hydrocarbon_chain.csv`.

## 8. Recalculation candidates (ranked by 2050 kt CO2 eq at the model's factor)

| Rank | Row | 2050 kt | Current 2035 / 2050 | Proposal 2035 / 2050 | Plain method |
|---|---|---|---|---|---|
| 1 | E6TDPASPRI | 6,651 | 69.95 / 86.95 Gpkm | 60.59 / 77.67 | 2018 base grown with BCRD transport and storage value added 2019-2025, then the PEN road energy rate (1.67 percent) |
| 2 | E6TDPASPUB | 2,845 | 36.63 / 45.53 | 31.73 / 40.67 | same |
| 3 | E5RESLPG | 2,749 | 32.80 / 43.45 PJ | 31.32 / 48.06 | 2022 value at the PEN rate of its own line (2.90 percent) |
| 4 | E5INDFOI | 2,410 | 24.24 / 31.04 | 25.84 / 41.75 | PEN rate 3.25 percent (the 2018 base differs from PEN by 13.3 PJ: settle the history first) |
| 5 | E6TDFRELIG | 2,079 | 12.32 / 15.32 Gtkm | 10.68 / 13.68 | as rank 1 |
| 6 | E5INDCOK | 1,412 | 11.28 / 14.45 | 11.29 / 16.94 | PEN rate 2.74 percent |
| 7 | E5INDNGS | 610 | 8.48 / 10.86 | 10.68 / 20.90 | PEN rate 4.58 percent |
| 8 | E5EXPNGS | 471 | 6.51 / 8.39 | 4.41 / 4.41 | no official projection; hold 2022 |
| 9 | E5INDDSL | 420 | 4.41 / 5.65 | 4.83 / 8.05 | PEN rate 3.47 percent |
| 10 | E6TDFREHEA | 322 | 3.75 / 4.66 | 3.25 / 4.16 | as rank 1 |

Ranks 11 to 25 are the smaller fuel rows, with the same method. Ranks 26 to 38 are the share rows, not sized. The distribution and transmission loss steps are ranks 39 and 40, not sized because their emissions sit in generation. Full list in `recalculation_candidates.csv`.

The PEN rates are held after 2036 in every proposal. The E6 proposals still rest on an untraced 2018 base, and road fuel at the vehicle floors is 16 percent below UNSD and 20 percent below PEN road use in 2018.

## 9. Gates

1. `git status --short` shows only the job folder: PASS (checked before the commit).
2. 54 rows in `demand_basis.csv`, each with one class; 16 + 38 + 0 = 54: PASS.
3. 9 source ids used, all in `sources.csv` with URL and pages; every cited document is in `downloads/`; 4 lines in `manual_downloads.csv`. Page check (`scripts/gates.py`): 139 cited values found on their pages, 0 missing: PASS.
4. No internal file, CLG documentation page or CLG repository in `sources.csv`: PASS.
5. `git diff --check` on the commit: PASS.
