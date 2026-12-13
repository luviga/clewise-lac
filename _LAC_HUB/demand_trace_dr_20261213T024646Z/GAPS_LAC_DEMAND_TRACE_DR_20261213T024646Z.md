# GAPS LAC_DEMAND_TRACE Dominican Republic (DR), stamp 20261213T024646Z

## Judgement calls

- Compiled value as inventory value (as instructed). Three steps change the workbook values:
  - the A2 compiler's Flat step (E5EXPBIM held at its 2018 cell);
  - the A2 compiler's GDP coupling (the E6 rows from their 2018 cells);
  - B1 runner block 5 (E6TDPASPRI rewritten from private vehicle-group capacity times occupancy, 0.18 percent below A2).
- Last observed year 2022 for the typed fuel rows: the yearly rates change pattern after 2022 (one sector path from 2023), and the model documentation names the 2022 SieLAC balance. The E6 rows and the Flat rows count 2018 as their last observed year, because only the 2018 cell is typed.
- History sources: the national matrix (CNE sieDO) failed on every request, so the history check uses the national PEN 2022-2036 base year (2018) and, as international fallback, the UNSD Energy Balances 2018-2022. UNSD gives oil products as one column, so fuel rows are checked as sums by sector. This is weaker than a row-by-row check against the CNE matrix, which stays a manual download.
- A row's history result lists both checks. No row is called matched or unmatched overall; `work/history_check_long.csv` holds each check.
- Electricity rows are classed method recoverable: the PEN rate of 3.41 percent (national total, 2018-2036) reproduces the model's 3.42 within tolerance to 2050. Applying a national total rate to each sector, and holding it after 2036, is the model's choice and not PEN's. That is said in the row note.
- Rows held at 2022 and rows at zero in every year are classed method recoverable with the value itself as the rule. Each note says when a published balance shows use the model does not hold (agriculture).
- Vehicle share rows are classed unexplained: their base values (fleet, occupancy, distance) were not traced, and they hold no demand.
- Unit conversion: 1 ktep = 0.041868 PJ (1 tep = 10^7 kcal). PEN prints ktep without a factor. The match of firewood, charcoal, kerosene, coke and commercial gas to the third decimal shows that the model's history used the same factor.
- E6 fuel and emissions for 2035 and 2050 are sized at the 2024 fuel and emissions per unit of demand of the vehicle activity lower limits, as in the earlier country traces of this brief.
- Recalculation proposals use the PEN tendential rate of the same line from 2018 to 2036, held after 2036. For aviation the PEN AvTur line includes international aviation. For the E6 rows, BCRD transport and storage value added (elasticity 1) is used for 2019-2025, then the PEN road energy rate. No official path after 2030 for GDP, or after 2036 for energy, was read.
- Transmission ratio: the proposal (1.76 percent, the 2018-2024 operator mean) is a candidate, not a change.
- Distribution ratio: the CNE methodology books non-technical losses as consumption. The proposal is therefore tied to the balance's technical losses row, which needs the CNE matrix.

## Documents that could not be opened

- CNE sieDO balance matrix and the supply and demand series (sien.cne.gob.do): every report request answered HTTP 473, from scripts and from the browser pane. The site asks for sign-in for updated data (2023 and 2024). Listed in `manual_downloads.csv`.
- OLADE SieLAC balance matrix: years after 2010 need sign-in. No account was created. Listed.
- CNE document library (cne.gob.do/documentos/tecnicos/estudio-energetico/): the list did not load. A query to the site's media index was refused by the session's permission check and was not retried. Listed.
- The PEN 2022-2036 original URL (www.cne.gob.do/wp-content/uploads/2022/08/Plan-Energetico-Nacional-WEB-2022.pdf) now returns 404 after the site change. The copy used is the archived download of an earlier job, with the same title and content. It is cited by its original URL; the document is listed on cne.gob.do/documentos/tecnicos/pen/.
- The OC annual report 2024 comes from the operator's annual report page as a zip; the PDF inside is cited by that page.
- DataCNE (datacne.gob.do) repository holds only prices and plant generation; no balance.
- MEM annual bulletins 2023 and 2024 were read: they give transmission losses of 2 percent and no distribution losses. Not cited.
- The finance ministry's MFMP 2026-2030 gives real GDP to 2030 only.

## Known-limitation candidates

- `areas/DominicanRepublic/RD_ENERGY/A1_Outputs/A-O_Demand.xlsx`, E5INDCOA: falls from 3.78 PJ (2021) to 0.019 PJ (2022) and grows from there. UNSD shows 3.25 PJ of industrial coal in both years.
- Same workbook, E5AGRDSL, E5AGRLPG, E5AGRELE: zero in every year. UNSD shows 2.8 to 3.3 PJ of oil products and 3.7 to 4.6 PJ of electricity in agriculture in 2018-2022.
- Same workbook, E5INDFOI: 20.41 PJ in 2018 against 7.11 PJ in the PEN base year.
- Same workbook, E5EXPNGS: grows 108 percent in 2022 to 4.41 PJ. UNSD shows 1.44 PJ of gas exports in 2022 and none in 2018-2020.
- Same workbook, the E5 electricity rows: model households and industry exceed the UNSD balance by 1.9 to 9.6 PJ a year (2018-2022). Possibly non-technical losses booked as consumption in the CNE balance; to be settled with the CNE matrix.
- RD_ENERGY refinery (REF_* technologies): no jet fuel output, while REFIDOMSA yields about 16 percent jet (PEN Grafico 47). International aviation bunkers (15.6 to 24.0 PJ a year) are outside the model.
- RD_ENERGY refinery LPG lower limit 1.58 PJ: 3.2 percent of crude against 6 percent in the PEN yield.
- RD_ENERGY vehicle activity lower limits: road fuel 85.9 PJ in 2018 against 102.2 (UNSD) and 108.0 (PEN road).
- `areas/DominicanRepublic/RD_ENERGY/_GDP_Ref.xlsx`, sheet GDP: not Dominican data (growth 3.87, -1.52, then 3.5). The B1 runner divides results by it, so any result per unit of GDP uses a wrong denominator.
- `areas/DominicanRepublic/RD_ENERGY/A2_Extra_Inputs/A-Xtra_Projections.xlsx`, Variation_km_Passenger and Variation_km_Freight: -25 percent in 2020 and +15.47 percent in 2021 and 2022 change the distance per vehicle, with no source.
- `A-O_Demand_COMPLETED.xlsx`: holds 4-decimal copies of the demand rows. It is rewritten by the compiler and read by no step that reaches the compiled demand.
- PEN Tabla 117 lists 155.03 ktep (6.5 PJ) of residual biomass in industry in 2018, which no model row holds (E5INDBIM equals firewood plus bagasse).

## Left unchecked

- Every E5 row against the national CNE matrix, row by row, for 2019-2022, and the observed values of 2023 and 2024.
- The 2018 base of the E6 rows (pkm and tkm) and the vehicle share rows (fleet, occupancy, distance) against DGII vehicle statistics.
- A published technical distribution loss by year.
- An official GDP or energy path after 2030 (GDP) and 2036 (energy).

## Incidents

- The draft pull request number (#40) was not known before the commit; it was added in a second, report-only commit after the draft was opened.
- One navigation in the browser pane (a CNE media index query) was refused by the session's permission check. It was not retried by another route.
- `downloads/` holds everything cited and is ignored by Git. Two pages read only for context (CNE home page, bulletins of CNE 6 to 9) are also there and are not cited.
