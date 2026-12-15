# GAPS LAC_BAU_DRIVERS Guatemala

## Decision needed before the input job

The sourced distance of cars and pick-ups (14,900 km a year) doubles road gasoline against the balance. It is a Mexican value that CEPAL applied to Guatemala because it found none for the country. It stays the chosen value under the choice rule, as the only candidate an official body prints. The regional table should offer an alternative, and the input job should compare the two.

## Choices and reasons

- Balance: UN energy statistics in place of the MEM balances, because the MEM site refused downloads. The UN figures come with a heating value for each fuel and reproduce the printed 2018 book (119,266 TJ of road oil products).
- Fleet: the bulletins of the transit directorate, which reprint the SAT registry by type. The last bulletin of each year was used; for 2023 that is November.
- Class mapping: cars, vans and SUVs, and jeeps go to Automobiles; pick-ups to Light truck; trucks, tractor units and freight transport to Heavy truck; buses and minibuses to the three bus classes together.
- Bus group: the registry total is split with the model shares of 2018 (12.8, 72.4 and 14.8 percent).
- Years 2018 to 2020: the model fleet stays, because the counts by type could not be opened.
- Distance of heavy trucks: 51,000 km, the only value printed for Guatemala. It describes freight companies and is likely high for the registry.
- Gasoline per km: 7.37 km per litre, which includes the correction CEPAL makes for the age of the fleet. Conversion: 0.7407 kg per litre (IEA) and 44.3 MJ per kg (UN).
- Motorcycle fuel use printed by CEPAL (0.42 km per litre) was rejected, since the unit must be wrong.
- GDP: the Banguat report of September 2026 was preferred to the multiannual budget 2023-2027, which prints older projections (2.7 percent for 2027; `parameter_candidates.csv`).
- Electricity: the low case stays empty because the plan drops it.
- Survey shares were computed from INE's public household files with the survey weights (`scripts/surveys.py`). They reproduce figures printed elsewhere: 71.4 percent for 2011 in INE's environmental compendium, and 70.1 percent for 2014 in CEPAL against 69.83 here.

## Documents that could not be opened

All are in `manual_downloads.csv` (15 entries). The ones that matter most:

- MEM energy balances 2018 to 2024: blocked by the site's security service.
- SAT Parque vehicular 2018 to 2020: the page asks for a browser check.
- Plan de Desarrollo Vial 2018-2032: occupancy rates and truck loads.
- Finance ministry budgets 2026 and 2027 with their multiannual sections: a GDP path beyond 2027.
- National inventory and transparency reports at the UNFCCC: transport activity data.
- The 2012 firewood study of INAB, IARNA and FAO: the server answered with an error.

No blocked page was read by another route. A lookup of archived copies of the MEM and SAT files was tried once, was refused by the permission system of this session, and was not repeated.

## Values without a source

- No source: distance of motorcycles and of the three bus classes; fuel per km of every diesel class, of motorcycles and of gasoline minibuses; truck loads; fuel split by class; split of the bus group; wood use per household; transport elasticity to GDP.
- Not yet sourced: fleet by type in 2018; occupancy of the five passenger classes.

## Leads

- A study of the Universidad de San Carlos gives 9.28 litres per 100 km for light vehicles entering the country (about 10.8 km per litre). Papers are sources only for the two adjustable parameters.
- A banking association reprints SAT counts by type for 2018 to 2020 (for December 2018: 1,358,756 motorcycles, 760,713 cars, 595,896 pick-ups). Seen in a search result only.
- The web page of the IMF's June 2026 statement arrived with garbled text in its table, so its GDP figures were not used.

## Known-limitation candidates

- `TotalTechnologyAnnualActivityLowerLimit.csv`, 2018: the lower limits add up to more than the class activity for light trucks (13.300 against 12.754 Gvkm) and automobiles (23.734 against 23.279). The road fuel of the model is therefore above what its legs give.
- `A-O_AR_Model_Base_Year.xlsx`, sheet `Transport`: six cells differ from the compiled values.
- `A-O_AR_Projections.xlsx`: gasoline light trucks at 0.44 MJ per km and the diesel heavy truck at 3.28 MJ per km, the same as a minibus.
- `A-Xtra_Projections.xlsx`: `e_Freight` is blank from 2031 to 2049.
- UN road diesel is about 30 percent below national diesel consumption for all uses in 2022 and 2024, while gasoline agrees within 3 percent.
- `E5RESFIR` grows 2.8 times to 2050, twice as fast as the population.

## Left unchecked

- Urban and rural shares of the census were read in CEPAL, because the INE table prints the national total only.
- ENCOVI 2023 has no national total in the document opened, and its household file is not on INE's data portal.
- The age of the truck sample behind the 51,000 km is unknown; the figure cites an IDB study that could not be opened.

## Incidents

- Downloads that a site refused were saved as error pages under document names in `downloads/` (for example `BALANCE-ENERGETICO-2018.pdf`). An early clean-up command was refused by the safety check, so they remain. They are ignored by Git and cited nowhere.
- The gate script found one wrong citation (bulletin 09-2020 in place of 12-2020). It was corrected before the commit.
