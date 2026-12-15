# REPORT LAC_DEMAND_TRACE Dominican Republic (DR), stamp 20261213T024646Z

Pull request: #40 (draft; the number was added in a second, report-only commit, see GAPS, incidents).

Follow-up (third commit): the history check now runs against the national balance of the CNE, row by row, 2018 to 2024, from the original sieDO exports (section 3). The UN balances stay only where the CNE publishes no value. Classes are unchanged.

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
- Last observed year: 2022 for every typed fuel row. The model documentation names the OLADE SieLAC balance as the source of history; the values are those of the CNE balance (section 3). From 2023:
  - electricity rows (residential, commercial, industrial) grow 3.42 percent every year;
  - residential firewood, commercial firewood and commercial biomass are held at 2022;
  - every other typed row follows one yearly path per sector: a first rate in 2023 (commercial -0.45, industrial -0.29, residential 1.48, construction 2.10, gas exports 2.36, aviation 3.62), then from 2024 the transport growth path times a constant: commercial 1.0596, industrial 1.1370, residential 1.2945, construction 1.4780, aviation 1.1303, gas exports 1.1694. The transport path is 3.22 in 2024, 3.12 in 2025, 2.62 in 2030, 1.83 in 2040 and 1.09 in 2050.
- Eight rows are zero in every year: the three agriculture rows, the three "other" rows (E5TOT), industrial hydrogen and kerosene exports.
- Size: the demand rows carry 12,381 kt CO2 eq in 2024 and 21,114 kt in 2050 at the model's own factors. Electricity rows carry 0 because their emissions sit in generation. E6 rows are sized at the 2024 fuel and emissions per unit of demand of the vehicle activity lower limits. Unexplained rows carry 20,972 kt in 2050.

## 3. History check

Source order: the national balance of the CNE first; an international source only where the CNE publishes no value.

Sources (original exports of the CNE energy information system, sieDO, of 10 March 2026; `sources.csv`):

- 2018-2022: Series de oferta y demanda, terajoules, one block per year, aggregate rows (Residencial; Comercial, servicios y publico; Industrial; Construccion y otros; Transporte carretero; Agro y pesca; Exportacion). The Matriz de balance energetico export holds the same 2,199 values for 2018-2022, equal cell for cell.
- 2023-2024: the series ends in 2022, so the Consumo por sectores exports (electricity, hydrocarbons, coal and coke, renewables) and the hydrocarbon export report are used. They are in physical units (GWh, thousand barrels, million m3, thousand t, thousand bep), one block per year and sub-sector.
- Conversion: the CNE's own factor per fuel, the series value in TJ divided by the same cell in physical units. It is one constant per fuel in every sector and year 2018-2022, for example 3.598240 TJ per GWh, 5.815202 TJ per thousand barrels of diesel and 34.727201 TJ per million m3 of natural gas. All factors are listed in `sources.csv`. Summed over the sub-sectors of each aggregate row and converted this way, the sector exports reproduce the series in all 175 aggregate cells of 2018-2022 (`work/cne_sector_vs_series.csv`), so the 2023-2024 values follow the balance's own method.
- Match rule: within 2 percent or 0.05 PJ, whichever is larger (ASSUMPTION: a difference that small comes from rounding and unit conversion in a published balance).

Results (`history_check.csv`, 267 checks):

- 2018-2022, observed years of the model: 159 of 165 row-years match. The model sits a median 0.067 percent above the CNE terajoules, which is the ratio of 41.868 to 41.84 GJ per tep: the CNE terajoule export converts at 41.84 (3.598240 TJ per GWh is 0.086 tep per MWh at 41.84), and the model values match the same balance read in ktep at 41.868. The six rows that do not match:

  | Row | Years | Model PJ | CNE PJ | What the CNE books |
  |---|---|---|---|---|
  | E5INDCOA | 2022 | 0.019 | 4.056 | 137.82 thousand t of coal in cement and ceramics plus 0.66 in sugar mills; the model keeps the sugar mills alone |
  | E5INDBIM | 2022 | 6.693 | 5.469 | firewood 89.64 thousand t plus bagasse 709.38 thousand bep |
  | E5EXPBIM | 2019-2022 | 0.103 each year | 0 | charcoal exports in 2018 only (2.53 thousand t); the Flat mode holds the 2018 value |

