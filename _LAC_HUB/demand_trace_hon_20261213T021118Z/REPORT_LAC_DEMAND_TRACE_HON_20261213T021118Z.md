# REPORT LAC_DEMAND_TRACE Honduras (HON), stamp 20261213T021118Z

Pull request: #37 (draft). Branch `job/demand-hon`, started from `main` after #34; the start tree matched the brief. No model file, workbook, input table or config row changed.

Model: `areas/Honduras/HON_ENERGY`. Every number below is read from the compiled BAU files of that folder, from the job's tables, or from a downloaded official document named in `sources.csv`.

Source order (follow-up commit on the same branch): every comparison value is now national. GDP comes from the central bank (BCH), population from the statistics institute (INE), and the balances and plans from the energy secretariat and the system operator. The World Bank GDP and population series and the UN population series of the first commit are no longer cited for any value; the UN file stays in `sources.csv` only to show where the model's side-sheet population comes from (section 7). The counts by class do not change.

## 1. Counts

57 rows in `Demand_Projection` of `A1_Outputs/A-O_Demand.xlsx`: 43 User defined, 10 Flat (nine vehicle share rows and E6TRNOMOT), 4 GDP coupling. This equals the brief's table.

| Mode | sourced | method recoverable | unexplained | Total |
|---|---|---|---|---|
| User defined | 0 | 13 | 30 | 43 |
| Flat | 0 | 1 | 9 | 10 |
| GDP coupling | 0 | 0 | 4 | 4 |
| Total | 0 | 14 | 43 | 57 |

Method recoverable: the three electricity rows (E5INDELE, E5RESELE, E5COMELE), LPG exports (E5EXPLPG), nine rows held at zero (E5TOTGSL, E5TOTELE, E5INDCOK, E5INDHYD, E5INDBGS, E5COMKER, E5AGRELE, E5AGRFIR, E5AGRBGS) and E6TRNOMOT (zero). No row is `sourced`: no document prints the model's projected values or one rate for the whole horizon; the electricity rows use a printed rate path to 2040 and a held rate after it.

Size of the classes in emissions at the model's own factors (sum of `kt_co2e` in `demand_basis.csv`): 2024 total 7,816 kt CO2 eq, 2050 total 12,932 kt, of which 2050 unexplained rows 12,211 kt and method recoverable rows 721 kt (LPG exports; electricity rows carry no direct emissions).

## 2. Which workbook reaches the compiled file

`A-O_Demand.xlsx` reaches `A2_Output_Params/BAU` unchanged for every row (largest difference below 1e-15 PJ). `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv` equals A2 for every row except E5EXPLPG: `B1_Scenario_Config.xlsx`, sheet Efficiency, BAU row, method Exact, replaces the workbook's LPG exports from 2025 with 11.4114 PJ in every year (the workbook has 4.1 percent a year, 39.25 PJ in 2050). The variant `A-O_Demand_Honduras.xlsx` equals the workbook to machine precision; `A-O_Demand_COMPLETED.xlsx` differs by up to 5e-5 PJ (rounding). The Honduras compiler takes the GDP coupling from `A2_Extra_Inputs/A-Xtra_Projections.xlsx`, not from `_GDP_Ref.xlsx` (section 7).

## 3. History check (step 2)

Balances: the national energy balance (Balance Energetico Nacional, BEN) of each year 2018 to 2024 from the energy secretariat (HON-BEN2018 to HON-BEN2024), matrix pages listed in `sources.csv`. Values are printed in thousand barrels of oil equivalent (kBEP). Conversion: 1 GWh = 0.6196 kBEP, printed in BEN 2025 (PDF p.51 and p.53, citing OLADE 2017), so 1 kBEP = 0.0058102 PJ. The model's values imply 1 kBEP = 3.6/0.62 TJ = 0.0058065 PJ, 0.07 percent lower, well inside the tolerance.

