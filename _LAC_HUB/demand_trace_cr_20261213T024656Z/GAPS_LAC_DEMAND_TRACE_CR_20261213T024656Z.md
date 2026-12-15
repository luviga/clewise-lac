# GAPS LAC_DEMAND_TRACE CR (stamp 20261213T024656Z)

## Start state

main had not moved: the clone's tree at origin/main is the brief's tree. Pull requests of the other country jobs (Ecuador, Guatemala, Honduras) were open and not merged; none touches the Costa Rica folder.

## Workbook against compiled values

The inventory values are the compiled BAU values (`B1_Output_Params/BAU/SpecifiedAnnualDemand.csv`). Where the workbook and the compiled file differ, the step that changes the value:

- All 34 E5 rows: the B1 runner (`B1_Base_Scenarios_Adj_Parallel_CostaRica.py`, block "MODIFYING base_configuration_E_and_D") writes the BAU rows of `B1_Scenario_Config.xlsx`, sheet Efficiency, method Exact, over the A2 values and rounds them to 4 decimals. The Efficiency values equal the workbook cells exactly, so the only change is the rounding (at most 0.00005 PJ).
- The four transport demands: the workbook holds 2021 only; the A2 compiler (`A2_Compiler_CostaRica.py`, section "3 - Process the model demand") computes 2022-2050 from `A2_Extra_Inputs/A-Xtra_Projections.xlsx`.
- DEMTRNNOMOT: the A2 compiler holds the 2021 value (Flat).
- `A-O_Demand_COMPLETED.xlsx` and `A-O_Demand_CostaRica.xlsx` hold E5INDCOA 2021 = 0.675 PJ; neither reaches a compiled file.

## Judgement calls

- Class of the electricity rows: method recoverable. PEG 2024-2040 Table 6.3 holds the rates, but the model takes 2023 from the generation column, is 0.1 point above the sales column in five years, and holds the 2023-2040 average after 2040. One rule in one sentence reproduces every year within tolerance, so the class is method recoverable.
- Applying national sales growth to each sector: the operator projects total sales only; the model applies the same rate to residential, commercial and industrial rows. Recorded as part of the rule.
- History source for E5EXPELE: the operator's physical exchange table, which the brief allows for electricity. It includes regional transit; the balance's own export figure (2,786.35 TJ in 2022) is ICE's sales and does not match the model.
- E5TAEAVG 2022 counts as a match by the 0.05 PJ floor (0.0027 against 0.0350 PJ, a factor of 13).
- Zero rows (E5AGRDSL, E5AGRELE, E5AGRLPG, E5COMFIR, E5INDDSL, E5INDGSL, E5INDHYD, E5INDIWA, E5EXPFIR, E5PUBELE) and DEMTRNNOMOT: method recoverable, rule "held at zero", checked against the 2022 balance.
- Last observed year: 2022 for the E5 rows because their 2022 cells equal the 2022 balance and their 2023 values follow shared growth paths; 2024 for E5EXPELE; 2021 for the transport demands (workbook cells).
- Transport sizing: the vehicle activity floors fall after the history years, so 2035 and 2050 fuel and emissions of the four transport demands use the 2024 fuel and emissions per unit of demand. In 2024 the sized transport emissions (6,305 kt with the four E5 transport rows) equal the solved BAU transport emissions (6,308 kt, results/paper_indicators.csv); in 2050 the sizing gives 11,437 kt against 10,229 kt solved.
- Emission factors: CO2e_DE of the T5 technology for E5 rows, CO2e_TRN of the T5 and T4 transport technologies; 2024, 2035 and 2050 factors of the compiled file.
- GDP history (second pass): the central bank's annual reports replace the World Bank series. For each year the latest annual report that prints the rate is cited: 2022 4.6 (Memoria Anual 2023), 2023 5.1 (Memoria Anual 2024), 2024 4.1 and 2025 4.6 (Memoria Anual 2025); for the `_GDP_Ref.xlsx` comparison 2019 2.1 (Memoria Anual 2019) and 2020 -4.1 (Memoria Anual 2021). The 2022 and 2023 rates are earlier estimates of the central bank: the 2025 report's 2020-2024 average of 3.7 percent is above the 3.5 average of the printed rates (-4.1, 7.8 from Memoria Anual 2022, 4.6, 5.1, 4.1), so 2020-2023 were revised in 2025 or 2026. The revised rates are in the central bank's national accounts database only, which refused connections; they are not yet sourced and stand in manual_downloads.csv. The proposals use the printed rates, mixing the early-2025 estimates for 2022-2023 with the 2026 estimates for 2024-2025. The central bank's October 2026 release is used for 2026-2028.
- Model GDP column: its 2022-2024 values (4.551, 5.112, 4.321) round to 4.6, 5.1 and 4.3, the rates of the 2023 and 2024 annual reports, so the column most likely comes from the central bank's series of early 2025. Its 2024 value differs by 0.221 from the 2026 estimate (4.1) only because of that revision. The values from 2025 match no central bank projection read.
- Proposals: GDP path held at 3.5 percent from 2029 and elasticity 1 for the E5 rows (both stated as ASSUMPTION in REPORT). The transport proposals keep the model's elasticities because no official one was read.
- The 2021 electricity sum was checked against the operator's sales (PEG Table 6.2), since the 2021 balance could not be read. PEG's 2022 sales (10,644 GWh) agree with the balance's 2022 final consumption (10,649.969 GWh), so the two sources describe the same quantity.

