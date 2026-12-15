# GAPS LAC_BAU_DRIVERS ECU (stamp 20261215T042028Z)

## Decision for Luis

The missing legs exist in print, but only in papers, which the brief does not accept as a source for transport legs. J. C. Sierra, "Estimating road transport fuel consumption in Ecuador", Energy Policy 92 (2016), 359-368, prints a full set for Ecuador. It takes km a day from odometer readings of the Quito vehicle inspection, on samples of 11 to 127 vehicles a class, and fuel use partly from foreign sources. The values below were read on its pages 363 and 364. They are in no table of this job.

| Class | Km a day, private | Km a day, for hire | Km per litre, gasoline | Km per litre, diesel |
|---|---|---|---|---|
| Car | 58 | 200 | 12.42 | 13.37 |
| Off-road (SUV) | 58 | 200 | 9.70 | 10.83 |
| Pickup | 80 | 135 | 7.61 | 8.75 |
| Motorcycle | 20 | 35 | 18.17 | 20.00 |
| Bus | 250 | 400 | 2.25 | 2.50 |
| Cargo truck | 147 | 147 | 3.75 | 4.13 |
| Tractor unit | 320 | 320 | 1.75 | 2.00 |
| Dump truck | 190 | 190 | 1.75 | 2.00 |
| Tanker | 200 | 200 | 2.00 | 2.25 |

Either papers are accepted for Ecuador's legs, or the INER report of 2014 is obtained, or the regional table fills them.

## Choices and reasons

1. A municipal company (Cayambe) and the national transit agency are classed "national official", because the class list has no line for local government. The definition column says the Cayambe values cover one canton.
2. Cayambe values are chosen for buses, taxis and vans although they cover one canton, because they are the only official printed values read. Traceability comes before correctness in the criteria. Section 5 of the REPORT shows why they should not stand for the country unchecked.
3. The taxi value of 35 km per gallon is also chosen for private gasoline cars: same registry class, same fuel.
4. The bus value of 5.50 km per gallon is computed from 30 gallons a day, 28 days, 12 months and 55,490 km. All four numbers are printed; the result is not.
5. The freight survey is used only for trucks, tractor trailers and tankers for hire. It covers routes longer than 100 km, so it is not used for private trucks or dump trucks.
6. "Not yet sourced" marks legs that a named official document should settle (the INER report). "No source" marks legs for which no such document is known.
7. The lead values of the papers are kept out of transport_legs.csv, because a row with a number invites use.
8. Observed GDP comes from the central bank's own series, not from the copy in the balance, which is an older edition.
9. Low GDP growth in 2027 uses the strong El Nino case (-1.4 points), the lower end of the printed range. No high value is printed.
10. Electricity uses the sum of two printed tables (CNEL units and other companies), because the plan prints no single total for sales in its base case.
11. The balance is BEN 2025 for all years it covers. Firewood from 2011 to 2014 comes from BEN 2021.
12. The fleet of 2023 comes from the tables published for 2023 (3,065,967 vehicles). INEC later revised that total to 3,078,364 without a new table by class and fuel.
13. The plan is cited at a public copy, as in the trace job; the ministry lists the plan on its own site.

## Documents that could not be opened

Listed in manual_downloads.csv (9 lines). The most useful are the INER report of 2014 (no address known) and the national inventory document of 2022. The site of the climate convention refuses automated download. An attempt to look for copies in a public web archive was stopped by the permission settings of this session, and it was not repeated. A browser should open the file directly.

## Values without a source

- No source: firewood use per household; elasticity of transport activity to GDP; persons per household after 2022 (an ASSUMPTION is proposed); occupancy and load of every class; all legs of the class "other".
- Not yet sourced: km a year of private cars, SUVs, pickups, motorcycles, private vans, private trucks, tractor trailers and tankers, and dump trucks; fuel per km of SUVs, pickups, motorcycles, private vans, trucks, tractor trailers, tankers and dump trucks.

## Known-limitation candidates

- The brief describes the road fuel of Ecuador as E5TROGSL and E5TRODSL. These are passenger rows; road freight is in E5TCADSL and E5TCAGSL.
- E5TROLPG holds 0.553 PJ in 2021, the value of an older balance. BEN 2025 prints 634.5 kBEP, 3.69 PJ.
- BEN 2025 now gives observed values for 2025, so the typed rows of 2024 and 2025 can be compared with two observed years.
- `A1_Outputs/reference_PLANMICC` holds an internal workbook with km and km per gallon by vehicle type and no source named. It is a lead only.
- The ministry adjusted the electricity plan in April 2026 (MAE-MAE-2026-0049-AM). The text could not be opened, so it is not known whether the demand projection changed.

## Left unchecked

- INEC's yearly household survey asks for the main cooking fuel, but no published table with the answer was found, so only the census waves are used. The microdata were not processed.
- Residential firewood of 2010 was not read. The check for 2010 uses the balance of 2011.
- The INEC figures for 2023 to 2025 are semi-definitive or provisional.

## Incidents

- One combined download command was refused by the permission settings (see above). Its other parts, open publications at their own publishers, were then run on their own.
- The job has two commits: the pull request number exists only after the push, and the second commit adds it to REPORT.