ASSUMPTION: a row matches when the model value is within 2 percent of the balance value or within 0.05 PJ, whichever is larger, because a published balance is rounded to whole or two-decimal kBEP and converted with a rounded factor.

Mapping: exports to EXPORTACION; E5TACKER to all transport kerosene and jet fuel (aviation plus a small unspecified cell); E5TACGSL to aviation gasoline; industry to INDUSTRIAL (which includes mines and construction from 2020), and to Industria plus Construccion where construction is its own row (2018, 2019, 2023; the industrial diesel of 2023 is 973.80 + 115.84 = 1,089.64 kBEP in both); E5INDBIM to bagasse; E5RESBIM to charcoal; residential, commercial and agriculture one to one. The three E5TOT rows have no balance cell (21 row-years, values 0 to 0.001 PJ).

Result: 280 row-years compared in 40 rows; 271 match, 9 do not, in 6 rows:

| Row | Year | Model PJ | Balance PJ | Difference PJ | What the balance holds |
|---|---|---|---|---|---|
| E5EXPELE | 2019 | 0.021 | 1.944 | -1.922 | 334.5 kBEP electricity exports |
| E5EXPELE | 2020 | 0.000 | 1.650 | -1.650 | 284 kBEP electricity exports |
| E5INDBIM | 2018 | 2.361 | 0.000 | +2.361 | all bagasse under autoproducers, none as industrial final use |
| E5INDELE | 2018 | 8.333 | 7.611 | +0.722 | 1,310 kBEP |
| E5INDELE | 2019 | 9.669 | 8.253 | +1.415 | 1,420.5 kBEP |
| E5INDELE | 2020 | 7.927 | 7.495 | +0.432 | 1,290 kBEP |
| E5INDGSL | 2018 | 0.451 | 1.429 | -0.978 | Industria 78 plus Construccion y otros 168 kBEP; the model holds the 78 only |
| E5INDCOK | 2018 | 4.688 | 4.148 | +0.539 | 714 kBEP |
| E5INDCOK | 2019 | 4.899 | 4.332 | +0.567 | 745.6 kBEP |

The coke difference is the same factor in both years (model 13 percent above, as if a different heat content were used). No later edition prints the model's industrial electricity of 2018 to 2020; because of it the model's final electricity is 4.0 percent (2018) and 5.3 percent (2019) above the balance, then within 2 percent from 2020 (`work/electricity_sum_check.csv`). Matches close to the limit: E5RESELE +1.96 percent (2018), +1.87 (2021), +1.98 (2022); E5RESFIR -1.53 percent (2018); E5INDLPG 2019 +2.6 percent but 0.026 PJ.

Petroleum coke: balances 2020 to 2024 put all coke under autoproducers, none as industrial final use; the model follows this with E5INDCOK = 0 from 2020.

Road transport (the GDP-coupled rows have no balance row in Gpkm or Gtkm): model road fuel at its vehicle activity floors against the balance road, maritime and unspecified transport (`work/road_fuel_check.csv`). The model is 11.5 percent above in 2018, 7.7 above in 2019, then below: -2.9 (2020), -11.6 (2021), -6.2 (2022), -14.2 (2023), -22.7 percent (2024: 10,826 against 14,012 kBEP; diesel -18.2, gasoline -26.7 percent).

The 2019 matrix is a picture in the PDF; it was read by eye from the enlarged image (`work/ben2019_matrix_read_by_eye.csv`). Every other matrix was read from the PDF text by `scripts/read_ben_matrix.py`; five cells were checked on the rendered page (`work/ben_overrides.csv`).

## 4. Projection basis (step 3)

Last observed year: 2024 for every E5 row (each row equals the 2024 balance; growth changes from 2025). The GDP-coupled rows start from 2018.

