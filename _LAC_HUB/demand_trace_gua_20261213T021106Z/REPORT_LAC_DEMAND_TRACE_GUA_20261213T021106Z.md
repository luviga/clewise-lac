# REPORT LAC_DEMAND_TRACE Guatemala (GUA), stamp 20261213T021106Z

Pull request: #36 (draft).

Branch job/demand-gua from main at the #34 merge; the start tree equals the tree the brief names, so main had not moved. No model file, workbook, input table or configuration row was changed.

Source order follow-up (second job commit after the draft opened): national official sources first, an international one only where no national source publishes the value. The trace cited one international source, the World Bank GDP in constant 2015 US dollars, for the _GDP_Ref.xlsx GDP levels of 2018 to 2020. It is replaced by two Banguat tables (section 4). No international source remains: all 20 sources in sources.csv are national official. No demand row and no loss step used the World Bank, so the demand counts below are unchanged. No file had been added to downloads/ by hand, so the balances of 2019, 2020 and 2022 and the vehicle registry are still pending.

## 1. Counts

43 rows in sheet Demand_Projection of the model's demand workbook (29 demand rows and 14 transport share rows): 25 User defined, 14 Flat, 4 GDP coupling, as the hub counted.

| Mode | sourced | method recoverable | unexplained | Total |
|---|---|---|---|---|
| User defined | 0 | 5 | 20 | 25 |
| Flat | 0 | 14 | 0 | 14 |
| GDP coupling | 0 | 0 | 4 | 4 |
| Total | 0 | 19 | 24 | 43 |

The 19 method recoverable rows are zero rows (placeholders, cement split rows and kerosene rows that the balance shows at zero since 2021) and single-mode transport shares fixed at 1 or 0. Every row with a material value is unexplained: no official document holds the projected values or the rates, and no one-sentence rule with sourced inputs reproduces them.

Workbook reaching the compiled file: A-O_Demand.xlsx equals the compiled BAU SpecifiedAnnualDemand in all 737 typed cells (E5INDCOK 28.343 PJ in 2024). The A2 compiler reads only this file. A-O_Demand_COMPLETED.xlsx differs in 395 cells and A-O_Demand_Guatemala.xlsx in one substantive cell (see GAPS).

## 2. History check (step 2)

Source: the national energy balance of the Ministerio de Energia y Minas (MEM) for 2018, 2021, 2023 and, as a check on the first projected year, 2024. The balances of 2019, 2020 and 2022 could not be opened (MEM blocks scripts and the in-app browser) and are listed in manual_downloads.csv; those years are not yet checked. The model's last observed year is 2023 for every typed row (2024 is the first year of the constant rates).

Conversion. The balance is in kBEP and states no PJ factor. MEM's own conversion table (balance report 2010, PDF p.8) gives 1 MWh of electricity = 0.6196 BEP, so 1 BEP = 1.614 MWh = 5.810 GJ. The recent balances still use it: their electricity imports and exports in kBEP against the regulator's GWh give 1.614 GWh per kBEP in 2018 and 2021 (conversion_check.csv; 1.58 to 1.60 in 2023). The model's rows equal the balance in kBEP converted at 6.1178 GJ per BEP (5.8 million Btu).

Result:

