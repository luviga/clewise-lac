# REPORT LAC_AUTOMATION_SCOUT (stamp 20261205T214406Z)

Published evidence on robotics and automation, sized against the BAU values of the six energy models. The job is read-only for the models. Nothing here enters BAU, NDC or LTS, and no model value was written.

## Failed, blocked or pending items

- Search S13 (P1 precedents in energy system models): 20,129 hits, and 2,211 after tightening. It was logged and skipped. Precedents came from the agency reports and the literature leads.
- 21 documents are pending (`sources_pending.csv`). The ones that matter most:
  - Brown and Dodder (2019), automated vehicles in MARKAL. PMC blocks scripts, and it is the closest precedent to OSeMOSYS.
  - The IFR World Robotics full reports (paid). They may print countries beyond Mexico and Brazil.
  - The OLACDE technical document behind the 5 percent AI share for 2035 (not found).
  - The IEA data files (account needed).
  - Five open access reviews blocked by their publishers (MDPI, Elsevier, Hindawi).
- 37 of the 67 literature records kept in screening were not downloaded (paywalled or publisher blocks). The 30 downloaded records, three leads and five reference trail documents supply the literature evidence.
- No source prints a data centre, robot or automated vehicle figure for any of the six countries. Every size in `sizing.csv` is a transfer from world, regional or United States figures.
- D1 (industrial robots) and C1 (power technology costs) have no sourced range and were not sized.

## Starting commit

`origin/main` at the merge of pull request #30. The brief names the commit before it, and section 3 was checked at that earlier commit. The Stage 4 case table was read on `main`, where #30 had placed it.

## Searches and screening

OpenAlex, 2015 to 2027, title terms and title-and-abstract terms as in the brief (`searches.csv`, `search_log.csv`). The first 300 records of each search were screened by a written rule, then by hand (`screening.csv`, `screening_overrides.csv`).

| Search | Channel | Hits | Screened | Kept by rule | Kept after manual pass |
| --- | --- | --- | --- | --- | --- |
| S01 | D1 | 85 | 85 | 27 | 3 |
| S02 | D1 | 73 | 73 | 26 | 4 |
| S03 | D1 | 878 | 300 | 97 | 7 |
| S04 | D1 | 92 | 92 | 33 | 3 |
| S05 | D2 | 184 | 184 | 56 | 4 |
| S06 | D3 | 366 | 300 | 158 | 15 |
| S07 | D3 | 36 | 36 | 8 | 2 |
| S08 | T1 | 313 | 300 | 138 | 12 |
| S09 | T1, C2 | 168 | 168 | 47 | 8 |
| S10 | T2, C2 | 123 | 123 | 42 | 7 |
| S11 | C1 | 318 | 300 | 92 | 7 |
| S12 | C1, C2 | 5 | 5 | 2 | 0 |
| S13 | P1 | 20,129 | skipped | | |
| S13b | P1 | 2,211 | skipped | | |
| S14 | D1, D3 | 16 | 16 | 2 | 1 |

That gives 67 unique records kept. A2 added 22 agency documents (IEA, OLACDE, IDB, UNDP, IFR, World Bank and ITU, LBNL). A3 added 19 country documents. The reference trails added five more.

`sources.csv` holds 101 sources: 22 agency, 19 country, 35 literature and the 25 NDC and LTS documents. `evidence.csv` holds 202 rows. Every value in it was found on its cited page by `scripts/check_values.py` (292 of 292 printed values). The B3 spot check confirmed 15 of 15 in the first round (`spot_checks.csv`).

## D1 Robots and automated production

- Robot stock is printed for the world, the Americas, Mexico and Brazil only:
  - World stock 4,663,698 in 2024 (AG-13 page 4) and about 5 million in 2025 (AG-17).
  - Robot density 177 per 10,000 manufacturing employees in 2024 (AG-13 page 7); Mexico 64 on the new 2025 baseline (AG-19).
  - Brazil installations almost 4,300 in 2025 (AG-17).
- No source prints electricity use per industrial robot per year. Laboratory tests give shares of robot energy: standstill saving 13.94 percent (LIT-W4387583665 page 7). Automated warehouse shuttles use 1.5 kWh per hour against 2.0 for a forklift (LIT-W4411911382 page 7).
- The sources disagree in direction. A cross-country panel finds lower carbon intensity with more robots, -0.0265 percent per 1 percent more robot penetration (LIT-W7223175884 page 14). The IEA puts world industrial energy savings from AI adoption at around 8 EJ in 2035 (AG-01 page 137).
- Size: not sized. Class C.

## D2 Service and humanoid robots

- IFR prints world unit sales only: about 250,000 professional service robots and 34.2 million consumer robots in 2025 (AG-18).
- Two preprints by one author give world humanoid robot electricity:
  - 2035: 15.8, 22.9 and 1,519 TWh in the Constrained, Reference and Abundance scenarios (LIT-W7225418876 page 8 Table 2); 2.5, 13.3 and 79.5 TWh in the Low, Central and High cases (LIT-W7210293611 page 10 Table 3).
  - 2050: 103, 1,348 and 5,427 TWh.
  - Electricity per robot: 702 to 5,796 kWh a year (LIT-W7210293611 Table 3).