- Zero rows: agriculture (row Agro y pesca empty in every year), the three E5TOT rows, industrial hydrogen and kerosene exports match the CNE, which books nothing there.
- 2023-2024, projection years of the model against CNE observed values: 40 of 66 row-years match, 24 do not, 2 cannot be checked. Largest differences in 2024:
  - commercial electricity 17.72 PJ against 24.53 (23.60 in 2023, 16.57 in 2022);
  - natural gas exports 4.69 against 0.03 (0.06 in 2023);
  - industrial coal 0.02 against 4.58;
  - industrial electricity 35.78 against 38.77;
  - residential firewood 15.00 against 13.75;
  - industrial fuel oil 17.63 against no value: the hydrocarbon sector export has no fuel oil block after 2022.
- Road fuel (E6 rows) at the vehicle activity lower limits against the CNE road transport row (diesel, gasoline, LPG and natural gas): 2 of 7 years match (2018: 85.88 against 85.70 PJ; 2020). The model sits 2.6 to 4.6 percent below in the other years (2024: 104.01 against 106.89).
- Domestic aviation (E5TACKER, E5TACGSL): the CNE books all jet fuel and aviation gasoline under air transport and leaves its bunker row empty, so it has no domestic line. Here the UN balances stay as the international fallback: 0 of 5 years match (2022: model 1.46 PJ, UNSD 1.36).
- PEN 2018 base year (CNE plan, ktep at 0.041868 PJ per ktep): 16 of 24 lines match. PEN draws on an earlier edition of the balance: residential electricity 18.45 PJ in PEN, 21.23 in the balance and 21.24 in the model; industrial fuel oil 7.11 in PEN, 20.39 in the balance and 20.41 in the model. The balance settles these rows in favour of the model.

The CNE methodology adds non-technical losses (unbilled energy) to residential, commercial and industrial consumption, and the model's electricity rows follow the balance, so they include those losses.

## 4. Projection basis

- Electricity rows (3, method recoverable): the 2022 value grown at 3.41 percent a year, the PEN tendential growth of national electricity demand 2018-2036 (PDF p.225), reproduces every year 2023-2050 within the tolerance (the model uses 3.42). PEN's own sector lines grow differently (residential 2.66, commerce 2.68, industry 3.80 percent a year 2018-2036), and PEN ends in 2036.
- Held rows (3, method recoverable): held at the 2022 value. No document says firewood use stays constant; PEN grows residential firewood 0.9 percent a year.
- Zero rows (8) and E5EXPBIM, E6TRNOMOT (method recoverable): the rule is the value or the mode itself.
- Sector path rows (20, unexplained): the transport path equals the sector growth the model documentation lists (5.29 in 2019, 3.12 in 2025, 2.62 in 2030, 1.83 in 2040, 1.09 in 2050), which it attributes to BCRD and ONE without a table. No BCRD series holds it: transport and storage value added grew 6.05, -12.34, 8.38, 6.41 and 1.27 percent in 2019-2023, and real GDP 4.90, -7.64, 13.66, 5.27 and 2.16. The sector factors have no source. PEN tendential rates for 2024-2036 differ from the model's, for example industrial fuel oil 3.27 against 2.87 percent a year.
- E6 rows (5, unexplained): Variation_GDP is 3.87, -1.52, then 3.5 in every year, which matches neither BCRD nor the finance ministry path. The elasticities are set so that their product with 3.5 gives the documented sector path, and they have no source.
- Share rows (13, unexplained): mode Flat holds the 2018 fleet, occupancy and distance. These base values were not traced.

## 5. Grid losses