- Every balance-derived row above 0.05 PJ is 5.3 percent above the balance at MEM's conversion in 2018, 2021 and 2023, and equal to the balance in kBEP: E5COMELE, E5COMFIR, E5INDDSL, E5INDGSL, E5INDLPG, E5INDELE, E5INDCOK, E5INDFOI, E5RESLPG, E5RESELE, E5RESFIR. The cause is the one conversion factor, and it carries into every projected year. For example, E5RESFIR 2023 is 339.69 PJ in the model against 322.62 PJ in the balance.
- E5COMGSL and E5COMLPG are also 5.3 percent high but stay within 0.05 PJ, so they match by the absolute tolerance.
- Zero rows match: kerosene rows (zero since 2021), the biomass, biogas, hydrogen and cement rows, and the transport placeholders.
- E5EXPLPG: 2023 model 5.867 PJ, balance 5.094 PJ (held 2022 value; 2024 balance 7.87 PJ).
- E5EXPELE: the model is zero; the balance gives 9.00 PJ (2018), 4.02 (2021), 3.83 (2023).
- E5EXPCRU: 2023 model zero, balance 3.24 PJ (2024: 6.51 PJ).
- Road transport (the four GDP-coupled rows, checked as a group through the solved BAU fuel use): transport gasoline is 9.6, 12.3 and 9.6 percent above the balance transport column in 2018, 2021 and 2023. Transport diesel is 45.5, 46.9 and 40.1 percent below it (36.1 PJ against 66.3 PJ in 2018, 47.5 against 79.2 in 2023). Aviation kerosene (4.4, 3.5 and 5.3 PJ) has no row.
- The share rows have no balance counterpart (the balance has no passenger or tonne kilometres).

First projected year against the 2024 balance (history_check.csv, at MEM's conversion): E5INDCOK 28.34 PJ against 30.04 (-5.7 percent; +20 percent observed growth 2023 to 2024 against the model's 7.5), E5INDFOI +19.6 percent, E5RESLPG and E5INDLPG +9.2 percent, E5INDELE +6.7, E5RESFIR +5.6, E5RESELE +0.6, E5EXPLPG -25.5 percent.

## 3. Projection basis (step 3)

All typed rows grow at one constant rate every year from 2024 to 2050 (demand_basis.csv):

| Row | Rate from 2024 | 2024 / 2035 / 2050 PJ | What it is close to |
|---|---|---|---|
| E5INDCOK | 7.50 | 28.34 / 62.81 / 185.86 | Banguat's preliminary real GDP growth of 2021, 7.5 percent, quoted in PEG 2022-2052 (p.41); no document gives it as a petcoke projection |
| E5RESLPG, E5INDLPG, E5COMLPG | 6.88 | 21.66 / 45.02 / 122.16 (residential) | the rate of the gasoline rows; their own 2022 to 2023 growth was 3.65 percent |
| E5INDGSL, E5COMGSL | 6.88 | 2.00 / 4.15 / 11.28 (industry) | the rows' own 2022 to 2023 growth (6.88 to 6.89 percent), held 27 years; 2022 not yet checked |
| E5COMELE | 4.58 | 12.62 / 20.66 / 40.48 | none; national electricity growth in the plans is 3.02 (PEG 2024-2054 medium) and 2.85 (PEG 2022-2052 medium) |
| E5INDDSL | 3.96 | 7.54 / 11.56 / 20.70 | none |
| E5INDELE | 3.91 | 18.57 / 28.31 / 50.31 | none (same plans) |
| E5RESFIR, E5COMFIR | 3.34 | 351.04 / 503.80 / 824.54 (residential) | none; the balance itself grows firewood 3.01 percent a year 2021 to 2024 |
| E5RESELE | 2.91 | 16.88 / 23.14 / 35.59 | near the 2.85 percent national medium case of PEG 2022-2052, which is not residential |
| E5INDFOI | 0.98 | 8.68 / 9.67 / 11.20 | none |
| E5EXPLPG | held | 5.867 from 2022 | not the 2023 or 2024 balance |

Each rate equals the row's first projected step (2023 to 2024) and no longer window of its own history, except the gasoline rows. The expansion plans give electricity growth for the country as a whole, not by sector, and no plan gives a fuel projection.

Transport (GDP coupled): the 2018 base of each demand is fleet times occupancy times annual distance in the workbook's share rows (reproduced exactly). Every later year, 2019 to 2024 included, is computed: previous year times (1 + elasticity times GDP growth). GDP growth is 3.2 percent for 2019 to 2023 and 3.8 percent from 2024, and the elasticities are typed in A2_Extra_Inputs/A-Xtra_Projections.xlsx. The fleet counts are not yet sourced (vehicle registry blocks scripts). Occupancy, distance and elasticities carry no source. All four are unexplained.

## 4. GDP basis (gdp_basis.csv, gdp_basis_years.csv)

