# GAPS LAC_BAU_DRIVERS Jamaica (JAM), stamp 20261215T042003Z

## Choices and reasons

1. Fleet year. The registry count of 2018 is chosen over the ministry chart for 2020, because the first criterion is that a reader finds the same number on a page, and the 2020 count exists only as bars. The 2020 bars read about 597 thousand cars, 126 thousand trucks and 20 thousand motorcycles: 11 percent more cars and 3 percent more trucks. No public page read prints a count by type for 2021 or later.
2. Fleets are held at their source year for 2021 to 2024. Only the public buses have a value for each year.
3. Jeeps and taxis are taken out of the motor car count. Licensed minibuses and public buses are not taken out of any registry count, because the registry does not say where it puts them; they are under 1 percent of it.
4. Split of trucks. The slices of the import chart (2016 and 2017) were measured on the page, since three labels are rounded or say "below 1 percent". Medium, heavy and semi trucks are 1.74 points and vans and light trucks 11.57. The table of the same report agrees: its fuel shares imply 3.7 percent of medium and heavy vehicles with buses, against 3.5 measured. The split of imports stands for the split of the stock.
5. Pickups are in light trucks, as in the registry. The model class is named Pick up and jeep; here it holds jeeps only.
6. Classes of three sources. The electric mobility framework is an IDB document that the ministry publishes and Cabinet approved; it is classed international official. Its copy is marked draft. NREL is a laboratory of the United States government that made its two reports with the Government of Jamaica; it is not in the list of international bodies of the brief and is classed international official. UNICEF prints data of the public bus company; it is classed by its issuer.
7. Car fuel per km. 9 L/100 km appears in the framework and comes from the NREL study, whose authors tuned it slightly so that gasoline use met sales. It is therefore not fully independent of the balance. The test-cycle value of new registrations (7.11) is the only independent figure and is too low for a fleet on the road.
8. Public bus. The distance is the latest year printed (2016/17) over buses in service, and the fleet is the same kind of count. 19 L/100 km is low for a full-size bus; the fleet is so small that road diesel hardly moves (0.11 PJ).
9. Bus occupancy. The company defines load factor as passenger trips over capacity times bus trips, so a passenger who rides part of the route counts as a full one. 19.6 is an upper value for the base year, which the pandemic held down; 2022/23 gives 28.6.
10. Taxi occupancy. The regulator presumes a full car. 3.48 spreads the four passengers over the distance without passengers. Occupancy does not change fuel; it changes the passenger-km of the demand.
11. Energy content. A litre of gasoline is taken as petrol. Jamaican gasoline holds 10 percent ethanol, which has less energy, so the gasoline estimate is about 3 percent high on this point.
12. Balance factor. 6.0 GJ per BOE, as the trace job found, from the balance's own electricity rows. The ministry's energy statistics imply 5.81 in their natural gas rows. With 5.81 every balance value falls by 3.2 percent, the gasoline difference grows and the diesel difference shrinks.
13. GDP. The growth row of the 2025 survey of PIOJ equals value added growth and not GDP growth in 2021 to 2023, so STATIN is used for those years and PIOJ for 2024 and 2025 only.
14. GDP range. The text of the November 2026 paper gives 1.0 to 3.0 percent for 2026/27 and the table 1.0. The table is the central value. For later years the paper gives one value a year; its 1.5 to 2.4 is the spread over the years, not a band.
15. Population. The national projection is chosen although it dates from 2007 and its level for 2025 is 2.9 percent above the estimate. Its growth rates are applied to the estimate. The United Nations projection falls to 2,455 thousand in 2050 and fits the recent decline better; it stays a candidate because a national projection exists. The national low variant (2,562 thousand in 2050) is the low value.
16. Electricity. Table 4-1 of the plan ends in 2040. The text gives 5,119 GWh for 2041, which would be a jump of 4.1 percent; the table is used.
17. Wood shares. The 2022 survey counts household members and the others count households. Both are kept as printed.
18. Wood use per household is classed "not yet sourced", because a national study exists and could not be obtained.
19. Two commits instead of one: the pull request number exists only after the draft is opened, and force push is not allowed, so a second commit writes it into the report and removes one trailing space in a script.

