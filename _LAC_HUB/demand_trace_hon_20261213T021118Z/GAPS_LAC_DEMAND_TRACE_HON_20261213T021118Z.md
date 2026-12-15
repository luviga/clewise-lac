# GAPS LAC_DEMAND_TRACE Honduras (HON), stamp 20261213T021118Z

## Judgement calls

1. Conversion factor. The balances print kBEP. I used 1 GWh = 0.6196 kBEP as printed in BEN 2025 (citing OLADE 2017), the only edition that states it. The model's values imply 0.62 kBEP per GWh; the difference (0.07 percent) is far inside the tolerance, so no row's result depends on the choice.
2. Tolerance. 2 percent or 0.05 PJ, whichever is larger, as the brief sets; written as an ASSUMPTION in REPORT.
3. Each year against its own edition. Later editions may revise earlier years; the brief asks for the balance of each year, so revisions were not used to clear a row. I searched the later editions for the model's 2018 to 2020 values of the non-matching rows and found none.
4. Mapping of industry. Where construction is printed as its own sector row (2018, 2019, 2023) it is added to industry; from 2020 INDUSTRIAL already includes mines and construction. The 2023 diesel sum matches the model exactly, so the mapping follows the model's own reading. In 2018 the model leaves out the 168 kBEP of gasoline of Construccion y otros; listed as non-matching rather than remapped.
5. Aviation kerosene. E5TACKER maps to all transport kerosene (aviation plus the small unspecified transport cell); the model holds that total in every year (2020: 198 = 189 + 9 kBEP).
6. Class of rows held at zero. A row that is zero in 2024 and zero after, with a zero or absent balance cell, is `method recoverable`: one rule, and the only input is the balance cell. E6TRNOMOT (zero in every year, a placeholder for policy cases) is classed the same way with no source needed.
7. Class of the electricity rows. Table C-2 holds the rates to 2040 only; after 2040 the rule holds the 2040 rate. Because the document does not hold the rate for 2041 to 2050, the rows are `method recoverable`, not `sourced`.
8. Class of LPG exports. The compiled values (not the workbook) are classed. The rule, hold the 2018-2024 mean, reproduces 11.4114 PJ exactly and all seven inputs match the balances, so the row is `method recoverable`. E5EXPELE follows the same rule but two of its inputs (2019, 2020) differ from the balance, so it is `unexplained`.
9. Share rows. Flat rows whose base value cannot be matched to a published value are `unexplained`; the rule (held flat) is the mode itself.
10. Sizing of the transport rows. Their fuel and emissions depend on the solved vehicle mix. I sized them with the 2024 fuel and emissions per unit of demand at the vehicle activity floors of the compiled BAU, held for 2035 and 2050, because the floors fall to zero for some vehicles in 2050 and would understate a demand row. These figures only rank rows.
11. Emission factors. The model's own CO2e factors: label CO2e_DE of each T5 supply technology for E5 rows, label CO2e of the T4 fuel technologies for transport.
12. Proposals. GDP-driven proposals use elasticity 1, the central bank's observed growth for 2025 (3.75 percent) and then 3.5 percent a year, the midpoint of the central bank's projection range for 2026 and 2027, held to 2050 as a stand-in until the finance ministry path is read; residential rows use the statistics institute's population projection, which prints 2035, 2040, 2045 and 2050 directly, so no interpolation is needed for the proposed years; exports use the 2018-2024 balance mean, the rule the model already applies to LPG exports. The transport proposal roughly doubles 2050 passenger demand against the model, because the model's elasticity falls to 0.30; the elasticity is the open question for the hub.
13. Loss percentages. Two published measures are reported: the PERDIDAS cell of the matrix over electricity available, and the secretariat's national grid percentage against billed consumption printed in the text. The model is compared with both.
14. GDP source. Observed real GDP growth 2019 to 2025 comes from the central bank's Boletin Estadistico Edicion Especial 2025 (Cuadro 105). That table is a picture in the PDF; it was rendered at 300 dpi and read by eye into `work/bch_cuadro105_read_by_eye.csv`. The growth recomputed from the printed levels equals the printed one-decimal growth in every year for every row read except mining, whose small levels (about 450 million lempiras) are rounded so that the recomputed growth differs by 0.1 to 0.2 points; mining is not used. 2019 growth is the printed 2.6 because the 2018 level is not in this edition. For 2026 and 2027 the central bank prints a range (3.0 to 4.0); the tables show its midpoint and say so. No international GDP source is used.
15. Population source. The statistics institute's projection 2013-2050 (Tomo 9) is based on the 2013 census and prints totals 0.6 to 0.8 million below the UN World Population Prospects 2022 estimates that the model's side sheet copies. Its tables are by year to 2030 and then every five years. The 2030 five-year page has no total in its text layer, so 2030 is taken from the annual table; on the 2019 page the text layer splits the total, so every total is read as men plus women and checked against the printed total where it is whole. The UN file is kept in `sources.csv` only to name the origin of the side-sheet population; it is never a comparison value.
16. Source order for the remaining international candidates. National sources tried and the result:
    - GDP observed 2019-2025: central bank (Cuadro 105 of the 2025 statistical bulletin) publishes it; used. The World Bank series is dropped; its 2015-2018 values served only the 2015-2024 average of the first commit, which the central bank projection range replaces.
    - GDP projected: central bank Programa Monetario 2026-2027 publishes 2026 and 2027 as a range; used. Finance ministry medium-term framework 2027-2030 (connection refused on 2026-12-13, as on the first run) and the gazette copy of the 2026-2029 framework (HTTP 403): not yet sourced, in `manual_downloads.csv`. The IMF fallback is dropped from `manual_downloads.csv`, because a national source exists.
    - Population observed and projected: statistics institute Tomo 9 publishes it; used. The World Bank population series is dropped.
    - Energy balance conversion (0.6196 kBEP per GWh): printed in the national balance 2025, which cites OLADE; the national print is the source.
    No international source remains as the source of any value.