- Size, as the world share of electricity applied to each country, the same percentage everywhere:
  - 2035: 0.007 to 4.5 percent of BAU electricity demand (central 0.04 to 0.07).
  - 2050: 0.2 to 10.9 percent (central 2.7), which is 0.4 PJ in Jamaica to 5.4 PJ in the Dominican Republic.
- Class A.

## D3 Data centres

- IEA Central and South America, Base Case only, no value beyond 2030:
  - 2025 report: 1.7 TWh in 2024 and 3.3 TWh in 2030 (AG-01 page 260 Table A.4).
  - 2026 update: 1.4 TWh in 2024 and 2.7 TWh in 2030 (AG-02 page 110).
  - Regional load factor 46 to 47 percent.
- OLADE: AI uses 1.6 percent of regional electricity in 2023 and 5 percent in 2035, just over 120 TWh (AG-03 page 2). The figure multiplies a count of 455 data centres by a world average of about 50 GWh per centre.
- OLACDE Panorama 2025: data centres reach 10 percent of regional electricity in 2050 in the NET0 scenario only; BAU carries no data centre driver (AG-07 page 514).
- The sources disagree by more than an order of magnitude on the present level: 1.7 TWh (IEA) against about 29 TWh implied by the OLADE share and 30 TWh quoted from an equipment maker (AG-08).
- No country document prints a data centre MW or energy figure. Ecuador counts 12 certified data centres (CTY-ECU-02 page 24).
- Size, the same percentage in every country:
  - 2030: 0.07 to 0.09 percent of BAU electricity demand (IEA basis).
  - 2035: 3.6 percent (OLADE basis).
  - 2050: 9.3 percent (OLACDE NET0 basis), which is 1.5 PJ in Jamaica to 18.6 PJ in the Dominican Republic.
- Class A for added energy on the commercial row; class B for a separate flat data centre load.

## T1 Automated passenger vehicles

- Light-duty travel demand:
  - Up 4 to 60 percent from cheaper travel time, low automation to level 4 (LIT-W2259684855 page 9).
  - Scenario multipliers 1.09, 1.49, 1.56 and 1.89 (Table 3, page 13).
  - 14 percent above the reference case in 2050 in the EIA national model's autonomous cases (LIT-L-EIA2018AV).
- Observed robotaxis in California run empty for 42 to 53 percent of vehicle miles (LIT-W7221446002, LIT-W7214747620). Simulations give 11 percent (LIT-R-FAGNANT2014) and 20 to 35 percent (LIT-W3126407732).
- The sources disagree in direction:
  - Total road energy runs from -45 percent to more than double across scenarios (LIT-W2259684855 page 11).
  - A Chinese city case gives -40 to -60 percent energy, but +6 percent energy and +101 percent vehicle-km at the lowest fare (LIT-W4321851637).
  - Vehicle-level energy per km changes from -2 to -25 percent (LIT-L-TAIEBAT2018 page 12) and +7 to +22 percent from higher highway speeds (LIT-W2259684855 page 6).
- Size in 2050:
  - Private passenger demand +4 to +60 percent (central +14), which is 3.8 Gpkm in Jamaica to 45.8 Gpkm in Guatemala, and 26.3 PJ of road gasoline in Ecuador.
  - Car energy per vehicle-km -25 to +22 percent.
  - No source prints 2030 or 2035 values for these effects.
- Class A. Class B for a shared taxi technology with its own occupancy and empty running.

## T2 Automated freight

- Truck platooning tests give 2 to 15 percent fuel savings per truck (LIT-W4406628722 page 11; LIT-R-LAMMERT2014; LIT-R-MCAULIFFE2018).
- Fleet data turn these into 1.7 to 5.7 percent of fleet fuel (LIT-W2936987956 pages 9 to 10).
- The EIA cites 4 percent (LIT-L-EIA2018AV), and the EIA 2017 study gives 6.7 to 18.6 percent lower freight truck fuel in 2050 across its technology cases (LIT-L-EIA2017CAV page 83).
- Freight demand multipliers of 1.11 to 1.68 under automation (LIT-W2259684855 Table 3) work against the saving.
- Size in 2050: heavy truck energy per vehicle-km -1.7 to -5.7 percent (central -4) in the five models with trucks.
- Class A.

## C1 Costs of power technologies

- No source prints a change in capital or O&M cost from robotic cleaning, installation or inspection.
- Cleaning is about 20 percent of the lifetime O&M cost of a modelled 10 MW plant with O&M of 14.36 USD per kW per year (LIT-R-WALKER2020 pages 28 to 29). Utility-scale O&M fell from 30 to 15 USD per kW per year from 2011 to 2015 (page 11).
- Soiling costs 6.9 percent of output after 8 weeks uncleaned (LIT-W2946077977 page 3) and 20 to 40 percent a year in arid climates (LIT-W7211972651 page 2). These bear on output, not cost.
- Size: not sized. Class C.

## C2 Costs of vehicles and transport service