- The GDP that drives transport is in A-Xtra_Projections.xlsx, not in _GDP_Ref.xlsx. Its 3.8 percent a year from 2024 equals the high GDP case of PEGT 2020-2034 (p.28 printed, sourced). Its 3.2 percent for 2019 to 2023 appears in no plan. Banguat's observed growth is 4.02, -1.79, 8.04, 4.15 and 3.52 percent (average 3.54).
- _GDP_Ref.xlsx GDP feeds only an output column (externality cost per unit of GDP); no demand uses it. Its 2018 to 2020 levels (68,004; 70,634; 69,561 million constant 2015 US dollars) are method recoverable from Banguat alone: Banguat's 2015 GDP in US dollars (population 15,567.4 thousand times GDP per capita 3,994.2 dollars, table 5: 62,179 million), carried forward by Banguat's real GDP volume (table 1.1), gives 68,053; 70,787; 69,524, within 0.22 percent. Banguat does not print GDP in constant 2015 dollars, so the class is method recoverable, not sourced. Its 2020 growth of -1.52 percent is an earlier estimate of Banguat's -1.79. Its growth of 3.5 percent for 2021 to 2023 is unexplained (Banguat: 8.04, 4.15, 3.52), and its 3.8 percent from 2024 is the PEGT 2020-2034 high case.
- The Elasticities and Intensities sheets of _GDP_Ref.xlsx are read by no script.
- Counts by class in gdp_basis.csv (9 inputs): sourced 2, method recoverable 1, unexplained 6 (before the follow-up: sourced 3, method recoverable 0, unexplained 6).

## 5. Grid losses (step 4, loss_basis.csv)

| Year | Model ELE_TRANS loss (share of input) | AMM transmission loss (share of production) | Balance total loss (share of final use plus loss) | Implied distribution loss | Model ELE_DIST loss |
|---|---|---|---|---|---|
| 2018 | 2.88 | 2.97 | 12.48 | 9.40 | 0 |
| 2019 | 3.02 | 3.11 | pending | pending | 0 |
| 2020 | 3.00 | 3.09 | pending | pending | 0 |
| 2021 | 3.20 | 3.30 | 12.70 | 9.79 | 0 |
| 2022 | 3.38 | 3.5 | pending | pending | 0 |
| 2023 | 3.20 | 3.3 | 12.60 | 9.59 | 0 |
| 2024 | 3.20 | 3.1 | 13.17 | 10.40 | 0 |
| 2025 | 3.20 | 2.91 | | | 0 |

ELE_TRANS follows the AMM transmission losses within 0.12 points in 2018 to 2023 (its source is the AMM statistical report of each year). The ratio held after 2024 (1.033 to 2033, 1.0314 from 2034) has no source. ELE_DIST is 1.0 in every year, while the national balance books total electricity losses of 12.5 to 13.2 percent. Less the AMM transmission part, that leaves a distribution loss of 9.4 to 10.4 percent of the energy entering distribution, which the model leaves out.

## 6. Country notes (step 5, Guatemala)

E5INDCOK history against the balance: the model holds 6.98 PJ (2018), 16.34 (2019, +134 percent), 17.94 (2020), 16.42 (2021), 27.83 (2022, +69 percent), 26.37 (2023). In kBEP the balance gives industrial petcoke of 1,140.50 (2018), 2,683.80 (2021), 4,309.59 (2023) and 5,170.16 (2024). The model equals these in kBEP, so the jumps are in the official balance. Two facts bear on the 2019 jump. The 2018 balance also books 947.08 kBEP of petcoke as own use (consumo propio), outside industry, so total petcoke final use in 2018 was 2,087.58 kBEP. From 2021 the balance books no petcoke own use. Against that 2018 total, the model's 2019 value is +28 percent, not +134. The balances of 2019 and 2022, which would show where the classification changed, are pending. The constant 7.5 percent has no source as a projection (section 3). The constant 6.9 percent rates (6.88) of the LPG and gasoline rows have no source either; for the gasoline rows they are the rows' own 2022 to 2023 growth.

