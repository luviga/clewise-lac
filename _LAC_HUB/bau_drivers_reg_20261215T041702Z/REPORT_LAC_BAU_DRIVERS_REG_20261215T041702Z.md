# REPORT LAC_BAU_DRIVERS REG: the parameters all six countries share

Pull request: #47 (draft). Branch `job/drivers-reg`, started from `main` after #38; the start tree matched the brief, so the six trace merges are in. No model file, workbook, input table or config row changed.

## 1. Result

| Parameter | Central | Low | High | Central value from |
|---|---|---|---|---|
| Income elasticity per capita, non-residential fuel | 0.910 | 0.69 | 1.001 | Inter-American Development Bank, TN-2922, Table A3 p.34 |
| Income elasticity per capita, electricity | 1.084 | 0.81 | 1.303 | same note, Table A5 p.36 |
| Passenger-km per capita to GDP per capita | 1.07 | 0.68 | 1.12 | Yeh and others 2022, p.2 |
| Road tonne-km per capita to GDP per capita | 1.07 | 0.66 | 1.28 | IEA, The Future of Trucks, p.23 |
| Wood per wood-using household, Guatemala, national | 116.6 GJ a year | 79.4 | 151.8 | INAB, IARNA and FAO 2012, pp.41-42 |
| same, Guatemala urban and rural | 46.9 and 151.8 | 43.6 and 79.4 | 71.3 and 214.8 | same study |
| same, Honduras urban and rural | 94.8 and 102.1 | 89.4 and 76.7 | 102.1 and 111.9 | Pachauri and others 2018, Table 4 p.6 |
| same, Dominican Republic | 40.4 | 22.2 | 48.3 | May 2013, p.29 |
| same, Ecuador | 53.1 | 42.0 | 89.1 | Vallejo and Caicedo 2020, p.418 |
| Wood per person in wood-using households, Jamaica and Costa Rica | 7.52 GJ a year | 6.02 | 11.13 | UNFCCC concept note, p.26 |

Three findings matter most for the input job:

1. The truck loads of the models are capacities. The Costa Rica transport survey of 2013 (p.26) prints 11.16 t and 1.86 t as the average capacity of heavy and light trucks. Guatemala, Honduras, the Dominican Republic and Jamaica use them as the average load. Tonne-km are therefore too high in the four models. Road fuel is not affected, because it is fleet times km times fuel per km.
2. The values shared by the models are Costa Rican, and five distances have no source. The 9,000 km of the trucks and the 7,500 km of the cars are attributed in the models to the Costa Rica inspection yearbook of 2018. That yearbook prints 32,599 km for trucks and 14,773 km for cars (p.42). Guatemala also uses 3.28 MJ per km for the diesel heavy truck, about a quarter of the Mexican fleet value of 37.9 litres per 100 km (some 13.6 MJ per km at 36 MJ per litre, for orientation). Low distance and low fuel per km are the likely reasons why its road diesel falls short of the balance; the country run decides.
3. Wood use per household is uncertain by a factor of two in rural Guatemala: 151.8 GJ in the national forest study against 79.4 GJ in the living conditions survey of 2006. This range will move the firewood demand more than any growth assumption.

`parameters.csv` holds 35 rows: 21 international official, 9 national official, 5 literature, 0 no source, 0 not yet sourced. The class is that of the central value. `candidates.csv` holds 92 rows.

## 2. Income elasticity (step C1)

Rule for the model, with D demand, P population, Y real GDP and e the elasticity:

D(y) = D(y-1) x [P(y) / P(y-1)] x { [Y(y)/P(y)] / [Y(y-1)/P(y-1)] }^e

With e = 1 this is the present rule of constant energy intensity.

Fuel, central 0.910. It is the long-run elasticity of total final consumption per capita for Latin America and the Caribbean, 1971 to 2019, and all six countries are in the sample (Table A2). All the values the brief listed for this note were read on the page and are correct. The low value 0.69 is the regional response over ten years without solid biofuels (Burke and Csereklyei 2016, Table 7). The high value 1.001 comes from ten Latin American countries in 2010 to 2022 (Izquierdo and others 2026, Table 5), with a wide interval of 0.381 to 1.620.

Two limits. Total final consumption covers homes, transport and electricity too. The only regional values by sector are ten-year responses of 0.82 for industry and 0.78 for services (Burke and Csereklyei, Table 7), and both lie inside the range. Second, the estimate includes a time trend for each country, which the rule does not carry.

Electricity, central 1.084, from the same note and method. It is for the years after an official plan ends. No regional estimate read is higher, so the high value adds the printed standard error (0.219).

