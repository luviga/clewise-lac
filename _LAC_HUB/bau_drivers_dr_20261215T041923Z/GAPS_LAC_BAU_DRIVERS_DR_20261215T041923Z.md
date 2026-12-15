# GAPS LAC_BAU_DRIVERS Dominican Republic (DR), stamp 20261215T041923Z

## Choices and reasons

- km a year: INTRANT's values are chosen over the ministry's study (BNEU Tomo V). The study prints km by class and fuel, which fits the model better, but says km is its closing variable and that fuel must close on the balance. Using it would scale the estimate to the balance, which rule 1 excludes. INTRANT's values are estimates too: km a day from two earlier documents times 300 days. Neither is a survey.
- Fleet: registered vehicles are chosen because they are printed by class every year. They overstate vehicles in circulation, and the gap widens because scrapped vehicles stay in the registry. If the input job uses these counts with fixed km, road fuel in 2023 is 14 percent above the balance and rising.
- Heavy freight: trucks plus dump trucks. Heavy machinery is left out because it carries no freight. Its fuel is in the national balance: the ministry's study gives 120.5 ktep for dump trucks and machinery together.
- Conchos: 16,000, the count for Greater Santo Domingo, held in every year and taken out of the automobile class. It is a floor for the country.
- Buses: one class in the estimate. The three model classes share km and fuel per km, so their split does not change fuel. It does change passenger-km if the three occupancies differ.
- Bus occupancy of 20: the plan prints one number for buses and guaguas. Applied to the 95,059 guaguas it multiplies their passenger-km by 4.3. The input job should look at this before using it.
- Occupancy values cover Greater Santo Domingo and are used for the country.
- Fuel per litre: the ministry prints litres and ktep for the same cells. The energy content follows from its own tables: 32.67 MJ per litre of gasoline, 36.63 of diesel, 24.50 of LPG and 34.78 MJ per m3 of natural gas.
- Conversion of tep: no document read prints the publisher's factor. ASSUMPTION: 1 tep is 41.868 GJ, because that is the international definition of the unit; check: the energy plan, p.57, prints 1,435.90 ktep as about 16,700 GWh, which gives 41.87 GJ per tep. The earlier trace job read 41.84 in an export of the CNE. The difference is 0.07 percent.
- UN balance: for each year the latest edition opened is used. From 2021 the rows Road and Transport n.e.s. are added, because their sum for 2021 (112,321 TJ) equals the Road row first printed for that year.
- GDP: the August 2026 revision replaces the April 2026 one that the trace job used (3.75 and 5.00 for 2026 and 2027, now 4.50 and 4.75). The ministry's table gives 2.12 for 2025 and the central bank's later accounts 2.35; the central bank's value is used.
- GDP low and high: only 2027 has a printed range. The April document shows adverse and severe cases for 2026 and 2027 in a graph without numbers. The text gives one figure, 0.26 points less growth in 2026 in the adverse case, and it belongs to the replaced path.
- Holding 5.00 percent from 2031 to 2050 makes GDP in 2050 about 4.3 times that of 2018. The rule was applied as written.
- Population: the release of June 2026 gives two end points, joined with one rate. The same release prints 3.9 per thousand for 2025 to 2050, which does not join them. The central bank's 2025 value (10.88 million) is above the new 2026 value (10.8 million), so the two series should not be chained by level.
- Electricity: the plan 2022-2036 is used because the next plan is unpublished. Its first projected year, 2024, is already past. Values are kept in ktep as printed.
- Electricity low and high: the plan has two cases. The alternative case goes to high when it is above the trend and to low when it is below (homes).
- Firewood use per household: total residential firewood over homes with a wood device. Homes with two device types are counted twice, so 14.4 percent is an upper bound and 26.9 GJ a lower bound. Dividing by homes whose main fuel is wood would give 86 GJ, listed as not chosen.
- Table columns: `chosen` was added at the end of `parameters.csv`, and the two columns the brief calls "class" in `transport_legs.csv` are named `vehicle_class` and `class`.

## Documents that could not be opened

All are in `manual_downloads.csv` with what each would settle.

