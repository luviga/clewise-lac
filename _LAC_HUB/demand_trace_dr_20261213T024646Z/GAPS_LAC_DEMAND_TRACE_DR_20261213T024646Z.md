# GAPS LAC_DEMAND_TRACE Dominican Republic (DR), stamp 20261213T024646Z

## History source (follow-up)

The national balance of the CNE is the history source. Original sieDO exports of 10 March 2026 were found in a data folder of an earlier project that Luis provided. They are copied into `downloads/cne/siedo/` and cited by issuer, title, year and sieDO report URL. They cover the balance 2018-2022 in terajoules and consumption by sector 2018-2024 in physical units.

- The UN balances are dropped wherever the CNE holds the value: every E5 row except domestic aviation, the electricity loss share, the refinery rows 2018-2022 and natural gas exports.
- They stay only for two things the CNE does not separate. The CNE books all jet fuel and aviation gasoline under air transport and leaves its bunker row empty, so it has neither a domestic aviation line (E5TACKER, E5TACGSL) nor an international bunker value.
- Workbooks built or edited for that project were used only as leads, never as sources. Among them: consolidations, an INGEI data template filled with CNE values, cross-validation workbooks, and an OLADE matrix whose file was written by a script.

## Judgement calls

- Compiled value as inventory value (as instructed). Three steps change the workbook values:
  - the A2 compiler's Flat step (E5EXPBIM held at its 2018 cell);
  - the A2 compiler's GDP coupling (the E6 rows from their 2018 cells);
  - B1 runner block 5 (E6TDPASPRI rewritten from private vehicle-group capacity times occupancy, 0.18 percent below A2).
- Last observed year 2022 for the typed fuel rows: the yearly rates change pattern after 2022 (one sector path from 2023), and the model documentation names the 2022 SieLAC balance. The E6 rows and the Flat rows count 2018 as their last observed year, because only the 2018 cell is typed. The CNE values for 2023 and 2024 are compared with the model's projection of those years.
- Which sieDO file to read: the Series de oferta y demanda export is read for 2018-2022, because its file properties show no save after export. The Matriz de balance energetico copies found were saved again after export, by a named user and by a guest. Their cells were compared with the series and are equal in all 2,199 values of 2018-2022, so no value was changed. The matrix serves as the second reading in the gates.
- 2023-2024 come from the Consumo por sectores exports, in physical units. ASSUMPTION: the CNE converts each fuel with one factor. The series TJ divided by the same cell in physical units gives exactly one factor per fuel in every sector and year 2018-2022, and those factors reproduce all 175 aggregate cells of the series, so the same factors are applied to 2023 and 2024.
- Mapping of model rows to CNE cells (`scripts/cne_values.py`):
  - residential, commercial (Comercial, servicios y publico), industrial and construction rows by fuel;
  - E5INDBIM to firewood plus bagasse;
  - E5RESBIM and E5COMBIM to charcoal;
  - road fuel (E6 rows together) to Transporte carretero diesel, gasoline, LPG and natural gas.
  Under this mapping every row matches in 2018, with a median difference of 0.07 percent.
- For 2023-2024, a fuel with a CNE value in 2022 but no block in the 2023-2024 export is "not published", not zero (industrial fuel oil). A fuel with no value in 2022 and none in 2023-2024 is zero.
- Unit conversion: the model sits a median 0.067 percent above the CNE terajoules, the ratio of 41.868 to 41.84 GJ per tep. ASSUMPTION: the model read the same balance in ktep and converted at 41.868 GJ per tep, while the sieDO terajoule export uses 41.84. The match rule (2 percent or 0.05 PJ) absorbs it.
- A row's history result lists the CNE check first, then the PEN 2018 base year, then the UN fallback where one is used. `history_check.csv` holds each check.
- Electricity rows are classed method recoverable: the PEN rate of 3.41 percent (national total, 2018-2036) reproduces the model's 3.42 within tolerance to 2050. Applying a national total rate to each sector, and holding it after 2036, is the model's choice and not PEN's. That is said in the row note.
- Rows held at 2022 and rows at zero in every year are classed method recoverable with the value itself as the rule. The CNE balance books no agriculture use, so the agriculture rows match it.
- Vehicle share rows are classed unexplained: their base values (fleet, occupancy, distance) were not traced, and they hold no demand.
- E6 fuel and emissions for 2035 and 2050 are sized at the 2024 fuel and emissions per unit of demand of the vehicle activity lower limits, as in the earlier country traces of this brief.
- Recalculation proposals:
  - Starting value: the CNE 2024 value where the sector exports publish one, otherwise the 2022 balance value.
  - Growth: the PEN tendential rate of the same line from 2018 to 2036, held after 2036. The first version grew the 2050 values through 2050; corrected.
  - Aviation: the PEN AvTur line includes international aviation.
  - E6 rows: BCRD transport and storage value added (elasticity 1) for 2019-2025, then the PEN road energy rate.
  - No official path after 2030 for GDP, or after 2036 for energy, was read.
- Rows whose observed years differ from the CNE (E5INDCOA, E5INDBIM, E5EXPBIM) are candidates whatever their projection class. E5EXPBIM keeps its class (method recoverable: the Flat mode is the rule); its candidate line sets 2019 onwards to the CNE value, zero.
- Transmission ratio: the proposal (1.76 percent, the 2018-2024 operator mean) is a candidate, not a change.
- Distribution ratio: the CNE methodology books non-technical losses as consumption. The proposal is therefore tied to the CNE technical losses of 2018-2024 (sieDO Perdidas de electricidad).

## Documents that could not be opened or were not used

