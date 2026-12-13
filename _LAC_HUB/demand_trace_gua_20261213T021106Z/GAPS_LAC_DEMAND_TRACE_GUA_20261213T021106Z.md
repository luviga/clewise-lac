# GAPS LAC_DEMAND_TRACE Guatemala (GUA), stamp 20261213T021106Z

## Judgement calls

- Conversion of the balance. The balance states no PJ factor. I used MEM's own conversion table (balance report 2010, PDF p.8: 1 MWh of electricity = 0.6196 BEP, so 5.810 GJ per BEP) as the stated and sourced conversion. It is the issuer's own factor, and the recent balances' electricity imports and exports against the regulator's GWh give the same 1.614 GWh per kBEP in 2018 and 2021. The 2023 ratios (1.577 and 1.597) differ by 1 to 2 percent, which may come from different import and export measures in the two documents. history_check.csv also gives each comparison at the model's factor (6.1178 GJ per BEP), where the same rows match.
- Rows that differ only by the conversion are reported as "no match" (5.3 percent exceeds the 2 percent tolerance), with the cause in the same sentence, rather than as a match in kBEP.
- Last observed year: 2023 for every typed demand row, because 2024 is the first step of the constant rates and the 2024 balance differs from the model's 2024 values. The 2024 balance is used only as a check on the first projected year.
- Gasoline rows (E5INDGSL, E5COMGSL): their 6.88 percent rate equals their own 2022 to 2023 growth. I classed them unexplained, not method recoverable, because the 2022 value is not yet sourced (the 2022 balance is pending). If the 2022 balance confirms the 2022 values, the rule "2023 value grown at the row's 2022 to 2023 growth" reproduces them, though it holds one year's growth for 27 years.
- Zero rows (placeholders, cement split rows, kerosene since 2021) and single-mode share rows fixed at 1 or 0 are classed method recoverable: the rule is the mode itself (Flat) or a held zero, and the balance shows no such use. E6TRNOMOT is a placeholder whose zero needs no source.
- Transport rows: the balance has no passenger or tonne kilometres, so the history check of the four GDP-coupled rows is a group check on fuel. The solved BAU transport fuel is computed as the BAU final use of gasoline, diesel and LPG (results/paper_indicators.csv) less the stationary demand rows of the same fuel. This is model output, used only as the thing being checked. The fuel and emission columns of demand_basis.csv carry this group value on the E6TDPASPRI row and are blank on the other transport rows.
- Electricity rows have no fuel emission factor in the model. Their emissions are sized at the model's own BAU grid factor: BAU energy emissions less the emissions of fuel delivered to final users and exports, per PJ of final electricity (131.8 kt per PJ in 2018, 100.6 in 2024, 87.7 in 2050). Losses are sized the same way.
- Candidate methods for fuels use the model's own GDP path (3.8 percent, the PEGT 2020-2034 high case) at an elasticity of 1. No official fuel projection exists; the elasticity is a choice the hub has to make, and the candidate table says so.
- Distribution loss: the balance gives total losses only. I took transmission losses from AMM and treated the remainder as distribution loss, as a share of the energy entering distribution (final electricity plus distribution loss).
- The brief's facts table gives Guatemala ELE_DIST 1.0 and calls the total "about 3 percent losses in all". The compiled values agree (ELE_TRANS 1.0297 to 1.035, ELE_DIST 1.0 in every year).

## Source order (follow-up)

