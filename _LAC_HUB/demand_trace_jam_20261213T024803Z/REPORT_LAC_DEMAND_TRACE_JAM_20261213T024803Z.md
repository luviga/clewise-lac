# REPORT LAC_DEMAND_TRACE Jamaica (JAM), stamp 20261213T024803Z

Pull request: #39 (draft).
Base: `main` at the head named in the brief (#34, the tree named in the brief). No model file, workbook, input table or config row changed.

## 1. Counts by class and mode

Inventory: 120 rows, 92 in JAM_ENERGY and 28 in JAM_TRANSPORT (sheet `Demand_Projection` of `A1_Outputs/A-O_Demand.xlsx`).

| Model | Mode | Rows | sourced | method recoverable | unexplained |
|---|---|---|---|---|---|
| JAM_ENERGY | User defined | 82 | 0 | 27 | 55 |
| JAM_ENERGY | Flat | 10 | 0 | 8 | 2 |
| JAM_TRANSPORT | User defined | 9 | 0 | 9 | 0 |
| JAM_TRANSPORT | Flat | 12 | 0 | 1 | 11 |
| JAM_TRANSPORT | GDP coupling | 7 | 0 | 0 | 7 |
| Total | | 120 | 0 | 45 | 75 |

No row is `sourced`: no official document prints a Jamaican demand projection that the model uses.

The 45 `method recoverable` rows: 36 rows that are zero in every year where the balance shows no use (including the nine E5OTH rows of JAM_TRANSPORT), 4 firewood and charcoal rows held at the 2023 balance value, 2 rows held at a zero 2023 balance value (E5INDBAXNGS, E5INDSUMELE), the two export rows (E5EXPJET held at the 2021-2023 balance mean, 7.6579 PJ; E5EXPFOI, each year the mean of the three years before it, converging to 16.85 PJ), and E6TRNOMOT (zero by definition).

The 75 `unexplained` rows: every growing JAM_ENERGY row, the four road fuel rows copied from JAM_TRANSPORT, the 16 non-energy rows (14 IPPU rows, housing, cement production), the 7 transport activity rows and the 11 vehicle share rows.

Which workbook reaches the compiled file: for JAM_ENERGY, `A-O_Demand.xlsx` (identical to `A-O_Demand_JAMAICA.xlsx`) equals the compiled `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv` in all 3,220 row-years once the 10 Flat rows are filled with their 2021 value; `A-O_Demand_COMPLETED.xlsx` differs in 1,587 row-years and is not read. A2 and B1 BAU are identical for both models (no B1 override). For JAM_TRANSPORT the seven E6 rows differ: the A2 compiler grows the 2021 base once before writing 2021 (compiled 2021 = workbook 2021 x 1.0819). The compiled value is the inventory value (GAPS 1).

## 2. Where the history comes from

Official source: the National Energy Balance of the energy ministry (MSET, now MSETT), one page per year in thousand barrels of oil equivalent (kBOE), editions 2020 to 2024, and the JPS electricity statistics (Table 8 of Jamaica Energy Statistics). The model's base years are 2021 to 2023; the projection starts in 2024.

Conversion. The balances print no energy content for a barrel of oil equivalent. Their electricity rows equal JPS megawatt-hours times 0.6 (2021: JPS net generation 4,303,955 MWh, public utility and IPP output 688.0 + 1,894.0 = 2,582.0 kBOE; residential 674.0 kBOE against Rate 10 sales 1,123,328 MWh). The balance therefore uses 1 BOE = 6.0 GJ, and every check converts at 0.006 PJ per kBOE (ASSUMPTION: 1 kBOE = 0.006 PJ, the factor implied by the balance's own electricity rows and the JPS megawatt-hours of the same year, MSETT National Energy Balance 2021 and Jamaica Energy Statistics 2025 Table 8).

The model's own factors, found by dividing each model value by its balance cell:
- residential, commercial and export rows: 0.00611 PJ per kBOE (6.11 GJ per BOE, 1.8 percent above the balance's factor, inside the 2 percent tolerance);
- industry (cement, bauxite, sugar, other manufacturing) and construction rows: 0.006309 PJ per kBOE (6.309 GJ per BOE, 5.2 percent above), so every non-zero industry row above 0.05 PJ fails the check by 5.2 percent;
- shipping and aviation rows: 0.00611 rounded to two decimals;
- residential electricity 2021-2022: JPS Rate 10 sales; 2023: balance at 0.00611.

Result for the 2021-2023 years (2021 only for Flat rows and the rows copied from the transport model):
- 58 rows match in every year checked;
- 18 rows do not match (list below);
- 23 rows have no balance row (14 IPPU rows in MtCO2e, housing in millions of houses, cement production in Mt, 7 transport activity rows in Gpkm or Gtkm), 11 share rows and 10 zero rows of JAM_TRANSPORT and E6TRNOMOT have no official counterpart.

Rows that do not match (model PJ against balance kBOE x 0.006):
- E5INDBAXFOI: +5.2 percent in 2021, 2022, 2023 (7.5649 vs 7.1940; 14.5051 vs 13.7940; 4.1749 vs 3.9702 PJ), the industry factor.
- E5INDCEMCOA: +5.2 percent each year; the 2023 model value is coal plus petcoke (14.4 + 524.5 kBOE), E5INDCEMCOK stays zero while the 2023 balance shows 524.5 kBOE (3.147 PJ) of petcoke.
- E5INDSUMBIM, E5INDBAXNGS (2021), E5INDOTMNGS (2021): +5.2 percent, the industry factor.
- E5INDBAXELE, E5INDCEMELE, E5INDOTMELE, E5INDSUMELE (2021): 35 to 65 percent below the balance in every year; industry electricity follows neither the balance nor a JPS rate class.
- E5COMELE: +3.3 percent (2021) and +9.2 percent (2022); 2023 matches.
- E5CONELE: 0.0624 PJ in 2022 where the balance's Other row has none; 0.0640 vs 0.1434 PJ in 2023.
- E5RESPV: zero; the balance shows 20.0 kBOE (0.12 PJ) of residential solar in 2023.
- E5EXPDSL (Flat 0): the balance shows 439.6 kBOE (2.64 PJ) of diesel re-exports and bunkering in 2021, 632.5 in 2023.
- E5TROOPE (Flat 0): the road row holds 87.7 kBOE (0.53 PJ) of other non-energy products in 2021, 152.0 in 2023.
- E5TROGSL: 20.8665 vs 23.2320 PJ (-10.2 percent); E5TRODSL: 9.3253 vs 13.4076 (-30.4 percent); E5TROFOI: 0.0144 vs 0.4200. These four road rows are the transport model's results, so the transport activity base is too low for the balance's road fuel. In 2022 and 2023 the gap is -14.8 and -11.9 percent for gasoline and -26.4 and -30.6 percent for diesel.

Mapping: the model's construction rows (E5CON*) map to the balance's row 3.5 Other; the cement coal row maps to coal plus petcoke; residential kerosene maps to the Turbo, Aviation, Jet Fuel, Kerosene column; exports map to row 1.3 Re-exports and bunkering. Every balance value used was read from the page image (work/img) and parsed with word coordinates (scripts/read_balance.py).

## 3. Projection basis

From 2024 each JAM_ENERGY sector has one index on 2023 that every fuel of the sector follows, linear between knot years 2025, 2030, 2035, 2040, 2045 and 2050:
- residential fuels 0.70 percent a year to 2030, falling to 0.09 percent in 2046-2050;
- commercial fuels 0.14 to 0.25 percent a year;
- residential and commercial electricity 0.73 to 0.82 percent a year;
- bauxite 2.2 to 2.6, sugar 1.8 to 2.3, other manufacturing 1.6 to 2.0, construction 2.0 to 2.6, cement 0.04 to 0.16 percent a year;
- shipping and aviation 1.8 to 2.3 percent a year, the same yearly rates as the transport activity demands of JAM_TRANSPORT.

No official document read holds these indices. They are close to none of the official paths: the 2018 Integrated Resource Plan (energy ministry) forecasts residential electricity sales at 2.58 percent a year 2023-2035 and commercial and industrial sales at 0.57 percent (Figure 31), and uses 2.7 to 3.3 percent GDP growth; the Fiscal Policy Papers give real growth of 1.9, -0.5 and -4.5 percent for FY2023/24 to FY2025/26. The LTS documentation (a lead) says the BAU follows the 2018 Integrated Resource Plan and prints no rate.

E5TRODSL, E5TROGSL, E5TROFOI and E5TROELE equal `JAM_TRANSPORT/SpecifiedAnnualDemandTransport.csv` (BAU), written by `extract_samples_enegy_model.py` from the transport model's results; their projection inherits the transport rows' basis.

## 4. Grid losses

The model's loss steps: ELE_TRANS 1.0 and ELE_DIST 1.27 in every year 2021-2055, so 21.26 percent of the electricity entering the grid is lost.

| Year | JPS net generation MWh | JPS losses MWh | Losses, percent of net generation | Ratio that reproduces JPS | Model loss percent | Difference, points | Balance T&D losses, percent of supply |
|---|---|---|---|---|---|---|---|
| 2018 | 4,355,502 | 1,143,994 | 26.27 | 1.3562 | | | |
| 2019 | 4,424,839 | 1,148,916 | 25.97 | 1.3507 | | | |
| 2020 | 4,227,433 | 1,184,788 | 28.03 | 1.3894 | | | 23.81 |
| 2021 | 4,303,955 | 1,217,766 | 28.29 | 1.3946 | 21.26 | -7.03 | 25.44 |
| 2022 | 4,424,771 | 1,254,574 | 28.35 | 1.3957 | 21.26 | -7.09 | 27.25 |
| 2023 | 4,664,859 | 1,299,607 | 27.86 | 1.3862 | 21.26 | -6.60 | 24.30 |
| 2024 | 4,590,936 | 1,229,161 | 26.77 | 1.3656 | 21.26 | -5.51 | 25.87 |

JPS figures: Jamaica Energy Statistics 2021 and 2025, Table 8 (p.15). The regulator's 2023 determination (OUR, p.117) gives 28.29 percent for 2021 and 28.35 percent for 2022, of which 7.77 points technical and 20.59 non-technical. No document read splits losses into transmission and distribution. The ratio 1.27 and its hold after 2023 have no source; the published losses imply 1.35 to 1.40.

## 5. GDP basis

- The transport activity rows use `JAM_TRANSPORT/A2_Extra_Inputs/A-Xtra_Projections.xlsx` (Variation_GDP times e_Passenger or e_Freight). `_GDP_Ref.xlsx` drives no demand.
- Variation_GDP 2022, 2023 and 2024 (8.19, 4.67, 1.92) equal the official real growth of FY2021/22, FY2022/23 and FY2023/24 (8.2, 4.7, 1.9; Fiscal Policy Papers FY2023/24 p.20, 2024 p.23, 2025 p.21). 2021 repeats 8.19 where FY2020/21 was -11.1; 2025 (1.94) compares with -0.5 actual for FY2024/25; 2026-2030 (2.35) compare with -4.5, -0.5, 3.3, 2.6 and 1.0 (Fiscal Policy Paper 2026 p.21). From 2031 (2.11, 1.90, 2.61, 2.31) no official figure exists.
- Elasticities are 1.0 to 2025 and then take values (0.76 to 1.14) that make the yearly growth of each row fall in a straight line within each five-year block; no source.
- `_GDP_Ref.xlsx` (both models): 68,004 in 2018, then 3.5 percent a year; the same table sits in the Costa Rica, Guatemala and Honduras folders. Read by the B1 runners only to divide results by GDP. Its sheets Elasticities and Intensities are read by no Jamaica script.
- `JAM_ENERGY/A2_Extra_Inputs/A-Xtra_Projections.xlsx` holds 3.87, -1.52, then 3.5 percent (the Honduras column) and drives nothing, since JAM_ENERGY has no GDP coupling row.
- Calendar-year growth from the Statistical Institute of Jamaica (STATIN) is in gdp_basis.csv for comparison: GDP at constant 2015 prices 6.1 percent in 2021, 7.6 in 2022 and 2.8 in 2023 (annual table 50, checked against the levels of table 48); total value added -0.7 in 2024 (preliminary, 2007 prices, news release of 31 March 2025) and +0.1 in 2025 (preliminary, news release of 31 March 2026). STATIN's annual tables stop at 2023.
- STATIN's fiscal-year total value added at 2015 prices (quarterly table 56) grows 9.6, 5.5, 1.9, -0.5 and -1.2 percent in FY2021/22 to FY2025/26. The model's 8.19 and 4.67 for FY2021/22 and FY2022/23 follow the Fiscal Policy Paper figures published before STATIN moved its accounts to 2015 prices in July 2025; for FY2023/24 and FY2024/25 the two series agree. For FY2025/26 STATIN's -1.2 is later than the -4.5 estimate of the 2026 Fiscal Policy Paper; the model holds 2.35.

## 6. Country note: refinery output and exports

Balance refinery output (row 2.2) against the compiled REF_* lower limits, PJ at 0.006 per kBOE:

| Product | 2021 balance / model lower | 2022 | 2023 |
|---|---|---|---|
| Gasoline | 5.196 / 5.075 | 4.752 / 4.329 | 4.544 / 4.329 |
| Diesel | 6.852 / 6.027 | 6.294 / 5.545 | 6.200 / 5.490 |
| Jet and kerosene | 1.446 / 1.413 | 1.410 / 1.382 | 1.512 / 1.476 |
| Fuel oil | 26.946 / 26.315 | 27.006 / 26.274 | 23.502 / 22.949 |
| LPG | 0.192 / 0.192 | 0.198 / 0.101 | 0.240 / 0.234 |

Most limits sit 2 to 3 percent below the balance (the model's refinery factor is about 0.00586 PJ per kBOE); diesel sits 12 percent below in every year, gasoline 9 percent below in 2022, LPG 49 percent below in 2022. The 2023 limits are held to 2025 and later.

Exports: E5EXPFOI (20.25, 15.76, 16.45 PJ) and E5EXPJET (4.61, 8.74, 9.62 PJ) equal the balance's re-exports and bunkering at 0.00611. Diesel re-exports and bunkering (2.64 PJ in 2021, 3.80 in 2023) are not in the model (E5EXPDSL Flat 0). No forced refinery output exceeds domestic use plus model exports in 2021-2023 (hydrocarbon_chain.csv). Exports take refinery and import fuel before the distribution step that carries the emission factor, so they add no emissions in the model.

## 7. Recalculation candidates, by 2050 emissions at the model's factor

Full list (76 lines) in recalculation_candidates.csv. Proposed method in all energy rows: the 2023 balance value at 0.006 PJ per kBOE, grown with official real GDP growth at elasticity 1 (fiscal years to FY2029/30 from the Fiscal Policy Papers, then 2.7 percent, the 2030-2035 reference-case assumption of the 2018 Integrated Resource Plan); residential fuels with the Plan's population path; residential and commercial electricity with the Plan's customer-class forecasts.

| Rank | Row or step | kt CO2e 2050 | Current 2035 / 2050 | Proposed 2035 / 2050 |
|---|---|---|---|---|
| 1 | E5TROGSL | 2,602.6 | 28.31 / 37.42 PJ | 31.59 / 47.12 |
| 2 | E6TDPASPRI | 2,252.3 | 19.68 / 27.17 Gpkm | 21.05 / 31.39 |
| 3 | E5TRODSL | 1,327.3 | 12.74 / 17.87 PJ | 17.93 / 26.74 |
| 4 | E6TDFREHEA | 1,012.8 | 18.92 / 26.12 Gtkm | 25.70 / 38.33 |
| 5 | E5INDBAXFOI | 614.1 | 5.54 / 7.91 PJ | 4.68 / 6.98 |
| 6 | E6TDPASPUB | 431.7 | 1.14 / 1.57 Gpkm | 1.32 / 1.97 |
| 7 | E5INDCEMCOA | 330.0 | 3.43 / 3.49 PJ | 3.81 / 5.68 |
| 8 | E5COMNGS | 280.5 | 4.84 / 4.99 PJ | 5.50 / 8.21 |
| 9 | ELE_DIST loss ratio | 271.5 | 1.27 | 1.3656 (2024 JPS) |
| 10 | E6TDFRELIG | 251.4 | 1.17 / 1.61 Gtkm | 1.35 / 2.02 |
| 11 | E5RESLPG | 241.0 | 3.66 / 3.82 PJ | 3.40 / 3.40 |
| 12 | E5COMLPG | 156.8 | 2.41 / 2.48 PJ | 2.74 / 4.08 |
| 13 | E5TMADSL | 102.6 | 1.00 / 1.38 PJ | 0.92 / 1.38 |
| 14 | E5IPPULIME | 100.7 | 0.1007 MtCO2e constant | inventory not opened |
| 15 | E5INDOTMGSL | 82.4 | 0.89 / 1.18 PJ | 0.82 / 1.22 |

The E5TRO rows and the E6 rows hold the same road fuel; recalculating the E6 rows (scaled so that road fuel equals the 2023 balance: 1.135 for gasoline-led private passenger, 1.441 for diesel-led heavy freight) moves the E5TRO rows with them. The loss step is sized as the extra 2050 generation at the natural gas plant factor (2.05 PJ, 0.1325 Mt CO2e per PJ).

## 8. Gates

1. `git status --short` before the commit shows only the job folder (checked; see PROGRESS.md).
2. 120 inventory rows, 120 classed: 45 method recoverable, 75 unexplained, 0 sourced; no duplicates (scripts/gates.py).
3. 17 source ids used in the tables, all in sources.csv with URL and page or table; all 17 sources are in downloads/ (none needed manual_downloads.csv); 2 further documents that would settle open points are in manual_downloads.csv.
4. No internal file, CLG documentation page or CLG repository in sources.csv (0 hits); all 17 sources are national official (0 international).
5. `git diff --check` clean on the commits.

## 9. Follow-up: national sources first

Luis's source order puts the national official source first. Of the 14 sources of the first pass, one was international: World Bank calendar-year GDP growth, used only as the comparison column of gdp_basis.csv. No demand, loss or hydrocarbon check used it.

- Replaced by STATIN, the national statistics institute: annual GDP table 50 for 2016 to 2023, and the fourth-quarter news releases for the preliminary calendar years 2024 and 2025. The annual tables, which in the first pass were listed as not opened, open through the page's postback; the table itself is a frame served for STATIN by its data host and names STATIN as publisher.
- Added: STATIN quarterly table 56 (fiscal-year value added), as a second national check on the fiscal-year growth of the Fiscal Policy Papers.
- Kept international: none.
- No file had been placed in downloads/ by hand.
- Counts by class are unchanged (0 sourced, 45 method recoverable, 75 unexplained), since the replaced source fed only a comparison column. sources.csv holds 17 national official sources; manual_downloads.csv holds 2 documents.