- sieDO report server (sien.cne.gob.do): every report request answered HTTP 473, from scripts and from the browser pane, so nothing could be exported directly. The menu page loads; it gave the report URLs cited.
- sieDO balance matrix for 2023 and 2024: the exports found end in 2022, and the hydrocarbon sector export has no fuel oil block after 2022. Listed in `manual_downloads.csv`.
- Hidrocarburos, Balance por centros (refinery): the copies found were saved after export by a named user. Not used; refinery 2023-2024 not checked. Listed.
- Renovables, Consumo por sectores: its item is no longer in the sieDO menu read for this job. The export is cited by the menu page of the energy statistics system, with its menu path.
- OLADE SieLAC balance matrix: no longer needed (international, and the CNE exports hold the values). The copy in the project folder was written by a script and was not used.
- CNE document library (cne.gob.do/documentos/tecnicos/estudio-energetico/): the list did not load. A query to the site's media index was refused by the session's permission check and was not retried.
- The PEN 2022-2036 original URL (www.cne.gob.do/wp-content/uploads/2022/08/Plan-Energetico-Nacional-WEB-2022.pdf) now returns 404 after the site change. The copy used is the archived download of an earlier job, with the same title and content. It is cited by its original URL; the document is listed on cne.gob.do/documentos/tecnicos/pen/.
- The OC annual report 2024 comes from the operator's annual report page as a zip; the PDF inside is cited by that page.
- DataCNE (datacne.gob.do) repository holds only prices and plant generation; no balance.
- MEM annual bulletins 2023 and 2024 were read: they give transmission losses of 2 percent and no distribution losses. Not cited.
- The finance ministry's MFMP 2026-2030 gives real GDP to 2030 only.

## Known-limitation candidates

- `areas/DominicanRepublic/RD_ENERGY/A1_Outputs/A-O_Demand.xlsx`, E5INDCOA: 0.019 PJ in 2022, the sugar mills' coal alone. The CNE books 4.06 PJ (137.82 thousand t in cement and ceramics), and 4.22 and 4.58 PJ in 2023 and 2024. At the model's factor this is about 0.4 Mt CO2 eq a year missing from industry.
- Same workbook, E5INDBIM: 6.69 PJ in 2022 against 5.47 in the CNE.
- Same workbook, E5EXPBIM: held at the 2018 charcoal exports (0.103 PJ). The CNE books none after 2018.
- Same workbook, E5EXPNGS: matches the CNE 2018-2022, then grows to 4.69 PJ in 2024. The CNE books 0.06 PJ in 2023 and 0.03 in 2024.
- Same workbook, E5COMELE: 17.72 PJ in 2024 against 24.53 in the CNE (23.60 in 2023, after 16.57 in 2022). The CNE technical losses fall by about 900 GWh in the same year. Whether the CNE changed its booking of losses in 2023 is not stated in the exports read.
- Same workbook, E5INDFOI: no CNE value for 2023-2024 to check the projection.
- Same workbook, E5TACKER and E5TACGSL: no national domestic aviation figure; the model differs from the UN domestic aviation line in every year 2018-2022.
- The CNE books 6.48 PJ of "otras primarias" (other primary biomass) in industry in 2018 (mostly food industry) that no model row holds. The same holds for PEN Tabla 117 residual biomass (155.03 ktep).
- RD_ENERGY refinery (REF_* technologies):
  - the lower limits are the CNE 2021 outputs of diesel, gasoline, fuel oil and LPG, held to 2050;
  - the refinery makes no jet fuel, kerosene or refinery gas (6.99, 0.29 and 1.90 PJ in the CNE 2021);
  - international aviation bunkers are outside the model.
- RD_ENERGY vehicle activity lower limits: road fuel 2.6 to 4.6 percent below the CNE road transport row in 2019 and 2021-2024.
- RD_ENERGY loss steps: 12.1 percent held from 2021; the CNE technical losses are 7.9 percent in 2023 and 2024.
- `areas/DominicanRepublic/RD_ENERGY/_GDP_Ref.xlsx`, sheet GDP: not Dominican data (growth 3.87, -1.52, then 3.5). The B1 runner divides results by it, so any result per unit of GDP uses a wrong denominator.
- `areas/DominicanRepublic/RD_ENERGY/A2_Extra_Inputs/A-Xtra_Projections.xlsx`, Variation_km_Passenger and Variation_km_Freight: -25 percent in 2020 and +15.47 percent in 2021 and 2022 change the distance per vehicle, with no source.
- `A-O_Demand_COMPLETED.xlsx`: holds 4-decimal copies of the demand rows. It is rewritten by the compiler and read by no step that reaches the compiled demand.

## Left unchecked

- Industrial fuel oil and the refinery rows for 2023 and 2024 (CNE matrix 2023-2024, manual download).
- The 2018 base of the E6 rows (pkm and tkm) and the vehicle share rows (fleet, occupancy, distance) against DGII vehicle statistics.
- Whether the CNE changed its booking of electricity losses and commercial consumption in 2023.
- An official GDP or energy path after 2030 (GDP) and 2036 (energy).

## Incidents

- The draft pull request number (#40) was not known before the first commit; it was added in a second, report-only commit after the draft was opened.
- One navigation in the browser pane (a CNE media index query) was refused by the session's permission check. It was not retried by another route.
- `downloads/` holds everything cited and is ignored by Git. A few pages read only for context (CNE home page, CNE bulletins 6 to 9, the electricity own-use export) are also there and are not cited.
- The sieDO copies were renamed without accents in `downloads/cne/siedo/` so that `sources.csv` can name them in plain ASCII. The contents are unchanged.