- International rows found: one. sources.csv cited the World Bank (World Development Indicators, GDP in constant 2015 US dollars) for the _GDP_Ref.xlsx GDP levels of 2018 to 2020. No other table row cited an international source.
- National sources tried for that value: Banguat table 1.1 (real GDP, chained volume in quetzales, reference 2013; opened, values read) and Banguat table 5 (population from INE and GDP per capita in quetzales and US dollars; opened, values read on the xlsx and the one-page PDF). Neither prints GDP in constant 2015 US dollars, the form of the model value. Together they give it in one step: 2015 GDP in dollars (population times dollars per person) carried by the real GDP volume. That rebuilds the model's levels within 0.22 percent, so the row is method recoverable from national sources and the World Bank citation is dropped.
- International sources kept: none.
- downloads/ was checked for files added by hand: none had been added since the first commit. The World Bank files stay in downloads/ (ignored by Git) but are cited nowhere. The US EIA unit pages in downloads/ were read only to name the model's 5.8 million Btu per barrel factor and are not a source of any value.
- The blocked national sites (mem.gob.gt balances 2019, 2020, 2022; the SAT vehicle registry) were not retried in the follow-up; they stay in manual_downloads.csv and those values stay not yet sourced. No international source was used in their place.

## Documents that could not be opened

- MEM Balance Energetico 2019, 2020 and 2022: mem.gob.gt answers scripts with HTTP 403 and the in-app browser with a block page (not a challenge; not retried). Not in the sources archive, and a web search found no other copy. Listed in manual_downloads.csv. History years 2019, 2020 and 2022 are unchecked for every balance-derived row.
- SAT vehicle registry statistics (portal.sat.gob.gt): HTTP 403 to scripts. The 2018 fleet counts of the workbook are unchecked. Listed in manual_downloads.csv.
- archive.org was not tried (an earlier job's note says the permission system refuses it).

## Known-limitation candidates

- Aviation kerosene: the balance transport column holds kerosene and jet fuel of 761.00 kBEP (2018), 594.91 (2021), 905.81 (2023) and 965.77 (2024), 3.5 to 5.3 PJ at MEM's conversion. The model has no aviation demand.
- Exported LPG carries combustion emissions: E5EXPLPG is supplied through the LPG distribution step, which holds the CO2e factor, so the model counts about 370 kt a year from 2022 for fuel burned abroad.
- Electricity exports: the model has a supply technology for E5EXPELE but its demand is zero in every year, while the balance shows exports every year. Electricity imports are modelled (IMP_ELE with history limits).
- Own use and non-energy use are not in the model: electricity own use of the energy sector (480.02 kBEP in 2018, 504.06 in 2024), petcoke own use in 2018 (947.08 kBEP) and non-energy products (442.99 kBEP in 2018).
- _GDP_Ref.xlsx sheets Elasticities and Intensities are read by no script of the model; its GDP sheet feeds only the externality cost per unit of GDP output column.
- A-O_Demand_Guatemala.xlsx, beside the compiled workbook, has heavy freight distance 50,400 km and E6TDFREHEA 97.24 Gtkm in 2018 (the compiled workbook: 9,000 km and 17.36 Gtkm). The other differences are 16th-digit float noise. A-O_Demand_COMPLETED.xlsx differs from the compiled demand in 395 cells. Neither is read by the A2 compiler.
- With history generation pinned to observed plant output and no distribution loss, the model may carry more electricity than its demand needs in the history years. I did not check this.
- The compiler couples E6TDPASPRI "joint with E6TDPASPRI" (itself), which doubles and halves the base and so has no effect.

## Unchecked

- History years 2019, 2020 and 2022 of every balance-derived row (balances pending).
- Fleet counts, occupancy and distances behind the transport base year.
- The electricity rows against the operator's sales by sector. The balance rows match the balance exactly, and the CNEE totals fit MEM's conversion better than the model's, but the sector split was not checked against distributor sales.
- The national grid emission factor published in the balances was not compared with the model's implied grid factor (out of scope).

## Incidents

- A git grep over the remote main in the partial clone started fetching missing file contents. It hit the two-minute limit, moved to the background and was stopped; nothing was written.
- The sparse checkout was widened to the shared code folders (clewise, tools) to confirm that no script reads the GDP reference sheets. Checkout scope only; no file changed.
- The source order follow-up is a third commit on the branch (no force push).
- The PR number is written into REPORT in a second commit after the draft pull request was opened (the brief asks for one commit; a force push to amend is not allowed). PROGRESS.md is updated in the same commit.