## Documents that could not be opened

- Finance ministry medium-term framework 2027-2030 (connection refused, again on 2026-12-13) and the gazette copy of the 2026-2029 framework (HTTP 403). A fetch agent was refused in the same way.
- Central bank: the file listing of its document library could not be queried (the request was refused before it reached the server); the two central bank documents used were found by web search and open directly. The central bank's spreadsheet edition of Honduras en Cifras was therefore not opened; the PDF bulletin gives the same table.
- Transmission and distribution losses by year from ENEE or the regulator: not found; the 2018 to 2021 utility statistical bulletins in the archive have no loss table.
Three documents are in `manual_downloads.csv`: the two finance ministry frameworks and the ENEE or regulator loss statistics.

Read from copies: BEN 2024, the operator's plan 2026-2035 and its annexes, the statistics institute fleet report and the UN population file came from the read-only source archive; their original URLs are cited. The UN file in the archive is a web archive copy of the URL cited. The central bank bulletin, the central bank monetary programme and the statistics institute population projection were downloaded from the URLs cited.

## Known-limitation candidates

- `A-O_Demand.xlsx`, sheet growth_formula: the population row copies the UN World Population Prospects 2022 (0.6 to 0.8 million above the statistics institute's projection); unused by the compiler today, but any rule that reads it would start from a non-national population.

- `A2_Extra_Inputs/A-Xtra_Projections.xlsx` and `_GDP_Ref.xlsx`: the GDP growth column (3.87, -1.52, 3.5) is the same table found in the CR, DR and GUA energy folders and is not Honduras data; it drives the four transport demands.
- `B1_Scenario_Config.xlsx`, sheet Efficiency: the BAU row for E5EXPLPG is labelled Demand Commecial Electricity, and it overrides the workbook row silently (the workbook still shows 4.1 percent growth).
- Electricity demand rows grow with the operator's system demand rates, which include electromobility and self-generation, while the model also builds electric vehicles on the transport side: possible double counting of electromobility growth.
- `A-O_Demand.xlsx`, Demand_Projection: heavy and light trucks have the same fleet (71,800) and km (9,000).
- E5INDCOK: industrial coke is zero from 2020 because the balances moved coke to autoproducers; cement-kiln coke emissions then depend on the autoproducer technologies, not on a demand row.
- E5TOT rows (other transport) hold 0 to 0.001 PJ while the balances print maritime and unspecified transport diesel and gasoline (for example 106.87 and 58.82 kBEP in 2021); that fuel sits nowhere in the model except through the road rows.
- The 2025 loss ratio (1.457) differs from both its neighbours (1.4446) with no visible reason.

## Left unchecked

- The occupancy rates and km per vehicle of the nine share rows (no national survey found).
- 2018 to 2020 industrial electricity and 2018 to 2019 industrial coke: the source of the model's values was not found.
- The CLG documentation (a lead) says the trend scenario follows historical growth by consuming subsector. The central bank's value added by activity 2019-2025 does not give 4.1, 3.4 or 3.0 percent for manufacturing, commerce or agriculture (REPORT section 4); averages over earlier years (before 2019) were not checked, because the 2025 bulletin starts in 2019.

## Incidents

- The 2019 matrix is an embedded picture of 292 by 860 pixels; it was enlarged and read by eye (47 cells), then confirmed by the model match (every 2019 cell matched except electricity exports and two industry cells listed in REPORT).
- The matrix reader caught one wrong cell (2024 industrial gasoline 11 instead of 113), one missing row (2022 agriculture) and the 2025 commercial and agriculture rows (not needed for the history); the first two were checked on the rendered page and set in `work/ben_overrides.csv`.
- The brief asks for one commit and a REPORT that names the pull request number. The number is known only after the pull request is opened and a force push is not allowed, so the number is added in a second commit that changes only REPORT, GAPS and PROGRESS.
- Clock: the stamp was taken from the machine clock in UTC at the start.
