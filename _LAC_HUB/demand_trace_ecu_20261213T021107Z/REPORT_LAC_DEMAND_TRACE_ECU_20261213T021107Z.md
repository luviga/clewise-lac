# REPORT LAC_DEMAND_TRACE ECU (stamp 20261213T021107Z)

Pull request: #PRNUM (draft). Branch job/demand-ecu, started from main as named in the brief (#34); the tree check passed and main had not moved.

No model file, workbook, input table or configuration row was changed. Everything below is in this job folder.

## 1. Counts

Ecuador energy model (areas/Ecuador/ECU_Energy), sheet Demand_Projection of A-O_Demand.xlsx: 63 rows.

| Mode | sourced | method recoverable | unexplained | total |
|---|---|---|---|---|
| User defined | 0 | 19 | 43 | 62 |
| Flat | 0 | 1 | 0 | 1 |
| GDP coupling | 0 | 0 | 0 | 0 |
| Total | 0 | 20 | 43 | 63 |

At the model's own emission factor (label CO2e_DE of the technology that serves each demand), the 43 unexplained rows carry 31,485 of 31,500 kt CO2 eq in 2024 and 53,348 of 53,363 kt in 2050. The 20 recoverable rows are zero rows, rows held at the 2023 balance value, the rail share, and crude exports.

Which workbook reaches the compiled file: A-O_Demand.xlsx equals the compiled BAU SpecifiedAnnualDemand in all 62 demand rows (largest difference 1.8e-15 PJ). A-O_Demand_COMPLETED.xlsx differs in 46 rows and A-O_Demand_Ecuador.xlsx in E5EXPCRU (it also rounds every row to six decimals); neither reaches the model. The NDC and LTS compiled demands differ from BAU in 23 rows (policy changes, out of scope).

## 2. History (step 2)

Unit: the balance is in kBEP. Its conversion table (BEN 2024, PDF p.158) gives 10^3 kWh of electricity = 0.6196 BEP, so 1 kBEP = 3.6 / 0.6196 TJ = 0.0058102 PJ. Every model value for 2021 to 2023 that has a balance cell equals that cell of the BEN 2023 edition (Tablas 7.9 to 7.11, the edition that holds 2023) times this factor.

Mapping: the model's "construction" rows (E5CON*) are the balance row OTROS SECTORES (construction and others, including non-energy products); E5TCA* is TERRESTRE CARGA, E5TRO* is TERRESTRE PASAJEROS, E5TMA* MARITIMO, E5TAE* AEREO; E5AGR* is AGRO, PESCA, MINERIA; E5ALLTRNJET is aviation bunkers; E5INDBIM is cane products in industry. The sum check by balance sector (sector_sum_check.csv) agrees within 0.33 percent in every sector and year; the transport difference is E5TROBGS, the industry difference E5VEGWAS. Three industry rows sit outside the balance and add 1.28 to 1.59 PJ.

Result by row (history_check.csv, demand_basis.csv): 46 rows match in 2021, 2022 and 2023; 4 rows do not; 10 rows have no balance category; 3 rows are not energy flows (rail share, freight service demand, non-motorised demand). By cell: 139 of 180 match, 11 do not, 30 have no balance cell.

Rows that do not match (tolerance 2 percent or 0.05 PJ, whichever is larger):

| Row | 2021 | 2022 | 2023 |
|---|---|---|---|
| E5EXPCRU crude exports | 678.69 vs 660.10 PJ (+18.59, +2.8 percent) | 675.52 vs 660.55 (+14.97, +2.3 percent) | matches (+0.6 percent) |
| E5ALLTRNJET aviation bunkers | 10.15 vs 8.16 (+1.99) | 12.41 vs 9.86 (+2.55) | 11.29 vs 9.61 (+1.68) |
| E5EXPDSL diesel exports | 1.00 vs 3.94 (-2.94) | 1.00 vs 0 (+1.00) | 1.00 vs 0 (+1.00) |
| E5TROBGS road biofuel | 0.79 vs 0 | 0.92 vs 0 | 0.92 vs 0 |

E5EXPCRU follows the central bank's export volumes instead (section 3). Rows with no balance category: E5INDCOA (coal in industry, 0.05 to 0.11 PJ), E5INDRDF (non-biomass municipal waste in industry, 0.75 to 0.82 PJ), E5INDOID (waste oils in industry, 0.48 to 0.66 PJ), and seven rows that are zero in every year (E5INDHYD, E5TROFOI, five E5ALLTRN* rows).