| Year | Model transmission loss (pct of input) | OC transmission loss (pct of injections) | Model distribution loss | Distributors unbilled (PEN) | Model total | CNE technical losses, GWh | CNE technical losses (pct of final use plus losses) |
|---|---|---|---|---|---|---|---|
| 2018 | 1.62 | 1.82 | 12.91 | 32 | 14.33 | 2,832.6 | 14.14 |
| 2019 | 1.62 | 1.90 | 11.61 | 31 (losses 27, text) | 13.04 | 2,734.6 | 12.61 |
| 2020 | 1.62 | 1.75 | 11.79 | 33 | 13.23 | 2,757.9 | 12.83 |
| 2021 | 1.62 | 1.82 | 10.63 | | 12.08 | 2,972.9 | 12.54 |
| 2022 | 1.62 | 1.60 | 10.63 | | 12.08 | 3,020.3 | 12.23 |
| 2023 | 1.62 | 1.71 | 10.63 | | 12.08 | 2,096.1 | 7.88 |
| 2024 | 1.62 | 1.73 | 10.63 | | 12.08 | 2,186.9 | 7.87 |

- Transmission: the ratio 1.0165 sits 0.0 to 0.3 points below the operator's published losses for every year 2018-2024.
- Total: the CNE books only technical losses of the SENI as losses. The model's two steps together lose within 0.5 points of the CNE technical losses for 2018-2022. In 2023 and 2024 the CNE technical losses fall by about 900 GWh, to 7.9 percent, while the model holds 12.1 percent, 4.2 points above. The same years show a jump in CNE commercial electricity (section 3); the exports read do not say whether the CNE changed its method.
- The distributors' totals (27 to 33 percent) include non-technical losses and are not the right comparison.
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

- Refinery output: the model forces REF_DSL 12.55, REF_GSL 10.61, REF_FOI 14.42 and REF_LPG 1.58 PJ (lower limits, held from 2021 to 2050), with 1.276 PJ of crude per PJ of product. These are the CNE 2021 refinery outputs of the four products (12.68, 10.72, 14.57 and 1.60 PJ), each about 1 percent lower. In 2018 and 2022 the CNE outputs differ (2022: diesel 10.45, gasoline 9.75, fuel oil 13.82, LPG 1.46).
- The CNE refinery also makes 6.99 PJ of jet fuel, 0.29 of kerosene and 1.90 of refinery gas in 2021, which the model's refinery does not make. Crude input is 51.22 PJ in the CNE and 49.99 in the model at the lower limits.
- The model's shares of crude are diesel 25.1, gasoline 21.2, fuel oil 28.9 and LPG 3.2 percent; PEN's REFIDOMSA yield (Grafico 47) is 24, 21, 27 and 6, plus 16 percent jet.
- Forced output is below domestic use for every product (2021: diesel 12.6 PJ against 35.4 PJ of final and vehicle use; gasoline 10.6 against 46.0; LPG 1.6 against 41.1; fuel oil 14.4 against 17.9 of industrial use alone), so the model never has to discard refinery output.
- Exports: the CNE books no oil product exports 2018-2022, and the model has none. Natural gas exports (re-exports of imported LNG) match the CNE every year 2018-2022 (1.20 to 4.47 PJ). They then fall to 0.06 PJ in 2023 and 0.03 in 2024, while the model grows them to 4.69 PJ in 2024.
- Aviation: the CNE books 10.2 (2020) to 23.8 PJ of jet fuel a year under air transport, domestic and international together. International bunkers come only from the UN balances (15.6 to 24.0 PJ a year) and are outside the model.
- Refinery 2023-2024: not checked. The series ends in 2022 and the copy of the hydrocarbon centre balance found was edited after export (`manual_downloads.csv`).
- See `hydrocarbon_chain.csv`.

## 8. Recalculation candidates (ranked by 2050 kt CO2 eq at the model's factor)