- Electricity (E5INDELE, E5RESELE, E5COMELE): method recoverable. Rule: the 2024 balance value grown at the operator's electricity demand growth rates of Table C-2 of the annexes to the generation expansion plan 2026-2035 (HON-ODS-PIEG2026-ANX, PDF p.37: 3.90, 3.65, 3.27, 3.68, 3.61, 3.25, 3.21, 3.48, 3.27, 2.99, 3.15, 3.24, 2.98, 2.88, 3.06, 3.05 percent for 2025 to 2040) and at the 2040 rate, 3.05 percent, from 2041 to 2050. The rule reproduces all 78 row-years (`work/ele_rule_check.csv`). Table C-2 is system demand including electromobility and self-generation; the model applies it to each sector. The approved plan 2024-2033 (HON-ODS-PIEG2024, Table 17) has other rates (3.60 for 2025, 3.54, 3.73) and does not match.
- LPG exports (E5EXPLPG): method recoverable. Held from 2025 at 11.4114 PJ, the mean of the 2018-2024 balance values (all seven match), set by the B1 Exact row of section 2.
- Nine rows held at zero and E6TRNOMOT: method recoverable (zero in the 2024 balance cell or no cell printed, held at zero).
- Other typed rows (27): unexplained. One constant rate per sector from 2025: exports of diesel, gasoline, kerosene, fuel oil and every industry row 4.1 percent; aviation and other transport 3.5; commercial 3.4; agriculture 3.0; residential 1.6. No document read holds these rates. What they are close to: 3.5 equals the flat GDP growth of the model's own transport coupling table and the midpoint of the central bank's projection of 3.0 to 4.0 percent for 2026 and 2027 (HON-BCH-PM2026, PDF p.7); real GDP grew 3.58, 3.63 and 3.75 percent in 2023 to 2025 (HON-BCH-BE2025, Cuadro 105). 1.6 is close to the population growth projected by the statistics institute: 1.57 percent in 2021, 1.49 in 2025, 1.35 in 2030 and 0.87 a year from 2045 to 2050 (HON-INE-PROY2013-2050). For 4.1, 3.4 and 3.0 the central bank's value added at constant prices gives no match: manufacturing grew 0.22 percent a year from 2019 to 2025 (-0.29 from 2021), commerce 3.06 (3.49 from 2021), agriculture 0.00 (1.79 from 2021), total GDP 2.92 (3.78 from 2021); 4.1 equals only the printed GDP growth of the single year 2022.
- E5EXPELE: unexplained. Held at 0.0233 PJ from 2025, which is the mean of the model's own 2018-2024 values, two of which differ from the balance.
- GDP-coupled transport rows (E6TDPASPRI, E6TDPASPUB, E6TDFREHEA, E6TDFRELIG): unexplained. The compiler rule (demand of the year before times one plus elasticity times GDP growth) reproduces the compiled values exactly (`work/gdp_coupling_check.csv`), but the GDP column is not Honduras and the elasticities have no source (section 7), and road fuel departs from the balance (section 3).
- Vehicle share rows (nine, Flat): unexplained. Shares come from fleet, occupancy and km typed in the row. The statistics institute prints a 2018 fleet of 1,899,232 vehicles (HON-INE-PV2017-2021, PDF p.5) and no 2018 split by type; the nine rows add to 2,009,188 (heavy and light trucks both 71,800). Occupancy and km have no source.

Information only, the 2025 balance published on 2 December 2026 (HON-BEN2025) against the model's first projected year (`work/check_2025.csv`): residential firewood 48.36 PJ in the model against 46.05 in the balance; LPG exports 11.41 against 14.06; transport kerosene 2.68 against 3.15; industrial diesel 5.45 against 4.47; residential LPG 5.83 against 6.23; residential electricity 12.69 against 13.03.

## 5. Grid losses (step 4)

All losses sit in ELE_TRANS and ELE_TRANS2 (same ratio); ELE_DIST is 1.0 in every year.