## 3. Transport activity (step C2)

Both central values are 1.07. This is a coincidence of two separate sources: Yeh and others for road passenger distance, and the IEA for road tonne-km. Both relate activity per person to GDP per person, which is the form of the rule. Both are associations across countries, mostly richer than these six.

The low values come from a regression on International Transport Forum data (Nkiriki and others 2022, Table 1). Its preferred model gives 1.06 for passengers, close to the central value, but only 0.66 for freight.

The models apply their elasticity to total GDP. In that form the sourced value lies between 1.00 (all growth is population) and 1.07 (no population growth). Growth of demand from 2025 to 2050, with each model's own GDP path in both columns:

| Model | Typed elasticity 2025 | 2050 | Demand with typed values | Demand with the sourced value |
|---|---|---|---|---|
| Guatemala, passenger | 2.40 | 0.43 | x2.48 | x2.54 to x2.71 |
| Guatemala, freight | 1.80 | 0.12 | not computed, empty cells 2031 to 2049 | x2.54 to x2.71 |
| Honduras, both | 0.61 | 0.30 | x1.48 | x2.36 to x2.51 |
| Dominican Republic, both | 0.89 | 0.31 | x1.60 | x2.36 to x2.51 |
| Costa Rica, passenger | 0.73 | 0.73 | x1.87 | x2.36 to x2.51 |
| Costa Rica, freight | 0.65 | 0.65 | x1.76 | x2.36 to x2.51 |
| Jamaica transport, both | 1.00 | 0.91 | x1.66 | x1.75 to x1.82 |
| Ecuador | 1.00 | 1.00 | drives no demand | not applicable |

The typed values fall with time and the sourced one does not. The sources read describe such a fall for rich countries (Fouquet 2012: 0.8 in the United Kingdom in 2010), not for countries at this income. The low value of the range covers that case.

## 4. Firewood (step C3)

Guatemala. The national study gives 15,418,233.58 t of dry wood in 1,992,430 households, 7.738 t each, for cooking, heating and hot water. Rebuilding it from its own tables gives 1,992,525 households, so the urban (3.1 t) and rural (10.1 t) averages can be trusted as the study's own. The study's residential total equals 232 PJ in 2010; the model types 296 PJ in 2018.

Honduras. Pachauri and others use the national firewood survey of 2011. A health organisation summary of the same survey prints 5.2 kg per person a day, twice the 2.52 kg of Pachauri and others. The survey itself was not found in the public repository, so this conflict is open.

Use beside another fuel. In Honduras households with wood only use 5.4 kg per person a day and those that combine it with another fuel 5 kg (PAHO profile, p.7), only 7 percent less. More than 20 percent of households combine fuels (World Bank 2013, p.3). Counting only the households whose main fuel is wood therefore leaves out wood.

Projections to 2035. OLACDE holds the share of people using wood at 12 percent of the region in its base scenario, by assumption (p.7), and reaches 5 percent with replacement (p.12). ECLAC prints residential wood growth of 2.09, 1.11 and -0.35 percent a year for the SICA countries in 2015 to 2035 (p.53). Pachauri and others expect about half of rural Guatemalans and two-thirds of rural Hondurans without clean fuel or stove in 2030 (p.10).

## 5. Shared vehicle values (step C4)

Origin of the repeated values:

| Model value | Origin | Status |
|---|---|---|
| 1.5, 1.1 and 1.6 persons (car, motorcycle, jeep) | Costa Rica transport survey 2013, Cuadro 4, p.25 | found, as printed |
| 11.16 t and 1.86 t | same survey, p.26 | found, but printed as capacity |
| 7,327 km (motorcycle, Honduras) | Costa Rica inspection yearbook 2018, p.42 | found |
| All Costa Rican distances | Costa Rica inspection yearbook 2021, p.19 | found, seven of seven |
| 4.6365 persons (minibus) | 8.43 x 0.55 | 8.43 is not in the published survey, which prints 1.5 occupants; not yet sourced |
| 14.3 persons (bus) | 26 x 0.55, half of 52 places times a share | assumption, no source |
| 0.25 persons (taxi) | the survey prints 1.2 occupants, 24.06 percent of the places; probably a share entered as persons | no source |
| 7,500, 9,000, 10,500, 44,000 and 45,000 km | attributed to the yearbook of 2018, which prints other values | no source |

Fallback values, for classes where a country run finds no national source:

