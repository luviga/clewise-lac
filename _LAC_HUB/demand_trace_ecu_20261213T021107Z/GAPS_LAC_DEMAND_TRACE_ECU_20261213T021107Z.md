# GAPS LAC_DEMAND_TRACE ECU (stamp 20261213T021107Z)

## Judgement calls

1. History edition. The model's 2021 to 2023 values equal the BEN 2023 edition cell by cell, so step 2 compares against that edition (the edition that holds 2023 as an observed year). The BEN 2024 edition is used for its 2024 column, for the revisions of 2021 to 2023 (reported for information), for the hydrocarbon chain (one edition for 2018 to 2024), for the conversion factors and for the emissions tables.
2. Unit conversion. The balance prints no joule factor for its barrel of oil equivalent. Its conversion table gives 10^3 kWh of electricity = 0.6196 BEP, so 1 kBEP = 3.6 / 0.6196 TJ = 0.0058102 PJ. Every matched model value equals the balance cell times this factor, which confirms it.
3. Last observed year: 2023 for every row that matches the balance; 2025 for crude exports (the central bank's observed volumes run to 2025); "none" for rows with no balance category or no match.
4. Zero rows are classed method recoverable (rule: zero in every year, with the balance showing no such use or the use carried by the split transport rows). Rows held at their 2023 balance value (E5CONOPE, E5INDBIM, E5COMGSL) are classed method recoverable (one rule, input sourced).
5. E5EXPCRU is method recoverable although its 2021 and 2022 values do not match the balance: they match the central bank's export volumes, a national official source of the same flow; the balance's crude exports are 2.8 and 2.3 percent lower in those years. Holding the 2030 projection to 2050 is part of the one-sentence rule and is the model's own choice.
6. The 36 rows that grow with the PLANMICC model's rates are unexplained. PLANMICC 2024 is official and names the drivers (population, sectoral GDP), but it prints no projected values, rates or elasticities, and the PLANMICC model workbooks are internal files (leads). The brief's rule (no chain of guesses) rules out reconstructing the rates.
7. Annual crude exports of the central bank are the sum of the twelve monthly values of its petroleum statistics row 94 (the workbook prints months only). The sums equal the volumes implied by the model to the sixth digit.
8. Losses: ARCONEL (the regulator) is used over the balance's Tabla 2.22, which reports higher transmission percentages on another base. ARCONEL's transmission table omits 2019; that year is left blank, not read off the chart.
9. Emissions by activity: only the model's demand side can be computed without a solve (demand times factor). The supply side (power, autoproducers, own use, fugitive) is endogenous; this job ran no solver, and the tracked results hold no Ecuador refinery or extraction activity. The supply-side gap is therefore described by what the model holds, not by a solved number.
10. Forced refinery output is compared with the fixed final demand on the same fuel (demand rows only). Power plants and own use can only add use, so "no excess" is safe; for fuel oil the excess is certain because the output fuel has no user.
11. Recalculation methods. The ten-year balance trend (2014 to 2024) was tried first and dropped: it gives implausible 2050 values (for example passenger gasoline 589 PJ, other-sector LPG 402 PJ). The proposals use instead the drivers PLANMICC names: the central bank's GDP path (one for one, 2.2 percent a year after 2030), INEC population for residential fuels, and the PME rates to 2032 for electricity. Each assumption is written as an ASSUMPTION sentence in REPORT section 7.
12. Candidates are ranked by 2050 emissions at the model factor, ties broken by 2050 PJ. Electricity, export and bunker rows have factor zero at the demand and so rank last among rows, before the two loss steps; their emissions sit in power generation or abroad.
13. The PME is cited at a copy on cdn.climatepolicyradar.org (the copy an earlier job downloaded and archived); the ministry's plan page is named in sources.csv. The PLANMICC is cited at the ministry document server linked as "Documento PLANMICC completo" from the PLANMICC portal.
14. Uncited archive copies (ARCONEL atlas, CENACE annual report, EP Petroecuador statistics 2018 to 2025, finance ministry macro documents) were copied in early and removed from downloads once not needed; the central bank's September 2026 programme supersedes the ministry documents for GDP and exports.

## Documents that could not be opened

- www.recursosyenergia.gob.ec no longer resolves (DNS). The BEN 2023 chapters are at the same path on www.ambienteyenergia.gob.ec, which works; sources.csv gives the working URL.
- A PLANMICC energy technical annex with demand projections was not found: the PLANMICC energy page links only an infographic (emission totals 38,400 Gg in 2018 and 66,280 Gg in 2070 for the trend, no demand values). Listed in manual_downloads.csv.

## Known-limitation candidates

- areas/Ecuador/ECU_Energy compiled EmissionActivityRatio, T5CONKER: CO2e_DE is 0 while CO2_DE is 0.0715; about 130 kt a year of kerosene emissions are not counted.
- Same file, T5TMAGSL: CH4_DE is 0.0693, the CO2 value, where every other gasoline technology has 3e-06.
- Same file, T5OPECON and T5AGROTP: non-energy products carry factor 0; the balance counts 586 to 714 kt a year of non-energy emissions (BEN 2024 Tabla 8.2).
- Biomass rows (firewood, cane products) carry only methane and nitrous oxide; the balance counts their CO2 in its totals (their emissions in the balance are 2,141 kt CO2 eq in 2021, almost all of it CO2). A comparison with the balance total needs one convention.
- The model has no marine bunker demand (fuel oil 34 to 43 PJ a year in the balance), no refinery output or export of other petroleum products (reduced crude and residues, about 34 PJ made and 33 PJ exported a year), no gas processing centre, and no crude own use.
- REF_* technologies turn one unit of crude into one unit of product (no refinery loss or fuel), and their 2021 to 2023 lower limits are 9 to 11 percent above the balance's refinery output for every product; 2024 limits are 6 to 166 percent above.
- PROCRU's own-use fuels (E0DSL, E0FOI, E0GSL, E0LPG, E0JET, E0GRE) are made only by the import technologies DIST_*; E0GRE (refinery gas) is made by none.
- REF_FOI makes E1FOI, used by no technology (already named in the brief); even with the name fixed, forced fuel oil exceeds the fixed fuel oil demand by 43 PJ in 2021 and about 95 to 101 PJ from 2030.
- A1_Outputs/A-O_Demand.xlsx row names: E5COMGSL is named "Demand Commercial Diesel"; E5AGRDSL, E5AGRLPG, E5AGRGSL and E5AGROTP are named as construction rows.
- The 11 transport rows grow with an alternating yearly rate (about +6.9 and -1.3 percent in turn), and E5RESELE and E5RESLPG have a one-year step in 2026; both come from the PLANMICC table.
- A1_Outputs/A-O_Demand_COMPLETED.xlsx differs from the compiled demand in 46 rows; anyone reading demand from it reads an older set.
- `_GDP_Ref.xlsx`: unit not recorded, 2021 level 7.1 percent below the central bank's chained 2018 GDP, constant 3 percent growth; it feeds only per-GDP result ratios.
- E5ALLTRNJET (aviation bunkers) is 17 to 26 percent above the balance's aviation bunkers in 2021 to 2023.
- The BEN 2024 edition's 2024 column moves large amounts between cells (other-sector gasoline -84 percent, agriculture LPG +382 percent against 2023); any rebasing on 2024 needs that checked first.

## Left unchecked

- No solve: discarded fuel is computed from limits and fixed demand, not from a solved fuel balance.
- The balance's chapter 4 sector tables were not read value by value; the chapter 7 matrices hold the same cells and were parsed with row totals checked.
- EP Petroecuador's statistics were not used; the balance and the central bank cover the chain.
- Population projections were used only for the residential proposals; no model row is tested against them.

## Incidents

- `python -I` ignores PYTHONIOENCODING; scripts printing accented text were run with `-X utf8`.
- The value check found the PME loss-target table on PDF p.52, not p.19 as first written; the page was corrected in the script, sources.csv and REPORT before commit.
- An earlier archive file labelled as a 2024 energy balance is Honduras's balance; it was not used.
- The REPORT names the pull request number, which exists only after the branch is pushed; it is added in a second commit that changes only the REPORT (force push is not used).
