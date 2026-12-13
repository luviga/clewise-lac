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
- GDP history: the World Bank series (which republishes the central bank's national accounts) for 2022-2025, because the central bank's own series is an interactive page that was not read. The central bank's October 2026 release is used for 2026-2028.
- Proposals: GDP path held at 3.5 percent from 2029 and elasticity 1 for the E5 rows (both stated as ASSUMPTION in REPORT). The transport proposals keep the model's elasticities because no official one was read.
- The 2021 electricity sum was checked against the operator's sales (PEG Table 6.2), since the 2021 balance could not be read. PEG's 2022 sales (10,644 GWh) agree with the balance's 2022 final consumption (10,649.969 GWh), so the two sources describe the same quantity.

## Documents that could not be opened

- Balance Energetico Nacional 2021, 2023 and 2024 (MINAE): the 2022 URL pattern answers 404 for these years, the folder index answers 403, sepse.go.cr and energia.minae.go.cr do not resolve (scripts and the in-app browser), and no archived copy was found.
- IMF World Economic Outlook data for Costa Rica: HTTP 403 to scripts; the in-app browser request was refused by the session's permission check.
- BCCR national accounts series (interactive page): not read.
- ICE Informe de Proyecciones de Demanda Electrica Nacional 2024-2040: no download address found.
All are in manual_downloads.csv.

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
- Whether the model's GDP column is an IMF vintage.
- The source of the shared sector rate paths (industry, commercial, agriculture, residential LPG, transport).
- The modal split and 2021 base of the transport demands (vehicle fleet, occupancy, distance).

## Incidents

- The in-app browser opened for sepse.go.cr (name does not resolve); an attempt to open the IMF data page in it was refused by the session's permission check and was not retried.
- The PR number is added in a second, report-only commit after the draft pull request is opened, since the brief's one commit has to exist before the pull request.