| Class | Occupancy or load | km a year | Litres per 100 km |
|---|---|---|---|
| Car, jeep, pick-up | 2 persons | 14,773 | 7.2 car, 10.6 jeep and pick-up |
| Motorcycle | 1.5 persons | 7,327 | 4.0 |
| Taxi | 1.1 passengers | 48,704 | 7.2 |
| Minibus | 6.9 persons | 37,097 | 14.3 |
| Public bus | 26.47 persons | 65,460 | 42.5 |
| Tourism bus | none read | 45,876 | 42.5 |
| Light truck, up to 3.5 t | 0.5 t | 11,000 | 10.6 |
| Medium truck | 7 t | 30,000 | none chosen; Brazil 5.6 km per litre |
| Heavy truck | 12 t | 51,000 | 37.9 |

Fuel per km is the Mexican fleet in use in 2015 (ECLAC, p.126). Truck distances are Latin American averages of the IEA (Inter-American Development Bank, p.77). Distances of the other classes are Costa Rican inspection averages, a transfer from one country, because no international source read prints them for the region. Their ASSUMPTION sentences are in `parameters.csv`. The models' heavy truck class holds every truck above 3.5 t, so the medium and heavy rows must be weighted with the registry of each country.

## 6. Gates

1. `git status --short` shows only the job folder. Passed.
2. 35 of 35 rows of `parameters.csv` have one class and a reason. Passed. `transport_legs.csv` is for country runs.
3. 35 of 35 rows have a source, a page and the value as printed; 38 of 38 sources have a URL and a file in `downloads/`. Cited places: 172, places whose page was opened: 172. For 164 a script found the value or its label in the text of the page (`page_check.csv`), and 8 stand in a table printed as a picture and were read on the rendered page. Passed.
4. No internal file, trace table, CLG page or CLG repository in `sources.csv`: 0 hits. Passed.
5. For country runs only.
6. `git diff --check` clean. Passed.

Tools: Python 3.11.7, pandas 2.1.4 and openpyxl 3.0.10 checked; own virtual environment with PyMuPDF 2.2, openpyxl 3.1.5 and requests 2.34.2; GitHub CLI 2.107.0; Git 2.49.0.

## Annex: searches

Step C1, search strings and the results they gave (titles as listed):

1. "IDB-TN-2922 Balza income elasticity energy consumption per capita Latin America and the Caribbean total final consumption pdf": IDB-TN-2922; Composition and Sensitivity of Residential Energy Consumption; Green or Growth.
2. "Burke Csereklyei Understanding the energy-GDP elasticity: A sectoral approach pdf working paper": CAMA 45/2016; Energy Economics 58; WPS8322.
3. "Marques Uhr Uhr income elasticity residential electricity demand Latin America panel 2023": the paper at Emerald (paywall) and library records.
4. "Latin America energy demand income elasticity per capita panel cointegration 2019 to 2024 total final energy consumption long-run elasticity": Izquierdo and others 2026; Campo and Sarmiento 2013; IDB-TN-2922; Vale and Parente 2026 (Brazil, temperature).
5. "Balza Does Income Growth ... econstor OR repec OR ssrn full text": the copy at the World Federation of Development Financing Institutions, which was used.
6. "meta-analysis income elasticity energy demand developing countries long-run 2018 to 2025": Havranek and Kokes; Hunt and Kipouros 2023; an Ecuador study of 2016; a meta-analysis on renewable energy deployment.
7. "Galindo Samaniego Alatorre Ferrer Reyes meta-analysis income and price elasticities of gasoline demand": CEPAL Review 117.
8. "industrial OR commercial energy demand income elasticity Latin America Central America panel long run": an industrial electricity study for Brazil (0.25 in its abstract, paywall); IDB-TN-2922; World Bank 2011.
9. "income elasticity electricity demand Latin America Caribbean long run panel Central America": World Bank 2011; a panel of 31 countries of 2024 (page gave no text).
10. "electricity consumption GDP long-run elasticity Central America panel cointegration": studies of renewable energy and growth from 2010 to 2014, no elasticity of demand.

Steps C2 to C4, search strings: passenger-km and tonne-km GDP elasticity in developing countries and Latin America (3 searches); trends in transport elasticities; wood use per household in Guatemala, Honduras, the Dominican Republic, Ecuador and Jamaica (6); clean cooking outlook of OLADE; Pachauri 2018; World Bank 2013; default wood use of the UNFCCC; projections of cooking with wood; "4.6365" with "11.16" (no result on the web; the notes of the model workbooks gave the lead to the Costa Rica survey); the survey of 2013 and the inspection yearbooks (3); truck distances and loads in Latin America; occupancy in Latin American cities; default values of the UNFCCC, UNEP, UNECE and the Global Environment Facility (4); fuel use of cars, buses and trucks (3); the repository of ECLAC through its own search (8).