| Year | Model ratio | Model loss, percent of input | Balance matrix loss, percent of electricity available | Published SIN loss percent (BEN text) | Model minus matrix, points |
|---|---|---|---|---|---|
| 2018 | 1.3541 | 26.15 | 30.11 | 30.1 | -3.96 |
| 2019 | 1.3825 | 27.67 | 30.25 | 29.5 | -2.58 |
| 2020 | 1.4762 | 32.26 | 34.18 | 38 | -1.92 |
| 2021 | 1.3940 | 28.26 | 29.50 | 33.3 | -1.24 |
| 2022 | 1.4439 | 30.74 | 31.57 | 36 | -0.83 |
| 2023 | 1.4947 | 33.10 | 33.91 | 38 | -0.81 |
| 2024 | 1.4446 | 30.78 | 31.17 | 36 | -0.39 |

The matrix share is the PERDIDAS cell over final consumption plus own use plus losses; the published percentage is the secretariat's figure for the national grid against billed consumption, so it runs higher. The model's losses are below both in every year. After 2024: 1.457 in 2025 and the 2024 ratio, 1.4446, held from 2026 to 2050; no document holds either. The balance 2025 prints about 35 percent for 2025 (PDF p.145). Transmission and distribution are not published separately in the documents read; the operator states it keeps transmission losses at or below 3 percent (HON-ODS-PIEG2026-ANX, PDF p.33). Table: `loss_basis.csv`.

## 6. Country notes (step 5)

Step 5 has no item for Honduras. The balances show Honduras exports LPG (2,378 kBEP in 2024) and electricity in some years and has no refinery output.

## 7. GDP basis

- `A2_Extra_Inputs/A-Xtra_Projections.xlsx` drives the transport demands: GDP growth 3.87 (2019), -1.52 (2020), then 3.5 percent every year to 2050. Central bank real GDP growth (HON-BCH-BE2025, PDF p.130, printed p.115, Cuadro 105, a picture read by eye into `work/bch_cuadro105_read_by_eye.csv`; growth computed from the printed levels in millions of lempiras of 2000, 2019 as printed): 2.6 (2019), -8.97 (2020), 12.57 (2021), 4.14, 3.58, 3.63 (2024), 3.75 (2025). The 2019 to 2021 values differ by 1.3, 7.4 and 9.1 points. For 2026 and 2027 the central bank projects 3.0 to 4.0 percent (HON-BCH-PM2026, PDF p.7), so the model's 3.5 sits at the midpoint; no national document read prints a path beyond 2027 (the finance ministry framework to 2030 could not be opened). Passenger and freight elasticities are equal: 0.82 (2019), 16.06 (2020), 5.25 (2021), 1.80, 0.63, then a straight line from 0.62 (2024) to 0.30 (2050); no source. The km variation columns (-25 percent in 2020, +15.47 in 2021 and 2022) change km per vehicle for costs and capacity, not demand.
- `_GDP_Ref.xlsx`: the GDP sheet (68,004 in 2018, unit not recorded, 3.5 percent from 2021) is the same table found in the CR, DR and GUA energy folders and gives the same growth as above. The B1 runner reads it only to divide cost results by GDP. The Elasticities and Intensities sheets are not read by any Honduras energy script.
- `A-O_Demand.xlsx`, sheet growth_formula (not read by the compiler): GDP change close to Honduras for 2019 and 2020 (2.65 and -8.96) but 8.15 for 2021 (central bank 12.57), then 3.76 percent. Population: 9.79 million in 2018 rising linearly to 14.0 million in 2050, against 9.01 million (2018) and 13.30 million (2050) projected by the statistics institute (HON-INE-PROY2013-2050, `work/ine_population.csv`); the model is 0.60 to 0.84 million higher in every year compared (17 years). Its 2018 to 2022 values equal the UN World Population Prospects 2022 estimates to the person, which shows where the sheet comes from; the UN figure is not used as a comparison value.
- The national GDP projection beyond 2027 is the finance ministry's medium-term framework, which refused the connection again; it is in `manual_downloads.csv`. No international projection is used in its place.