## 7. Recalculation candidates (step 6, recalculation_candidates.csv), by 2050 emissions at the model's factors

A cross-cutting proposal comes first, because it applies to every balance-derived row: convert the balance at MEM's 0.6196 BEP per MWh (5.810 GJ per BEP). That lowers every such row by 5.0 percent; in 2024 the 5,937 kt of the fossil typed rows (LPG exports and electricity left out) would fall by about 299 kt.

1. Road transport (four GDP-coupled rows and four share rows): 23,640 kt in 2050 (solved road fuel 332.9 PJ). Proposed: set the base so solved transport gasoline and diesel equal the balance transport column (2018 to 2024), grow with Banguat's observed GDP to 2024 and 3.8 percent after. The elasticities need a source or a hub decision. Values need a model run.
2. E5INDCOK: 18,170 kt. 28.34 / 62.81 / 185.86 PJ. Proposed: 2024 balance at MEM's conversion (30.04 PJ) grown with the model's GDP path (3.8 percent) at elasticity 1, giving 45.28 PJ in 2035 and 79.22 in 2050.
3. E5RESLPG: 7,715 kt. Same method: 29.90 and 52.32 PJ (model 45.02 and 122.16).
4. E5INDELE: 4,413 kt at the model's BAU grid factor (87.7 kt per PJ in 2050). PEG 2024-2054 medium growth (3.02 percent): 24.14 and 37.72 PJ.
5. E5COMELE: 3,551 kt. Same: 16.73 and 26.14 PJ (model 20.66 and 40.48).
6. E5RESELE: 3,122 kt. Same: 23.28 and 36.38 PJ.
7. E5INDLPG: 2,004 kt. GDP method: 7.77 and 13.59 PJ (model 11.69 and 31.73).
8. E5INDDSL: 1,538 kt. 11.07 and 19.37 PJ.
9. ELE_DIST: 1,204 kt from the missing distribution loss in 2050. Proposed ratio 1.1086 (average distribution loss 9.8 percent), held; extra generation 7.83 PJ in 2035 and 13.72 PJ in 2050.
10. E5INDFOI: 869 kt. 10.94 and 19.14 PJ (the 2024 balance is 12 percent below the model's 2024 value, then grows faster).
11. E5INDGSL: 785 kt. 2.90 and 5.07 PJ.
12. E5EXPLPG: 371 kt, which the model counts as combustion emissions on exported LPG. Proposed: observed exports to 2024 (7.87 PJ), held, and no combustion factor on exports.
13. E5COMLPG: 200 kt. 0.78 and 1.36 PJ.
14. E5COMGSL: 196 kt. 0.72 and 1.27 PJ.
15. E5RESFIR and 16. E5COMFIR: no CO2e factor in the model. Proposed: the balance's own firewood growth 2021 to 2024 (3.01 percent): 460.75 and 719.35 PJ residential (model 503.80 and 824.54).
17. E5EXPELE and 18. E5EXPCRU: no emissions. Observed exports to 2024 held: 3.69 and 6.51 PJ.
19. ELE_TRANS after 2024: hold the AMM 2025 share (2.91 percent, ratio 1.0300).

The GDP-path method for fuels (elasticity 1 on 3.8 percent) is a proposal for the hub; no official projection of those fuels exists.

## 8. Gates

1. git status shows only the job folder (checked before each commit; downloads/ is ignored).
2. 43 inventory rows, 43 basis rows, each with one class: 0 sourced + 19 method recoverable + 24 unexplained = 43.
3. 20 source_ids used in the tables, all 20 in sources.csv with URL and page or table, and every one of them in downloads/ (ignored); the four documents that could not be opened are in manual_downloads.csv. All 166 transcribed values were found on their cited page or file (scripts/check_values.py, work/value_check.csv).
4. No internal file, CLG documentation page or CLG repository is a source: sources.csv hosts are mem.gob.gt, amm.org.gt, cnee.gob.gt and banguat.gob.gt.
5. git diff --check clean on each commit, the follow-up commit included.