| Rank | Row | 2050 kt | Current 2035 / 2050 | Proposal 2035 / 2050 | Plain method |
|---|---|---|---|---|---|
| 1 | E6TDPASPRI | 6,651 | 69.95 / 86.95 Gpkm | 60.59 / 61.60 | 2018 base grown with BCRD transport and storage value added 2019-2025, then the PEN road energy rate (1.67 percent) to 2036, held after |
| 2 | E6TDPASPUB | 2,845 | 36.63 / 45.53 | 31.73 / 32.26 | same |
| 3 | E5RESLPG | 2,749 | 32.80 / 43.45 PJ | 31.04 / 31.94 | CNE 2024 value (22.67 PJ) at the PEN rate of its own line (2.90 percent) to 2036, held after |
| 4 | E5INDFOI | 2,410 | 24.24 / 31.04 | 25.84 / 26.68 | 2022 balance value (no CNE value for 2023-2024) at the PEN rate 3.25 percent |
| 5 | E6TDFRELIG | 2,079 | 12.32 / 15.32 Gtkm | 10.68 / 10.85 | as rank 1 |
| 6 | E5INDCOK | 1,412 | 11.28 / 14.45 | 11.24 / 11.55 | CNE 2024 value at the PEN rate 2.74 percent |
| 7 | E5INDNGS | 610 | 8.48 / 10.86 | 11.13 / 11.64 | CNE 2024 value at the PEN rate 4.58 percent |
| 8 | E5EXPNGS | 471 | 6.51 / 8.39 | 0.03 / 0.03 | CNE 2023 and 2024 values, then hold 2024 |
| 9 | E5INDDSL | 420 | 4.41 / 5.65 | 4.98 / 5.15 | CNE 2024 value at the PEN rate 3.47 percent |
| 10 | E6TDFREHEA | 322 | 3.75 / 4.66 | 3.25 / 3.30 | as rank 1 |

- Ranks 11 to 26 are the smaller fuel rows. Where the CNE publishes a 2024 value the method starts from it, otherwise from the 2022 balance value.
- Two of them carry more than their rank shows:
  - E5INDCOA (rank 23) and E5INDBIM (rank 19): set 2022 to the CNE value, then grow the CNE 2024 value. For coal this gives 7.23 PJ and 689 kt CO2 eq in 2050 at the model's factor, against 0.035 PJ and 3 kt now.
  - E5EXPBIM (rank 26): set 2019 onwards to zero, as the CNE books no charcoal exports after 2018.
- Ranks 27 to 39 are the share rows, not sized. The distribution and transmission loss steps are ranks 40 and 41, not sized because their emissions sit in generation. The distribution proposal now uses the CNE technical losses of 2018-2024. Full list in `recalculation_candidates.csv`.
- The PEN rates are held after 2036 in every proposal. The first version of this table grew the 2050 proposals through 2050 although the method held them after 2036; corrected here.
- The E6 proposals still rest on an untraced 2018 base. Road fuel at the vehicle floors is 0.2 percent above the CNE road transport row in 2018 and 2.6 to 4.6 percent below it in 2019 and 2021-2024.

## 9. Gates

Rerun for the follow-up commit:

1. `git status --short` shows only the job folder: PASS (checked before the commit).
2. 54 rows in `demand_basis.csv`, each with one class; 16 + 38 + 0 = 54: PASS.
3. 17 source ids used, all in `sources.csv` with URL and pages; every cited document is in `downloads/`; 2 lines in `manual_downloads.csv`. Page check (`scripts/gates.py`): 139 cited printed values found on their pages, 0 missing. CNE check: a second reading of the raw exports (the matrix for 2018-2022, the sector exports for 2023-2024) reproduces all 208 CNE values of `history_check.csv`, and the 13 conversion factors in `sources.csv` equal the derived ones: PASS.
4. No internal file, CLG documentation page or CLG repository in `sources.csv`; no machine path or cloud folder path in the tracked files: PASS.
5. `git diff --cached --check` on the commit: PASS.