- National balance reports of the CNE (sieDO). The report pages load, and the server blocks the request that fills them. One request was made and not repeated.
- The site of the statistics office (one.gob.do) refuses automated requests (code 403): census 2022 Volume II, ENHOGAR 2018, 2021, 2022 and 2024, population projections 2026.
- IDB technical note on road freight (IDB-TN-511) and the social prices of 2022: code 403. A try through a web archive was stopped by the session's permission check and not repeated.
- INTRANT freight study and traffic volumes: code 404. UN study of 2010 on Santo Domingo and tax office news pages: code 403. First Biennial Update Report: the download returned an empty page.

## Source notes

- Energy plan 2022-2036: its original URL now returns 404. The file was read from the public web archive copy of that URL and is cited by the original URL.
- Mobility plan of Greater Santo Domingo: read from the MobiliseYourCity site. The INTRANT site holds another copy.
- ENHOGAR-MICS 2014 and 2019 and ENDESA 2013 were read from the sites of IPUMS, UNICEF and the DHS Program, which publish them with the national offices.

## Values without a source

- "no source": occupancy of motorcycles, conchos and tourism buses; load of heavy and light trucks; split of buses into three classes; fuel of conchos; elasticity of transport activity to GDP.
- "not yet sourced": yearly population 2027 to 2049; households and household size in 2022; share of households cooking with wood in 2018, 2021, 2022 and 2024. Road fuel by fuel after 2018 is blank in `transport_bottom_up.csv` for the same reason.

## Known-limitation candidates

- `areas/DominicanRepublic/RD_ENERGY/A1_Outputs/A-O_Demand.xlsx`, row Techs_He_Freight: the fleet 23,013 is the registry's heavy machinery of 2018, and trucks are 34,193.
- Same sheet, row Techs_Li_Freight: 454,019 vehicles, against 431,109 in the registry's whole cargo class and 396,916 light cargo vehicles in the ministry's study.
- Same sheet, rows Techs_Auto and Techs_Taxi: 881,250 and 17,630 add to 898,880, against 909,420 automobiles in the registry.
- Same sheet, share column: the shares of private passenger demand add to 1.0042 and those of public demand to 1.0882. The taxi share (0.00878) is about twice what its legs give, and compiled concho activity and LPG follow the share.
- Same sheet, row Techs_Taxi: occupancy 0.25 looks like the inverse of the legal capacity of 4 persons.
- `B1_Output_Params/BAU/TotalTechnologyAnnualActivityLowerLimit.csv`, TRAUTELE and TRMOTELE: the 2018 floors are twice the base-year capacity. The registry study counts 77 electric cars in 2018, and the model holds 2 percent of cars as electric.
- `B1_Output_Params/BAU/InputActivityRatio.csv`: fuel per km far from the national table for diesel cars (6.66 MJ against 2.75), gasoline cars (2.12 against 3.10), LPG buses (9.92 and 7.32 against 3.43) and gasoline heavy trucks (0.30 against 4.90).
- Same model, fuel split of jeeps and light trucks: departs from the printed counts (REPORT, section 3).
- E5RESFIR: rises from 12.2 PJ in 2018 to 15.0 in 2022 while the surveys show a falling share of homes cooking with wood.
- BNEU Tomo V prints two km values for three cells (light trucks on diesel and LPG, gasoline cars) in Cuadro 2.5 and in its fuel tables.

## Left unchecked

- Road fuel by fuel for 2019 to 2024 against any balance.
- The two documents INTRANT cites for its km a day (a CNE study of 2008 on rational energy use and "Parámetros del Transporte Carretero en República Dominicana"): searched once each and not found.
- The gate that looks for printed values on their page finds the number anywhere on that page. The main tables (INTRANT Anexos 3 and 4, BNEU Cuadros 2.1, 2.4 and 2.5, Panorama 2026-2030, CCAC Cuadro S22) were also read as page images.

## Incidents

- The first draft of the tables held a fuel split total that is off by one from the printed total, and UN population values with added zeros. The gate found both and they were corrected.
- The pull request number was added in a second, report-only commit, because the number exists only after the first push.