Table: `gdp_basis.csv` (274 lines).

## 8. Recalculation candidates (step 6)

Ranked by 2050 emissions at the model's factors (`recalculation_candidates.csv`, 44 lines). Proposed values are a proposal for the hub; GDP-driven proposals use the central bank's observed growth for 2025 (3.75 percent) and then 3.5 percent a year, the midpoint of its 2026-2027 projection range, held to 2050 until the finance ministry path is read (ASSUMPTION: the hold after 2027). Residential proposals use the statistics institute's population projection.

| Rank | Row | kt CO2 eq 2050 | Current 2035 / 2050 | Plain method | Proposed 2035 / 2050 |
|---|---|---|---|---|---|
| 1 | E6TDPASPRI (Gpkm) | 3,504 | 24.63 / 30.11 | 2024 demand scaled so road fuel equals the 2024 balance (factor 1.294), central bank GDP growth, elasticity 1 | 37.84 / 63.40 |
| 2 | E6TDPASPUB (Gpkm) | 2,482 | 17.95 / 21.95 | same | 27.58 / 46.21 |
| 3 | E5INDDSL (PJ) | 1,106 | 8.14 / 14.88 | 2024 balance value grown with GDP, elasticity 1 | 7.66 / 12.83 |
| 4 | E5INDFOI | 882 | 6.22 / 11.37 | same | 5.85 / 9.80 |
| 5 | E5RESFIR | 680 | 56.68 / 71.92 | 2024 balance value grown with the statistics institute's population | 55.16 / 64.00 |
| 6 | E6TDFREHEA (Gtkm) | 655 | 9.11 / 11.13 | as rank 1 | 13.99 / 23.44 |
| 7 | E5RESLPG | 549 | 6.84 / 8.67 | population, as rank 5 | 6.65 / 7.72 |
| 8 | E5TACKER | 457 | 3.79 / 6.34 | GDP, elasticity 1 | 3.80 / 6.36 |
| 9 | E5EXPDSL | 400 | 2.94 / 5.38 | hold the 2018-2024 balance mean, as for LPG exports | 0.69 / 0.69 |
| 10 | E5COMLPG | 350 | 3.35 / 5.53 | GDP, elasticity 1 | 3.39 / 5.69 |
| 11 | E5AGRDSL | 298 | 2.57 / 4.00 | GDP, elasticity 1 | 2.72 / 4.55 |
| 12 | E6TDFRELIG (Gtkm) | 277 | 1.52 / 1.86 | as rank 1 | 2.33 / 3.91 |

Ranks 13 to 34 are the remaining typed rows (each below 131 kt in 2050), ranks 35 to 43 the nine share rows (no own emissions; proposal: base fleet by type from the statistics institute table for 2020 or 2021, occupancy and km from a national survey). Rank 44 is the loss step: hold the 2024 balance matrix loss share (31.17 percent, ratio 1.4528), split 3 percent transmission and the rest distribution. Residential firewood: the balance shows it falling from 10,116 kBEP (2018) to 8,198 (2024) and 7,925 (2025); a population rule still raises it.

## 9. Gates

Run again for the follow-up commit (national sources); results below are those of the follow-up.

1. `git status --short` before the commit shows only files inside the job folder; no file outside it changed.
2. 57 inventory rows, 57 rows in `demand_basis.csv`, each with exactly one class: 14 method recoverable + 43 unexplained + 0 sourced = 57.
3. 13 source ids used in the tables, all national official and all in `sources.csv` (15 entries: the 13 plus the operator's plan 2024-2033, checked and not matching, and the UN population file, kept only to show the origin of the side-sheet population) with URL and page or table; every one has its document in `downloads/`. No table cites an international source for a value. Documents that could not be fetched are in `manual_downloads.csv` (3).
4. No internal file, CLG documentation page or CLG repository in `sources.csv` (search for readthedocs, github.com and repository paths: 0 hits).
5. `git diff --check` on the commit: clean.
