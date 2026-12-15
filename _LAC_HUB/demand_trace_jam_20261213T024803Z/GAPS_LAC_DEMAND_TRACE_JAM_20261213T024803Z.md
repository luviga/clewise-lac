# GAPS LAC_DEMAND_TRACE Jamaica (JAM), stamp 20261213T024803Z

## Judgement calls

1. Compiled value as the inventory value (instruction of the launch prompt). Where a workbook row and the compiled BAU value differ, the inventory takes the compiled value of `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv`. Steps that change the value:
   - JAM_TRANSPORT, the seven GDP coupling rows (E6TDPASPRI, E6TDPASPUB, E6TDFREHEA, E6TDFRELIG, E6TDPASMAR, E6TDFREMAM, E6TDPASAVI): the demand loop of `A2_Compiler.py` starts its growth loop at the first year of `A-Xtra_Projections.xlsx` (2021) and overwrites the 2021 column with the base value grown once, so compiled 2021 = workbook 2021 x (1 + 1.0 x 8.188246 / 100) = workbook x 1.0819 (E6TDPASPRI 12.8498 to 13.9019 Gpkm). Every later year carries the same factor. The workbook leaves 2022-2055 empty; the compiler fills them.
   - JAM_ENERGY and JAM_TRANSPORT, the Flat rows: the workbook holds only 2021; the A2 compiler writes the 2021 value into every year. The values do not change.
   - B1 makes no change in BAU (A2 and B1 SpecifiedAnnualDemand are identical for both models).
   - `A-O_Demand_COMPLETED.xlsx` of JAM_ENERGY differs from the compiled file in 1,587 row-years and that of JAM_TRANSPORT in E6TDPASPRI (8.5024 against 13.9019 in 2021); neither is read by the compile. Not used.