## Documents that could not be opened

- Balance Energetico Nacional 2021, 2023 and 2024 (MINAE): the 2022 URL pattern answers 404 for these years, the folder index answers 403, sepse.go.cr and energia.minae.go.cr do not resolve (scripts and the in-app browser), and no archived copy was found.
- BCCR national accounts database (gee.bccr.fi.cr, the national source of the revised and unrounded GDP growth): the host refuses connections from this machine on ports 443 and 80 (the name resolves); indicadoreseconomicos.bccr.fi.cr does not resolve and the sdd.bccr.fi.cr page is interactive.
- IMF World Economic Outlook data for Costa Rica: HTTP 403 to scripts; kept in manual_downloads.csv only as a lead on where the model's 2025-2050 GDP values came from, since no central bank document read gives them.
- ICE Informe de Proyecciones de Demanda Electrica Nacional 2024-2040: no download address found.
All are in manual_downloads.csv.

## National sources tried for the international row (second pass)

sources.csv held one international row, the World Bank GDP growth series (NY.GDP.MKTP.KD.ZG). National sources tried for the same values, in order:

- BCCR national accounts database (Producto Interno Bruto en volumen, annual variation): the national series itself; connection refused, so the revised 2019-2023 rates and the unrounded rates are not yet sourced (manual_downloads.csv).
- BCCR monetary policy report, October 2026 (document): opened; Cuadro 8 (PDF p.85) prints 2025 growth 4.6 and projections only, no earlier year.
- BCCR monetary policy reports, January 2023 to July 2026 (documents, from the central bank's publication list): opened; each prints the previous year's estimate and projections. 2022: 4.3 (July 2023); 2023: 5.1 (January to October 2024); 2024: 4.3 (January to October 2025); 2025: 4.6 (January to October 2026). Projections for 2025 were 3.9, 3.8, 4.0, 3.9 (2024 reports), 4.1, 3.6, 3.8, 4.2 (2025 reports), none equal to the model's 3.443. Superseded by the annual reports for every year used.
- BCCR annual reports (Memoria Anual) 2019 to 2025: opened; they print the year's growth and often the year before, and are the citations used (sources.csv).
- BCCR comentarios sobre la economia nacional and monthly economic reports: listed, not opened; they report quarterly and monthly activity and add no annual rate beyond the annual reports. Other annual rates in the 2026 documents (2.1 and 2.8 in Memoria Anual 2025, 0.8 and 1.1 in the April 2026 policy report) belong to the United States and Mexico.
- National statistics institute (INEC): publishes no GDP; the central bank compiles the national accounts.

No population input exists in the Costa Rica energy model, so no population source was needed. The balance, operator and loss sources were national already. The World Bank series is no longer cited; its file stays in the untracked downloads folder.

## Known-limitation candidates

- BEN 2022 matrix row 36 "Otros (no identificados)": 10,362.87 TJ with no model demand row, including diesel 5,496.53 TJ, fuel oil 918.65 TJ, firewood 3,708.65 TJ and kerosene 131.31 TJ; at the model's industrial factors the diesel, fuel oil and kerosene would emit about 463 kt CO2 eq in 2022.
- BEN 2022 industry row: gasoleo 239.91 TJ (about 17 kt) and Av-Gas 0.33 TJ have no model row.
- Road diesel at the vehicle activity floors in 2022 is 28.5 percent above the balance road diesel (44.26 against 34.44 PJ) and LPG 36.6 percent below.
- Hybrid vehicles (for example TRNMICHYBDSL) take diesel and electricity at the same ratio in the same mode of operation (2.15 and 2.15 PJ per unit in 2024), which counts both fuels in full.
- Freight demand rows DEMTRNFREHEA and DEMTRNFRELIG carry the unit "Gigapasajeros/1e9" in the workbook.
- `_GDP_Ref.xlsx` GDP sheet is not Costa Rica data; it divides results by GDP in the B1 runner.
- e_Public from 2024 is a cell formula equal to one tenth of e_Passenger; e_Passenger and e_Freight are 0.01 in 2023.
- E5EXPELE includes regional transit flows through the Costa Rican grid.
- E5INDSUG, E5INDBMS and E5INDCOA hold the 2022 balance value in 2021.

## Left unchecked

- 2021 values of the 30 E5 rows other than the three electricity rows and E5EXPELE, and 2023-2024 values against the 2023 and 2024 balances.
- The source of the model's GDP values from 2025 (3.443 to 3.509, then 3.5), and the central bank's revised 2019-2023 rates.
- The source of the shared sector rate paths (industry, commercial, agriculture, residential LPG, transport).
- The modal split and 2021 base of the transport demands (vehicle fleet, occupancy, distance).

## Incidents

- The in-app browser opened for sepse.go.cr (name does not resolve); an attempt to open the IMF data page in it was refused by the session's permission check and was not retried.
- Second pass: the central bank's statistics host gee.bccr.fi.cr refused connections; several report addresses suggested by a web search answered 404 and the reports were reached through the central bank's own publication lists instead.
- The PR number is added in a second, report-only commit after the draft pull request is opened, since the brief's one commit has to exist before the pull request.