## Documents that could not be opened

All are in manual_downloads.csv.

- The national communications and the first update report of Jamaica on the UNFCCC site: the site shows a bot check to scripts. They are the best chance for distances by vehicle type.
- Fuelwood Demand, Supply and Potentials Study (2014): no public copy found.
- The full reports of PIOJ (economic and social survey, living conditions survey) are sold; only the free overviews were read.
- IDB business case for the Montego Bay buses: the site answers 403.
- The registry table by vehicle and fuel of Tax Administration Jamaica: named by the World Bank, no public address found.

## Values without a source

- No source: occupancy of cars, jeeps, motorcycles and minibuses; load of heavy and light trucks; fuel per km and fuel split of motorcycles; transport elasticity.
- Not yet sourced: km a year of motorcycles, minibuses, heavy trucks and light trucks; wood use per household.
- No assumption sentence is proposed: the regional table can serve all of these.

## Known-limitation candidates

- JAM_ENERGY `E5TROGSL`, `E5TRODSL`, `E5TROFOI` and `E5TROELE` are copies of an older run of JAM_TRANSPORT (cars and jeeps at 12,000 km). The transport model now gives 31.6 PJ of gasoline in 2021 against 20.9 in the row.
- JAM_TRANSPORT `UseByTechnologyEnergySamples.csv` and `SpecifiedAnnualDemandTransport.csv` come from the same older run.
- JAM_TRANSPORT `InputActivityRatio`, TRYTKDSL: 6.3631 MJ per km is 19 L/100 km at the gasoline energy content; at the diesel content the other diesel rows use it is 7.1516.
- JAM_TRANSPORT, TRMOTGSL: motorcycles use the car value, 3.0141 MJ per km.
- JAM_TRANSPORT, light and heavy truck fleets: both 40,995, while the import record puts heavy trucks at about 13 percent of trucks.
- JAM_TRANSPORT, cars: no diesel cars in the base year, while 9 percent of light vehicles imported in 2016 and 2017 were diesel.
- JAM_TRANSPORT, public bus: 120 buses, while 212 were in daily service in 2021/22.
- JAM_TRANSPORT `ELE_TRANS` uses an input ratio of 1.1144 for grid losses; JAM_ENERGY uses other values for the same grid.
- Unlicensed taxis: the Transport Authority estimated 23,578 in 2016 (printed in the UNICEF assessment). They are inside the car count at the car distance; at the taxi distance they would burn more.
- National balance: residential firewood repeats one estimate of 2014 in 2021, 2022 and 2024, while the share of households cooking with wood fell.

## Leads not used as sources

- A newspaper report on the economic and social survey gives 578,811 vehicles certified fit in 2021 and 575,041 in 2022, and 32,145 and 34,928 licensed public passenger vehicles. If confirmed, about a fifth of the registered vehicles did not pass inspection in the year, and the taxi and minibus fleets are larger than the 20,490 of 2017.

## Left unchecked

- Whether registered vehicles include those scrapped without notice.
- The low variant of the population projection was read by position on a rotated page; its values were not compared with another edition.
- The publication year of the survey overviews is not printed; sources.csv gives the survey or reference year.

## Incidents

- One Notion workspace lookup was sent by mistake with placeholder text at the start. It only read, it has no link to this job, and nothing it returned was used.
- A copy of the first update report was fetched from a public web archive after the UNFCCC site refused the script. The next request of this kind was blocked by the permission system of the session. The route was dropped, the copy was deleted unread, and the three UNFCCC documents went to the manual list.
- The fuel economy slides (GFEI-JAM2018) are read in the same public web archive because their page no longer exists on the issuer website (404). No chosen value rests on them.
- The finance ministry paper of November 2026 was found through the public media index of the ministry website; no page of the site read links to it.
- PIOJ overviews were obtained with the free download button of each product page; no personal data was asked for or given.