- Automation systems cost 1,500 to 3,000 USD per vehicle for levels 1 to 2 (LIT-L-EIA2018AV). A level 4 system adds 5,000 USD (LIT-L-EIA2017CAV page 50). Sensor packages cost 7,500 to 7,999 USD (page 30). All are vendor prices of 2016 to 2018.
- Service cost per passenger-mile falls about 60 percent (LIT-R-STEPHENS2016) to more than 80 percent (LIT-L-EIA2017CAV page 62). An automated taxi in Zurich costs 0.75 CHF per km (LIT-W3126407732). These cuts come from removing the driver, a cost the models do not hold.
- Size, car capital cost (CR, DR, GUA, HON, JAM_TRANSPORT):
  - 2035: +9.1 to +49.2 percent.
  - 2050: +9.3 to +50.1 percent (central +30.9 in Guatemala to +50.1 in Costa Rica).
  - The size depends on each model's distance per car (7,500 to 20,000 km a year).
- Class A for the car price; class C for the service cost.

## P1 Precedents

- **EIA NEMS (AEO2018).** Two autonomous vehicle cases raise light-duty vehicle miles by 14 percent and transport energy by 3 to 4 percent in 2050 against the Reference case. They set fleet autonomous vehicles at 65,000 miles a year and a 7 percent platooning gain on 50 percent of platoonable truck mileage (LIT-L-EIA2018AV).
- **EIA 2017 fuel-impact model.** Light-duty fuel changes by -44.4 to +42.0 percent in 2050 (LIT-L-EIA2017CAV page 83), with inputs from the NREL bounds study (LIT-R-STEPHENS2016).
- **IEA power model.** Data centre load enters as demand and is supplied by the model, over 1,000 TWh of generation in 2030 (AG-01 page 86).
- **OLACDE SAME model.** Data centre growth is a premise of NET0 only (AG-07 page 463).
- **Capacity expansion models.** A Texas model adds data centres at 17.5 percent of demand with a 90 percent load factor (LIT-W7162789977). A Jamaica study co-locates a 15 MW data centre with renewables (LIT-W7213503656).
- **MARKAL.** The MARKAL study is pending.

## Term hits in the NDC and LTS documents

25 documents were searched (`ndc_lts_term_hits.csv`, 60 rows). 18 have no hit.

Costa Rica's decarbonisation plan (NDC-CR-02 English, NDC-CR-03 Spanish, pages 74 to 75) names data centres among innovation areas. It calls for a cluster of data centres outside the Greater Metropolitan Area and names the automation of a port among labour changes. It prints no capacity or energy figure.

The other hits concern digitalisation of transport, institutions, monitoring or reporting:
- NDC-CR-01 (EN-11, FOLU-4)
- NDC-DR-01 (industrial digitalisation, smart grids)
- NDC-ECU-03
- NDC-HON-01
- NDC-JAM-02 (artificial intelligence for reporting)

The only numbers attached are counts of pilots, plans or cities. None carries an energy figure.

## Per-country answer of step C2

Does the demand forecast behind each model's electricity demand already count data centre or automation load?

| Country | Answer | Source and locator | Basis |
| --- | --- | --- | --- |
| Costa Rica | no | CTY-CR-01 pages 74 to 79 | neural-network sector models on value added, prices and clients; adds electric mobility and distributed generation only |
| Dominican Republic | no | CTY-DR-01 pages 322 to 323 | growth rates by activity from macroeconomic assumptions; names no data centre or digital load |
| Ecuador | no | CTY-ECU-01 pages 112 to 113 and 128 | econometric on GDP plus singular loads (mining, cement, steel, shrimp, oil fields, electric mobility); the data centres named are the utilities' own IT centres |
| Guatemala | no | CTY-GUA-01 pages 28 and 31 | regression and econometric models on GDP, population and access; adjusts for electric vehicles and rural electrification |
| Honduras | no | CTY-HON-02 pages 29 and 32 | econometric and trend models by sector, a large-consumer survey and an electric vehicle diffusion model |
| Jamaica | no | CTY-JAM-01 pages 35 to 36 | econometric forecast on socio-economic variables; adds electric vehicles and distributed generation |

A load already running in the base years sits inside the history these forecasts extend. Growth of such load beyond trend is not counted, so an added case load does not count it a second time.

## Gate results

| Gate | Result |
| --- | --- |
| 1 Files changed only under the job folder | PASS (see the pull request diff; `git status --short` clean outside the folder) |
| 2 Source ids of evidence, sizing and proposal in `sources.csv`; every evidence row has a locator | PASS (202 evidence rows, 176 sizing rows, 11 proposal rows) |
| 3 Every source file exists with a matching SHA-256 | PASS (101 files) |
| 4 Spot check ends 15 of 15 confirmed | PASS (round 1) |
| 5 `scripts/check_sizing.py` | PASS (176 rows, no difference above 0.1 percent; a deliberate error was caught in a test run) |
| 6 No abstract, full text, search script or API key in tracked files; no em dash in files written; ASSUMPTION sentences reread | PASS (`scripts/gates.py`; the brief copy is verbatim and holds none either) |

## Pull request

Draft pull request #31 (branch job/automation-scout), opened after the commit of steps E to F; this line came in a further commit.