Later edition, for information: the BEN 2024 edition revises 2021 to 2023 only slightly (E5CONKER 2023 is 2.01 PJ there against 1.50 in the model). Its 2024 column shows how the model's first projected year compares with what happened: E5INDLPG +43 percent, E5INDFOI +22 percent, E5EXPFOI +62 percent (60.51 against 37.44 PJ), E5TCADSL -4 percent, E5TROGSL -6 percent, E5CONGSL 12.53 against 1.92 PJ and E5AGRLPG 0.65 against 3.03 PJ (the 2024 balance moved most gasoline of "other sectors" and added LPG to agriculture).

## 3. Projection basis (step 3)

How the projections were made (leads read in this job: the PLANMICC model workbooks beside A-O_Demand.xlsx and its extension mapping; they are internal files, used only to say what is known):

- 19 rows (commercial, industrial, construction and agriculture fuels and electricity, residential firewood) take the 2023 balance value and from 2024 grow with the exact year-on-year changes of the matching row of the PLANMICC model's demand table (largest growth difference 7e-16).
- 4 industrial rows (E5INDCOK, E5INDCOA, E5INDRDF, E5INDOID) grow with the year-on-year change of the sum of that table's industrial rows (exact).
- 11 transport rows (road, freight, aviation, maritime, aviation bunkers) share one alternating yearly change from 2024 (-1.1, +6.9, -1.3, +6.9, -0.4, +5.4 percent ...; average about 1.95 percent a year to 2050), close to the freight diesel line of the PLANMICC data workbook. An alternating rate has no economic reading.
- E5RESELE and E5RESLPG follow the PLANMICC rows except a one-year step in 2026 (-3.35 and +6.59 percent).
- PLANMICC 2024 (the official plan, PDF p.99, Tablas 12 and 13) states the method: residential use follows population, commercial, industrial and agricultural use follow the GDP of the sector, transport follows transport GDP and population, with GDP from the central bank. It prints no projected demand values, no rates and no elasticities, and the PLANMICC energy web page links only an infographic. So none of these rows can be classed sourced or recoverable. Average growth 2023 to 2050 of the main rows: industry 2.28 percent, commercial 2.10, construction and others 2.47, agriculture 1.90, transport 1.84 to 1.96, residential LPG 1.10, residential electricity 0.77.

Classes:

- method recoverable (20): 15 rows zero in every year (the balance shows no such use, or the use sits in the split transport rows); 3 rows held at their 2023 balance value (E5CONOPE 9.18 PJ, E5INDBIM 7.78 PJ, E5COMGSL zero from 2022); the rail share (Flat, 1); and E5EXPCRU: the central bank's crude export volumes (2021 to 2025 observed, sum of the monthly values of its petroleum statistics; 2026 to 2030 its projection in Programacion Macroeconomica September 2026, Tabla 2; the 2030 value of 113.5 million barrels held to 2050) times the balance factor 1.0015 kBEP per kBBL reproduce every year within the tolerance. The volumes are the central bank's exactly; the model converts them at 5.7787 GJ per barrel, 0.69 percent below the balance factor, so every year sits 0.69 percent below the rule.
- unexplained (43): the 36 PLANMICC-rate rows above (19 + 4 + 11 + 2); E5RESNGS (held, then a 50 percent step in 2026); E5AGRDSL (held at 0.436 PJ, then 0.534 PJ in 2050 only); E5EXPDSL (1.0 PJ every year, 0.313 in 2050); E5EXPFOI (balance values to 2023, then an irregular path that follows neither the PLANMICC row nor the central bank's derivative exports); E5VEGWAS and E5TROBGS (no balance counterpart, held values with a step in 2050 for E5TROBGS); E6TDFREHEA (a floating rail freight service demand, 1.11 Gtkm rising 0.01 a year).

## 4. Grid losses (step 4)

loss_basis.csv. Model ratios are input per unit of output; the implied loss is a share of input.

| Year | ELE_TRANS model | ARCONEL transmission (percent of energy received, Tabla 89) | ELE_DIST model | ARCONEL distribution (percent of energy available, Tabla 136) | PME target |
|---|---|---|---|---|---|
| 2018 | | 3.22 | | 11.39 | |
| 2019 | | not printed | | 11.95 | |
| 2020 | | 3.32 | | 12.78 | |
| 2021 | 1.0484 (4.62) | 3.43 | 1.1393 (12.23) | 13.05 | |
| 2022 | 1.0398 (3.83) | 3.08 | 1.1393 (12.23) | 13.25 | |
| 2023 | 1.0398 (3.83) | 3.28 | 1.1393 (12.23) | 15.03 | 14.72 |
| 2024 | 1.0398 (3.83) | 3.58 | 1.1393 (12.23) | 15.58 | 14.70 |
| 2032 | 1.0398 (3.83) | | 1.1393 (12.23) | | 9.00 |

The model's transmission loss is 0.25 to 1.19 points above ARCONEL; its distribution loss is 0.8 to 3.4 points below ARCONEL in 2021 to 2024 and above the PME targets from 2026 (12.22 percent) on. No published value equals 4.62, 3.83 or 12.23 percent, and no document holds the ratios after the last observed year: both steps are unsourced. (The balance's own Tabla 2.22 gives higher transmission percentages, 4.2 to 4.5 for 2021 to 2023, on another base; ARCONEL is the regulator's figure.)

## 5. GDP basis

gdp_basis.csv. `_GDP_Ref.xlsx` sheet GDP: 99,658.8 in 2021 (unit not recorded) and exactly 3 percent a year to 2050. The central bank's real GDP (million USD chained 2018; BEN 2024 Tabla 6.1 for 2021 to 2024, Programacion Macroeconomica September 2026 for 2025 to 2030) is 107,297 in 2021, 113,123 in 2024 (-3.0 percent that year), 117,228 in 2025 and 132,722 in 2030, with growth of 3.7, 2.7, 2.5, 2.8, 2.3 and 2.2 percent for 2025 to 2030. The model's level is 7.1 percent below in 2021 and 2.0 percent below in 2030; its constant 3 percent has no source. In Ecuador this table drives no demand: B1 reads it only as the denominator of results per unit of GDP. The Elasticities (1.6 and 1.1 in 2010, 0.8 and 1.0 in 2035) and Intensities (500 and 499) sheets are read by no Ecuador demand (there is no GDP-coupled row); their source is not recorded.

## 6. Country notes (step 5)

### 6.1 Hydrocarbon chain

hydrocarbon_chain.csv sets the balance (BEN 2024 edition, 2018 to 2024) beside the model's limits (2021 to 2050). In 2021:

- Crude: produced 1,004.3 PJ (model EXTT_CRU 996.4 to 997.4, agrees); exported 660.1 (model 678.7, see section 2); refined 330.9 (model 300.7 to 309.0, the sum of the refinery limits); own use 5.95 and autoproducers 15.7 (the model has no crude own use; its plant PPCRU burns refinery crude).
- Refinery output (balance against model lower limit): diesel 73.2 against 80.3, gasoline 53.9 against 59.1, LPG 4.0 against 4.4, jet 12.5 against 13.7, fuel oil 130.4 against 143.1 PJ. The model is 9 to 11 percent above the balance in every product in 2021 to 2023, and 6 to 166 percent above in 2024 (gasoline 51.2 against 40.6, LPG 4.07 against 1.53). The refinery also makes 34.2 PJ of other products (reduced crude, residues) and 2.1 PJ of refinery gas that the model does not hold; 32.5 PJ of the other products are exported.
- Imports: diesel 136.9, gasoline 93.1, LPG 49.9, fuel oil 13.9 PJ (2021). The model's import technologies have no lower limit and an upper limit of 9,999 PJ.
- Exports: fuel oil 89.0 (model 89.0, agrees in 2021 to 2023), diesel 3.9 (model 1.0).
- Own use of products: diesel 4.4, fuel oil 7.5, gasoline 0.7, LPG 0.6 PJ, plus refinery gas and crude; the model's PROCRU takes own-use fuels per unit of refined crude, all from imports.
- Bunkers: marine fuel oil 34.2 PJ and aviation jet 8.2 PJ; the model has no marine bunker demand.

Forced output against use: diesel, gasoline and LPG forced output stays far below the fixed final demand on the same fuel (for example diesel 80.3 against 166.2 PJ in 2021). In the years checked (2021 to 2025, 2030, 2035, 2040, 2050) jet forced output exceeds the fixed demand only in 2023 (by 0.29 PJ). Fuel oil is the problem: REF_FOI makes E1FOI, which no technology takes, so all forced fuel oil (143.1 PJ in 2021, 155.7 from 2030) is discarded while every fuel oil user, the 89 PJ export included, is served by imports. Even with the fuel name fixed, forced fuel oil would exceed the fixed fuel oil demand by 43 PJ in 2021 and about 95 to 101 PJ from 2030, because the model holds no marine bunkers and its fuel oil exports fall while refinery output rises.

What the model would need, in plain words, for national production to be used before imports: the refinery's fuel oil must be the same fuel the users and the export take; each import route should only cover what domestic use and exports need beyond refinery output (an upper limit on imports equal to that gap, or refinery output priced below imports so the solver takes it first); and the fuel oil balance needs the sinks the balance has (marine bunkers, own use) or refinery limits that match the balance, so forced output has somewhere to go.

### 6.2 Energy demand and the balance's emissions by activity

emissions_by_activity.csv. The model's demand rows times its CO2e_DE factors against BEN 2024 Tabla 8.4 (kt CO2 eq):

| Activity (2021) | Balance | Model demand side | Difference |
|---|---|---|---|
| Transport | 19,338 | 19,400 | +62 |
| Industry | 4,978 | 4,104 | -874 |
| Residential | 3,368 | 2,594 | -774 |
| Commercial and public services | 518 | 519 | +1 |
| Agriculture, fishing, mining | 489 | 489 | 0 |
| Other sectors | 2,793 | 2,076 | -717 |
| Sum of final consumption | 31,484 | 29,184 | -2,300 |
| Production (fugitive) | 183 | | |
| Power plants | 1,505 | | |
| Autoproducers | 3,161 | | |
| Gas processing centre | 734 | | |
| Own use | 1,664 | | |
| Total | 38,730 | | |

2022 and 2023 show the same pattern (final consumption -2,334 and -2,287 kt). Where the difference sits:

- On the demand side (about 2,300 kt): the balance counts the CO2 of firewood (1,088 kt in all uses in 2021, Tabla 8.2) and of cane products (1,053 kt) and the emissions of non-energy products (586 kt), which the model's factors leave out (biomass rows carry only methane and nitrous oxide, E5CONOPE has factor zero); E5CONKER has a CO2e factor of zero although its CO2 factor is 0.0715 (about 130 kt). Transport, commercial and agriculture agree within 0.4 percent.
- On the supply side (about 5,560 kt in 2021): autoproducers 3,161 kt (oil-field generation burning crude, diesel, gas and residues: the balance's autoproducers burn 15.7 PJ of crude, 16.1 of diesel and 8.3 of gas), own use 1,664 kt and the gas processing centre 734 kt. The model holds the gas centre not at all, own use only as a factor on refined crude (no crude, field or pipeline own use), and autoproducers only through a few plants (PPCRU, PPRDSL, PPRNGS). This is where the gap of about 5,400 kt between the balance and the model counted where fuel is burned sits, together with the accounting differences above.

## 7. Recalculation candidates (step 6)

recalculation_candidates.csv: 43 unexplained rows ranked by 2050 emissions at the model factor, then the two loss steps. Top 15 (PJ; method values use the 2024 balance value as base):

| Rank | Row | 2023 | 2035 model | 2050 model | 2050 kt | Official method | Method 2035 | Method 2050 |
|---|---|---|---|---|---|---|---|---|
| 1 | E5TCADSL freight diesel | 127.5 | 173.4 | 215.6 | 16,070 | GDP path | 171.9 | 238.2 |
| 2 | E5TROGSL passenger gasoline | 111.6 | 151.2 | 188.0 | 13,359 | GDP path | 152.0 | 210.6 |
| 3 | E5TCAGSL freight gasoline | 31.7 | 43.1 | 53.6 | 3,735 | GDP path | 41.7 | 57.8 |
| 4 | E5RESLPG residential LPG | 43.1 | 51.7 | 57.9 | 3,664 | population | 45.0 | 48.8 |
| 5 | E5INDDSL industry diesel | 21.7 | 29.4 | 39.9 | 2,970 | GDP path | 30.1 | 41.7 |
| 6 | E5TRODSL passenger diesel | 16.1 | 21.3 | 26.4 | 1,988 | GDP path | 21.9 | 30.4 |
| 7 | E5TMADSL maritime diesel | 14.1 | 19.2 | 26.4 | 1,965 | GDP path | 16.4 | 22.8 |
| 8 | E5CONGSL other sectors gasoline | 12.1 | 17.0 | 23.4 | 1,633 | GDP path, check 2024 base | 2.5 | 3.5 |
| 9 | E5INDFOI industry fuel oil | 10.3 | 14.0 | 19.0 | 1,481 | GDP path | 11.5 | 16.0 |
| 10 | E5CONLPG other sectors LPG | 10.2 | 14.3 | 19.7 | 1,246 | GDP path | 14.7 | 20.4 |
| 11 | E5INDCOK industry petroleum coke | 7.0 | 9.3 | 12.5 | 1,217 | GDP path | 8.2 | 11.4 |
| 12 | E5TAEJET domestic aviation jet | 5.4 | 7.4 | 9.1 | 656 | GDP path | 9.9 | 13.7 |
| 13 | E5AGRGSL agriculture gasoline | 5.6 | 7.0 | 9.3 | 647 | GDP path | 8.1 | 11.2 |
| 14 | E5COMDSL commercial diesel | 4.6 | 6.2 | 8.1 | 606 | GDP path | 6.4 | 8.9 |
| 15 | E5CONDSL other sectors diesel | 3.3 | 4.6 | 6.3 | 470 | GDP path | 4.5 | 6.3 |

The methods, each with its assumption:

- GDP path (fuel rows outside the residential sector): the 2024 balance value grown with the central bank's real GDP growth for 2025 to 2030 and 2.2 percent a year after. ASSUMPTION: each fuel row grows one for one with real GDP (elasticity 1), because PLANMICC names sectoral GDP as the driver but publishes no elasticity; check: the model's own transport and industry rows grew 1.8 to 2.3 percent a year, close to the central bank's 2.2 to 2.8 percent for 2027 to 2030. ASSUMPTION: GDP grows 2.2 percent a year from 2031 to 2050, the central bank's 2030 growth, because no official projection goes beyond 2030; check: the central bank's average for 2027 to 2030 is 2.45 percent.
- Population (residential fuel rows): the 2024 balance value held per person and grown with the INEC national population projection (17.97 million in 2024, 19.52 in 2035, 21.14 in 2050), the driver PLANMICC names. For firewood this is an upper path, since use per person has fallen.
- Electricity rows (E5INDELE, E5COMELE, E5RESELE, E5CONELE): the 2024 balance value grown at the PME 2023-2032 mean growth of the consumer group (industrial 5.8, commercial 3.9, residential 3.02, others 4.8 percent a year) to 2032, then 2.2 percent a year. ASSUMPTION: after 2032 electricity grows with GDP, because the PME ends in 2032; check: the PME's own total grows 4.4 percent a year to 2032, above GDP. These rows carry no emissions at the demand; their emissions sit in power generation.
- Rows whose 2024 balance cell differs from 2023 by more than half (E5CONGSL, E5CONKER, E5AGRLPG and four smaller ones) are flagged: check the 2024 cell before using it as a base.
- No official method: E5INDCOA, E5INDRDF, E5INDOID (no balance category), E5EXPFOI (the central bank projects all derivative exports together, 14.3 to 12.4 million barrels in 2025 to 2030, not fuel oil alone), E6TDFREHEA.
- Losses: distribution, ARCONEL 15.58 percent for 2024 (ratio 1.1846) then the PME targets down to 9.00 percent in 2032 (ratio 1.0989), held after 2032; transmission, ARCONEL 3.58 percent for 2024 (ratio 1.0371) held. ASSUMPTION: losses stay at the last official value or target after it, because no document projects them further; check: the PME sets the 2032 target as its end point.

## 8. Gates (step 7)

1. git status: 27 new files, all in this job folder; 0 entries outside it. downloads and caches stay ignored.
2. 63 inventory rows, 63 basis rows, each with exactly one class: 0 sourced + 20 method recoverable + 43 unexplained = 63.
3. 9 source ids, all in sources.csv with a URL and pages or tables (8 used in the tables, ECU-S03 in this report); all 9 documents are in downloads; one item in manual_downloads.csv. value_check.csv: 95 of 95 official values hard-coded in the scripts found on their cited page or sheet row; the balance cells are read from their pages by the parser.
4. No internal file, CLG documentation page or CLG repository is a source: sources.csv holds no github, readthedocs or local path.
5. git diff --check is clean on the commit.
