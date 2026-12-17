# GAPS LAC_BAU_DRIVERS REG

## Choices and their reasons

1. Non-residential fuel uses the elasticity of total final consumption (0.910). The regional values by sector (industry 0.82, services 0.78) are ten-year responses with data to 2010. A long-run value with data to 2019 and all six countries was preferred.
2. The high value for electricity is the central value plus its printed standard error, because no regional estimate read is higher.
3. Passenger transport uses 1.07 (Yeh and others), not the 1.06 of the regression table of Nkiriki and others. The table value holds urbanisation constant with a coefficient of -2.30, and the rule has no urbanisation term.
4. Freight uses 1.07 (IEA), not the 0.66 of Nkiriki and others. The IEA relates road tonne-km per capita to GDP per capita; the other value covers all land freight and is the low value.
5. Guatemala uses the national forest study for firewood although the survey-based paper gives about half in rural areas, because a national official source goes first and its ratio can be rebuilt. The paper gives the low value.
6. Honduras uses Table 4 of Pachauri and others (energy per user), not the 2.52 kg of its Table 3, because Table 3 does not say whether the average is over users. The energy of Table 4 was read as the energy of the wood burnt: it is about ten times the gas use of gas users in the same table.
7. Jamaica and Costa Rica use the United Nations default for wood. The 0.5 t stands in a concept note of 2022. A draft tool of 2025 lowers it to 0.4 t (wet basis), which is the low value.
8. Costa Rican distances stand in as fallback for other countries. The class is national official because the issuer is the operator of the mandatory inspection. They are measured in one country, and each row carries an ASSUMPTION sentence.
9. The yearbook of 2018 was chosen over 2021, because three models start in 2018 and the later average covers the pandemic.
10. The central load of heavy trucks is the low end of the IEA range and that of medium trucks is the middle. Both are choices within a printed range.
11. A RAND Europe review (elasticities of 0.5 to 1.4 and 0.5 to 1.5) and the reports of the International Council on Clean Transportation were treated as leads, because they are not official and not peer-reviewed.
12. The class of a row in `parameters.csv` is the class of its central value. Low and high values may come from another class; the page column names each.
13. Tables `firewood_calc.csv` and `page_check.csv` are added to the outputs the brief lists. They hold the firewood steps and the page checks.

## Documents that could not be opened

Ten, in `manual_downloads.csv`. Three matter:

- CEPAL 2011, national firewood survey of Honduras. It would settle 5.2 kg against 2.52 kg per person a day.
- The statistical appendix of the Costa Rica survey of 2013. It would settle the 8.43 passengers behind 4.6365.
- Marques, Uhr and Uhr 2023, residential electricity 0.92 (paywall). It does not change a chosen value.

The sites of the Inter-American Development Bank, ITF, CAF, ESMAP, SciELO Chile and the energy ministry of Guatemala refused automated downloads. The first two refusals came with a client that presented itself as a browser; it was then replaced by a plain one, and refused sites were left alone. IDB-TN-2922 was read from a public copy of another institution.

## No source or not yet sourced

In `parameters.csv`: none. In `candidates.csv`:

- no source: 14.3 persons per bus; 0.25 persons per taxi; the distances 7,500, 9,000, 10,500, 44,000 and 45,000 km.
- not yet sourced: 4.6365 persons per minibus; 0.92 for residential electricity.
- No occupancy was read for tourism buses and no Latin American fleet value for the fuel use of medium trucks (Brazil prints 5.6 km per litre from tests).
- No range was printed for taxis, public buses and light trucks (occupancy or load), and for the distance of light and medium trucks. Their low and high cells are empty.

## Known-limitation candidates

1. `A-O_Demand.xlsx`, sheet `Demand_Projection`, freight share rows of Guatemala, Honduras, the Dominican Republic and Jamaica transport: 11.16 t and 1.86 t are capacities used as average loads, so tonne-km are too high. Costa Rica holds other values (13.737 and 2.213), whose source (the transport survey of 2021) was not opened; they may be capacities too.
2. Same sheet, Honduras, Dominican Republic and Jamaica transport: 0.25 persons per taxi is probably a share of places, not a number of persons.
3. Same sheet, Costa Rica: the distance of microbuses (32,843 km) is the line of tourism transport in the yearbook of 2021.
4. `A-Xtra_Projections.xlsx`, sheet `Projections`, Guatemala: `e_Freight` is empty from 2031 to 2049. What the compiler does with the empty cells was not checked.
5. Same sheet, Costa Rica: `e_Public` is a tenth of `e_Passenger` (0.0726 against 0.7264), with no note on why.
6. The wood of households that use it beside another main fuel is outside the rule "households cooking with wood", if the count takes main fuel only. In Honduras such households use almost as much wood per person.

## Left unchecked

- Whether the two copies of IDB-TN-2922 agree; the publisher's file could not be opened.
- The published version of Burke and Csereklyei in Energy Economics; the working paper was read.
- The moisture of the wood in the Dominican, Ecuadorian and Honduran values. The conversion assumes 2.59 boe per t.
- The inspection yearbook of 2020 was not looked up, and the other yearbooks have between 2 and 11 pages without text that the search for the five distances could not read.
- Population growth was not applied in the comparison of section 3 of the REPORT; the two ends of the interval are given instead.

## Incidents

- The first version of the download script used a wrong article number for Pachauri and others and fetched another paper; it was deleted and the right one read.
- The pull request number was added to the REPORT in a second small commit, as in the earlier trace jobs, so the branch holds two commits and not one.
