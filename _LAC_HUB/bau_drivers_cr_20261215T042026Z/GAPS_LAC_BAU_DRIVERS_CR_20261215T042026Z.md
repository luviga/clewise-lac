# GAPS LAC_BAU_DRIVERS CR (stamp 20261215T042026Z)

## Choices and reasons

Fleet
- The transport ministry count printed by the statistics institute is taken for every class: it is printed every year from 2020 to 2025 with the same definition (vehicles that paid the yearly insurance and circulation duty). The inspection counts are inspections, not vehicles.
- Sedans and SUVs: the count has one line for both. It is split with the 2013 transport survey (74.6 percent automobile, 25.4 percent jeep), the only national table that separates them. The survey's 21,543 family microbuses are left out of the split. The model holds 46.7 percent SUVs, so this split moves fuel from SUVs to sedans.
- Buses and microbuses: the count has one line for both. It is split with the inspections of 2021 (28.4 percent public route). The model class Microbuses is read as tourism, student and special service buses, because its distance equals the printed value of tourism buses.
- The two splits are held for all years.

km a year
- The technical inspection operator is read as the technical inspection body the brief names, so its yearbook is a national official source.
- Classes that match one printed type take its value. Microbuses and heavy freight group several types and take the mean weighted by inspections. This assumes the grouped types are inspected equally often. For heavy freight the printed value of rigid trucks alone (26,979 km) stays in the table as a candidate.
- The yearbook leaves out vehicles of model year 2020 and later, which probably drive more.

Fuel per km
- The survey table by vehicle type (p.36, column by odometer) is taken for gasoline and diesel alike. The values by fuel stand only in program lines (p.31) and stay as candidates.
- Buses: the regulator's 0.42 litres per km is taken. The survey had no answer for buses and gave them the microbus value. The energy ministry measured 0.55 litres per km on one San Jose route.
- The regulator's value comes from a 2015 presentation of the method then in force. The method of 2016 prints values by type of route in a table whose image is missing on the page opened.
- Litres become MJ with the litres and terajoules of the 2022 balance, the publisher's own factor.

Fuel split
- Sedans and SUVs share one split because the inspection table prints them together. In the 2013 survey diesel is 2.4 percent of automobiles and 22.9 percent of jeeps.
- Dual vehicles are counted fully as LPG. LPG taxis have no technology in the model and are left out of the estimate. Four hybrid route buses and 42 gasoline microbuses are left out for the same reason.

Occupancy and load
- The survey's 1.9 persons for buses and 1.5 for microbuses were counted at fuel stations, so they are not the passengers on board.
- The survey's 11.16 t and 1.86 t are average capacity. They are rejected as loads and left to the regional table.
- No ASSUMPTION sentence is proposed: the regional table can serve every leg without a national source.

Growth parameters
- GDP observed: the finance ministry chart of September 2026 is taken because the central bank's own database could not be opened. Its April edition prints slightly different values for 2019 to 2021 (2021: 7.9); the September edition is newer and averages the central bank's 3.7 percent for 2020 to 2024.
- GDP projected: the central bank to 2028, the finance ministry from 2029 to 2031. The finance ministry path rests on the July 2026 projection, so the two parts come from different rounds.
- Electricity: sales are taken instead of generation because the model's demand rows are final use. Rates are the printed ones, rounded to 0.1 point. The sales column can be used where more digits are needed.
- Firewood: use per dwelling counts every dwelling that uses wood, while the yearly household survey counts dwellings whose main fuel is wood. Applying one to the other leaves out wood used in second stoves.
- The household survey counts occupied dwellings, not households. There are about 0.7 to 1 percent more households than dwellings.

## Documents that could not be opened

Listed in `manual_downloads.csv` with what each would settle. The main ones:
- Balances of 2021, 2023 and 2024: not on the ministry site at any address found, and the web archive has no copy. The bottom-up comparison therefore has one balance year, 2022.
- Transport ministry repository and the national greenhouse gas inventory: both sites ask for a browser check, which was not bypassed.
- Census 2011 and 2022 and household survey tables before 2019: the site refuses scripts. The wood share before 2019 and its urban and rural split are missing.
- Eight documents whose own site did not serve them were opened through web archive copies. `sources.csv` gives the original address and the copy date.
- The VII national energy plan was opened from a third-party copy of the ministry document.

## No source and not yet sourced

- No source (18 leg rows): occupancy of buses and microbuses; load of heavy and light freight; fuel per km of LPG vehicles (six classes), hybrid sedans, SUVs and taxis, and electric sedans, SUVs, taxis, motorcycles and light freight.
- No source (1 parameter row): elasticity of passenger or freight activity to GDP.
- Not yet sourced: the road balance of 2021, 2023 and 2024 (12 rows of `transport_bottom_up.csv`).

## Known-limitation candidates

- `A-O_AR_Projections.xlsx`, sheet Transport: diesel microbuses use 12.78 MJ per km and diesel buses 2.61. The sourced values are 4.47 and 15.01, so the two model values look exchanged.
- The 2013 transport survey of Costa Rica prints the 1.5, 1.6 and 1.1 persons and the 11.16 and 1.86 t that repeat across the Guatemala, Honduras, Dominican Republic and Jamaica models. It prints the tonnes as capacity. It does not print 4.6365 or 14.3.
- The Honduras motorcycle distance (7,327 km) equals the Costa Rica value for motorcycles in the inspection yearbook of 2018.
- `A-O_AR_Model_Base_Year.xlsx`, sheet Transport, names the transport survey as the reference of its fuel per km values. The survey prints km per gallon and no MJ per km, and the model values do not follow from its table.
- `A-O_Demand.xlsx`: 433,719 motorcycles against 306,160 in circulation in 2021.
- Special equipment (18,325 vehicles in 2021; tank trucks, refuse trucks, farm machinery) has no class in the model. The 2018 balance gives it 2.49 PJ of road fuel.
- `A2_Extra_Inputs/NDC_CR_20250623.xlsx` holds a copy of the growth inputs that no script names.
- Firewood: the model has no firewood demand, while dwellings times use gives 2.75 PJ in 2021.
- The 2018 residential survey finds 1.15 percent of dwellings using wood, about a quarter of the share the statistics institute prints for 2019.

## Left unchecked

- Whether the 5.50 PJ of diesel under uses not identified in the 2022 balance includes road use.
- The distance of 2022 to 2025: no inspection yearbook after 2021 was found, so recovery from the travel restrictions is not in the estimate.
- Whether the fleet above 3,500 kg includes every tractor unit; the table note does not say.
- The GDP level that would replace `_GDP_Ref.xlsx`.

## Incidents

- A first command that would have tested many web hosts at once was refused by the session's permission check. It was not repeated; single documents were downloaded instead.
- The web archive was offline for some requests and was asked again later.
- The pull request number is added in a second, report-only commit, because the request can only be opened after the first commit.