2. Conversion factor for the history check: 0.006 PJ per kBOE, the factor implied by the balance's electricity rows against JPS megawatt-hours (0.6 kBOE per GWh). The balances print no energy content per barrel of oil equivalent. Under this factor the model's residential, commercial and export rows (0.00611) pass and the industry and construction rows (0.006309) fail by 5.2 percent. Checking at the model's own 0.00611 would pass the first group exactly and still fail industry by 3.3 percent.
3. Residential electricity: matched if it agrees with either the balance or JPS Rate 10 sales (the brief allows the operator's statistics for electricity). 2021 agrees with both, 2022 with JPS only (balance 586.0 kBOE = 3.516 PJ against Rate 10 3.891 PJ), 2023 with the balance.
4. Last observed year: 2023 for the typed JAM_ENERGY rows (2024 starts the smooth paths), 2021 for the Flat rows, the four rows copied from the transport model (2022 and 2023 are model values grown with the transport GDP column), the non-energy rows (smooth from 2021) and every JAM_TRANSPORT row.
5. Zero rows are `method recoverable` when the balance shows no use in the years checked; rows held at the 2023 value are `method recoverable` when the 2023 value matches the balance (E5INDBAXNGS and E5INDSUMELE pass on 2023 although 2021 fails). E6TRNOMOT (non-motorised reduction, 0) is `method recoverable` as zero by definition in BAU.
6. Construction rows (E5CON*) were mapped to the balance's row 3.5 Other; their fuel values follow that row at the industry factor. The cement coal row was compared with coal plus petcoke, since the 2023 model value equals their sum.
7. Emission sizing: fuel PJ times the factor of the model's own distribution technology of that fuel (EmissionActivityRatio of DIST_<fuel>, Mt CO2e per PJ). Electricity rows carry zero at the demand. Export rows carry zero because the model counts no emissions on exports; the factor-based size is in their note. IPPU rows in MtCO2e are counted at face value. Transport activity rows are sized from the transport model's BAU fuel use by vehicle group (`UseByTechnologyEnergySamples.csv`, last written outside this job) and hold the same fuel as the E5TRO rows of JAM_ENERGY, so the two must not be added.
8. Fiscal-year mapping: model year y was compared with fiscal year (y-1)/y, which reproduces 2022-2024 to one decimal.
9. Proposed paths in recalculation_candidates.csv: one method for all energy rows (2023 balance base, official GDP growth at elasticity 1; population or the IRP customer-class forecasts for residential and electricity rows). The 2.7 percent after FY2029/30 is the 2030-2035 reference-case assumption of the 2018 Integrated Resource Plan, an older official document; no newer official long-run path was found. The loss step was sized at the natural gas plant factor (0.1325 Mt per PJ), an upper-middle value for Jamaica's mix.
10. The LTS documentation (jam-lts.readthedocs.io) was read as a lead only: it names the energy balances, the 2018 Integrated Resource Plan and SieLAC-OLADE for losses, and prints no growth rate or conversion factor.
11. Calendar-year comparison (follow-up on source order): STATIN publishes calendar GDP at 2015 prices up to 2023 (annual table 50). For 2024 and 2025 the only calendar figures found are the preliminary growth of total value added in the fourth-quarter news releases: -0.7 for 2024 (still at 2007 prices, published before the July 2025 rebasing) and +0.1 for 2025. These measure value added at basic prices, without taxes less subsidies on products, so they are close to GDP growth and not identical to it. They sit in the comparison column only; no check depends on them.
12. STATIN quarterly table 56 labels each fiscal year by the calendar year in which it ends: column 2026 equals the sum of the quarters April 2025 to March 2026 of table 60 (1,700,740 against 1,700,741 million dollars). The column statin_fiscal_year_value_added_growth uses that reading.

## Documents that could not be opened

- PIOJ Economic and Social Survey Jamaica 2025: the download link did not come through to scripts.
- Jamaica's First Biennial Transparency Report and inventory on unfccc.int: bot check to scripts (not attempted again).
- Fiscal Policy Papers 2023 and 2024 at the guessed `FPP-2023-As-Presented.pdf` style addresses returned 404; the real files (`Fiscal-Policy-Paper-FY2023-24.pdf`, `FPP-2024-Final.pdf`) were found on the ministry page and downloaded.

Both documents still unopened (PIOJ survey, transparency report) are in manual_downloads.csv. The STATIN annual GDP tables, listed here in the first pass, were opened in the follow-up through the page's postback.

## National sources tried for the international row (follow-up)

The only international source of the first pass, World Bank calendar-year GDP growth, has been replaced; no international source is kept. National sources tried:

- STATIN annual GDP tables (statinja.gov.jm, National Accounting, Annual): opened by the page's postback; tables 48 and 50 are frames that STATIN's data host serves and that name STATIN as publisher. Used for 2016 to 2023.
- STATIN press releases, Gross Domestic Product Annually and Quarterly (search by month through the page's postback): the fourth-quarter releases of 31 March 2025 and 31 March 2026 state the preliminary calendar growth for 2024 and 2025. Used.
- STATIN quarterly GDP tables (table 60 levels, 61 year-on-year rates): the published view shows only 2025 Q1 to 2026 Q2, so calendar 2024 cannot be summed from it. Used only to check the fiscal-year labels of table 56.
- Bank of Jamaica and the Planning Institute of Jamaica were not needed for these years, since STATIN publishes them. A calendar 2024 figure at 2015 prices was not found in the STATIN documents opened.


## Known-limitation candidates

- JAM_TRANSPORT `A2_Compiler.py`: the GDP coupling loop grows the base year itself (2021 base x 1.0819); every transport activity row is 8.2 percent above its stated base.
- JAM_TRANSPORT `A-Xtra_Projections.xlsx`: Variation_GDP 2021 repeats the FY2021/22 value instead of FY2020/21 (-11.1).
- JAM_ENERGY `A2_Extra_Inputs/A-Xtra_Projections.xlsx` and both `_GDP_Ref.xlsx`: Honduras and shared regional values, not Jamaican; unused by any Jamaica demand.
- JAM_ENERGY, industry rows use 6.309 GJ per BOE while residential and commercial rows use 6.11; the refinery limits use about 5.86; one model holds three factors for the same balance.
- JAM_ENERGY E5INDCEMCOK is zero while the 2023 and 2024 balances show petcoke in cement (524.5 and 436.8 kBOE); the 2023 petcoke sits in E5INDCEMCOA.
- JAM_ENERGY E5RESPV is zero while the 2023-2024 balances show 20.0 to 20.7 kBOE of residential solar; E5TROOPE is zero while road other non-energy products are 87.7 to 152.0 kBOE; from 2024 the balance adds a Liquid Biofuels column (253.2 kBOE in road).
- JAM_ENERGY E5EXPDSL Flat 0 while diesel re-exports and bunkering are 439.6 to 632.5 kBOE a year in 2021-2023.
- JAM_ENERGY industry electricity rows (E5INDBAXELE, E5INDCEMELE, E5INDOTMELE, E5INDSUMELE 2021) sit 35 to 65 percent below the balance; their source could not be identified.
- JAM_ENERGY E5HOU is labelled millions of houses at 1.77 million for a population of about 2.8 million.
- JAM_ENERGY REF_DSL lower limits are 12 percent below the balance's refinery diesel output in 2021-2023, REF_LPG 49 percent below in 2022.
- JAM_TRANSPORT E6TDPASMAR, E6TDFREMAM, E6TDPASAVI hold a placeholder 1.0 base with no fuel link to JAM_ENERGY.

## Left unchecked

- The 14 IPPU rows, E5HOU and E5INDCEMCEM_PROD against any official document (inventory, census, ESSJ not opened).
- The 11 transport share rows and the fleet, occupancy and distance behind the E6 base values.
- Balance years before 2021 for the demand rows (the model starts in 2021); 2020 was used for losses only.
- Transmission and distribution loss split (not published in the documents read).

## Incidents

- One commit was planned; the pull request number can only be written after the draft is opened and force push is not used, so the number goes into PROGRESS.md and the REPORT in a second, report-only commit.
- `pdftotext` scrambles the balance matrices; values were read with PyMuPDF word coordinates and checked on rendered page images (work/img, kept out of the commit because they are pictures of the documents).
- `main` had not moved at the start (tree as named in the brief).
- Follow-up: one STATIN postback timed out once and succeeded on the next try. The World Bank file was deleted from downloads/ (ignored by the repository) so that no table can read it again.
