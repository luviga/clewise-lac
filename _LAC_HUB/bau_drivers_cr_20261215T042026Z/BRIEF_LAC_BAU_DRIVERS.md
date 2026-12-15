# BRIEF LAC_BAU_DRIVERS: the transport legs and the growth parameters behind the BAU demand of the six energy models, traced to sources, with no model value changed

Repository: https://github.com/luviga/clewise-lac. `main` is expected to hold the six LAC_DEMAND_TRACE merges (#36, #35, #37, #40, #39, #38) on top of `e05dc05`.

This brief is run seven times, as parallel jobs. The launch prompt names the run: one of CR (Costa Rica), DR (Dominican Republic), ECU (Ecuador), GUA (Guatemala), HON (Honduras), JAM (Jamaica), or REG (the regional run for the parameters all six countries share). Below, `<cc>` is that code in lower case. A country run does sections 5A and 5B for its country only. The REG run does section 5C only. Other runs work at the same time in their own clones; never touch their folders.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, apply the four criteria of section 2 and record the choice in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push. Estimate: 2 to 4 hours on Opus. Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

The six demand trace jobs showed that no demand row of any country can be reproduced from official sources. Luis decided on 13 and 14 December 2026 that the models change so that every demand is traceable, and set the rules the next job (the input job) will apply. This job collects the values those rules need. It changes nothing in the models.

The rules already decided, which this job serves:

1. Road transport is fleet times km per vehicle a year times fuel per km, class by class. The bottom-up estimate built from those legs prevails over the national energy balance. The balance road fuel stays a reported check: no scaling to it, and the difference by fuel and year is reported.
2. Growth follows the official path as far as it is published and then holds its last rate: GDP from the central bank or the finance ministry, population from the statistics institute, electricity from the operator's or ministry's plan.
3. Two adjustable parameters, each with a central, a low and a high value in one table: an income elasticity per capita in place of constant energy intensity, and firewood as households cooking with wood times use per household.
4. Every demand row starts from the latest published national balance, and every balance value is converted with the publisher's own factor.

This job sets the central values. A later job explores variants and ranges, so do not run sensitivity cases here.

## 2. The standard

Sources, in this order:

1. National official sources: the vehicle registry and transport ministry, the statistics institute (censuses, household surveys, population projections), the central bank and the finance ministry, the energy ministry, the system operator and the regulator, and national plans published by the government. Prefer a document Luis can download and open (PDF, XLSX).
2. International official sources only where no national official source publishes the value: OLADE, UN statistics, IEA, IMF, World Bank, IDB, ITF.
3. For the two adjustable parameters of rule 3 and for the transport activity elasticities of section 5C only (Luis, 14 December): peer-reviewed papers and reports of international organisations are sources too, because no national office publishes these values.
4. Anything else (consultancy reports, news, websites without an issuer) is a lead, never a source.

Never a source, always a lead: any internal file (workbook, sheet, cell, CSV of this repository, handover, job output, local path), the tables of the LAC_DEMAND_TRACE jobs, CLG's own documentation (endrch-hon.readthedocs.io, jam-lts.readthedocs.io, lts-rd.readthedocs.io) and the CLG GitHub models. Use them to find the external documents they cite. Only those documents, downloaded and read in this job, count.

The reading rule (Luis, 14 December): every value this job defines is downloaded and read on its page by this job. For each value record the title, issuer, year, URL, page or table, and the value exactly as printed with its unit (`value_as_printed`). A value taken from a search result, a summary or an abstract without opening the document is not read. Download each document into your job folder `downloads/` (ignored by Git). If a document cannot be opened or downloaded, record it in `manual_downloads.csv` (URL, title, what it would settle), and class the value "not yet sourced".

The choice rule (Luis, 14 December): where several candidate values exist for one parameter, list them all and choose one by four criteria, in this order: traceability (a reader can find the same number on a public page), repeatability (the same steps give the same number next year), correctness (the definition, year, unit and coverage fit what the model needs), understandability (the choice can be explained in one sentence). Write the one sentence. The candidates you did not choose stay in the table.

ASSUMPTION sentences, where a value has no source: state the value with unit and coverage, the plain reason, and a check against a public document. Never mention jobs, hubs, files of this repository, or what was not found ("not found", "kept as used", "retained" are not reasons).

Tracked documents: plain English, no em dashes, no machine paths, no hash values, pull requests by number.

Scope is frozen. Do only what section 5 lists. Anything new you find goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is. Do not fix it. No model file, workbook, input table or config row changes.

## 3. Facts already checked by values (hub 37, at `e05dc05`, unless a line says otherwise)

### Where the transport legs sit

- Five models hold vehicle classes: GUA_ENERGY, HON_ENERGY, RD_ENERGY, CR_ENERGY and JAM_TRANSPORT. In each, sheet `Demand_Projection` of `A1_Outputs/A-O_Demand.xlsx` has rows of type `Share` under each transport demand, with three columns: `Ref.Cap.BY` (fleet, vehicles), `Ref.OAR.BY` (occupancy in persons per vehicle, or load in tonnes per vehicle) and `Ref.km.BY` (km per vehicle a year). In every one of the five models the base-year transport demand equals the sum over its share rows of fleet times occupancy times km (for example Guatemala heavy freight: 172,885 vehicles times 9,000 km times 11.16 t gives 17.36 Gtkm, the 2018 demand; Honduras 71,800 times 9,000 times 11.16 gives 7.21 Gtkm).
- Fuel per km reaches the model as `B1_Output_Params/BAU/InputActivityRatio.csv` (MJ per km for each vehicle technology, output 1 Gvkm). Sheet `Transport` of `A1_Outputs/A-O_AR_Model_Base_Year.xlsx` holds the same base-year values in Honduras, the Dominican Republic and Jamaica transport, and all but one in Costa Rica (SUV diesel: compiled 2.9131, sheet 2.3757). In Guatemala several cells differ (gasoline cars: compiled 2.1551, sheet 1.1551; motorcycles 1.155 against 2.36; public bus diesel 3.28 against 3.24). The compiled files are what the model receives: use them, find by value which workbook they come from, and name every difference.
- The split of each class by fuel in the base year comes from the base-year `ResidualCapacity.csv` and the activity limits (`TotalTechnologyAnnualActivityLowerLimit.csv`).
- ECU_Energy and JAM_ENERGY hold no vehicle classes. Road fuel is typed demand rows: Ecuador `E5TROGSL` 95.12 PJ and `E5TRODSL` 13.34 PJ in 2021 (109.8 and 15.26 in 2024; 188.0 and 26.42 in 2050); Jamaica energy `E5TROGSL` 20.87 PJ and `E5TRODSL` 9.325 PJ in 2021 (37.42 and 17.87 in 2050). The Jamaica vehicle classes are in JAM_TRANSPORT.

### The legs as the models hold them (fleet / occupancy or load / km a year)

| Model, base year | Class | Fleet | Occupancy or load | km a year |
|---|---|---|---|---|
| GUA_ENERGY, 2018 | Automobiles | 1,211,173 | 1.5 | 19,220 |
| | Motorcycle | 1,326,789 | 1.1 | 9,390 |
| | Bus private | 14,140 | 17.5 | 50,400 |
| | Minibus | 80,300 | 6 | 50,400 |
| | Bus public | 16,400 | 17.5 | 50,400 |
| | Heavy truck | 172,885 | 11.16 | 9,000 |
| | Light truck | 619,135 | 1.86 | 20,600 |
| HON_ENERGY, 2018 | Automobiles | 326,670 | 1.5 | 7,500 |
| | Motorcycle | 848,800 | 1.1 | 7,327 |
| | Pick up and jeep | 585,400 | 1.6 | 7,500 |
| | Bus tourism | 3,118 | 14.3 | 44,000 |
| | Bus public | 32,700 | 14.3 | 26,000 |
| | Minibus | 18,800 | 4.6365 | 20,000 |
| | Taxi | 50,100 | 0.25 | 25,000 |
| | Heavy truck | 71,800 | 11.16 | 9,000 |
| | Light truck | 71,800 | 1.86 | 9,000 |
| RD_ENERGY, 2018 | Automobiles | 881,250 | 1.5 | 7,500 |
| | Motorcycle | 2,398,511 | 1.1 | 10,500 |
| | Jeep | 449,918 | 1.6 | 7,500 |
| | Taxi (conchos) | 17,630 | 0.25 | 45,000 |
| | Bus public | 4,960 | 14.3 | 44,000 |
| | Minibus (guagua) | 95,059 | 4.6365 | 44,000 |
| | Bus tourism | 1,130 | 14.3 | 44,000 |
| | Heavy truck | 23,013 | 11.16 | 9,000 |
| | Light truck | 454,019 | 1.86 | 9,000 |
| CR_ENERGY, 2021 | Microbuses | 5,480 | 4.6365 | 32,843 |
| | Buses | 4,400 | 11.2 | 58,999 |
| | Taxis | 11,647 | 1.1 | 46,880 |
| | Motorcycles | 433,719 | 1.1 | 7,413 |
| | Sedans | about 551,700 | 1.4 | 12,095 |
| | SUVs | about 483,600 | 1.5 | 12,095 |
| | Heavy freight | 48,072 | 13.737 | 26,979 |
| | Light freight | 229,267 | 2.213 | 15,455 |
| JAM_TRANSPORT, 2021 | Automobiles | 386,709 | 1.5 | 20,000 |
| | Motorcycle | 28,227 | 1.1 | 12,000 |
| | Pick up and jeep | 27,372 | 1.6 | 20,000 |
| | Taxi | 17,897 | 0.25 | 45,000 |
| | Minibus | 2,508 | 4.6365 | 40,000 |
| | Bus public | 120 | 14.3 | 45,000 |
| | Heavy truck | 40,995 | 11.16 | 27,000 |
| | Light truck | 40,995 | 1.86 | 10,000 |

Rail, aerial tramway, maritime and aviation rows hold placeholders (fleet 1 or 2, or share 0); list them and leave them out of the road estimate.

Points these values raise, to settle from sources:

- The same occupancy and load values sit in several countries: 1.5, 1.1, 1.6, 14.3, 4.6365, 0.25, 11.16 t and 1.86 t. The heavy truck runs 9,000 km a year in Guatemala, Honduras and the Dominican Republic, about a third of the Costa Rica and Jamaica values. No country holds its own measured value for these, as far as the files show.
- In Honduras and in Jamaica the light truck fleet equals the heavy truck fleet to the unit (71,800 and 40,995).
- Taxi occupancy is 0.25 persons per vehicle in Honduras, the Dominican Republic and Jamaica.
- Fuel per km as compiled, base year: Guatemala has 3.28 MJ per km for the diesel heavy truck, minibus, private bus and public bus and 3.278 for the diesel light truck, against 8.60 for diesel cars and 0.44 for gasoline light trucks. Jamaica transport has 3.0141 MJ per km for gasoline cars, motorcycles and taxis alike, and 6.3631 for both the diesel heavy truck and the gasoline public bus. Light truck diesel 3.7142 and gasoline 4.4768 are the same in Honduras, the Dominican Republic and Jamaica. Costa Rica has 12.78 MJ per km for diesel microbuses and 2.61 for diesel buses, and 3.0279 for both diesel and gasoline sedans. The public diesel bus uses 16.58 MJ per km in Honduras and 3.87 in the Dominican Republic. The Dominican heavy truck on gasoline uses 0.3 MJ per km.
- Guatemala as modelled in 2018 (hub 36, compiled files): diesel rebuilds to 36.1 PJ against 66.3 PJ in the MEM balance, gasoline to 75.2 PJ against 68.6. Road diesel against the balances elsewhere, from the trace jobs: about 30 percent low in Jamaica, 18 percent low in Honduras (2024), 28.5 percent high in Costa Rica (2022), within 5 percent in the Dominican Republic.

### How transport demand grows

- The compiler grows each transport demand as demand(y) = demand(y-1) times (1 + e(y) times Variation_GDP(y) / 100), with `e_Passenger`, `e_Freight` and `Variation_GDP` read from sheet `Projections` of `A2_Extra_Inputs/A-Xtra_Projections.xlsx`. Checked in Guatemala: heavy freight 17.3646 Gtkm in 2018 times (1 + 1.6 times 3.2 / 100) gives 18.254, the compiled 2019 value. Guatemala private passenger demand goes from 85.4 Gpkm in 2018 to 327.1 in 2050.
- The values in that sheet: Guatemala GDP 3.2 percent to 2023 and 3.8 from 2024, e_Passenger 2.4 in 2019 and 2025 falling to 0.43 in 2050, e_Freight 1.6 to 1.8 falling to 0.12. Honduras, the Dominican Republic and the JAM_ENERGY file: GDP 3.87, -1.52, then 3.5 percent in every year, with elasticities such as 16.06 (2020) and 5.25 (2021) in Honduras falling to 0.30 in 2050. Costa Rica: GDP 4.551 (2022), 4.321 (2024), 3.443 (2025), then about 3.5; e_Passenger 0.726 and e_Freight 0.650 held, plus a column `e_Public`. Jamaica transport: GDP 8.19 (2021 and 2022), 1.92 (2024), then 2.1 to 2.4; elasticity 1 to 2025, then between 0.76 and 0.91. Ecuador: 3.5 and 1, driving no demand.
- `_GDP_Ref.xlsx` holds the same GDP series in every energy model (68,004 in 2018, 70,634, 69,561, then 3.5 percent a year; Guatemala 3.8 from 2024). It is no country's data and will be replaced.

### Firewood rows (PJ, as typed in A-O_Demand.xlsx)

| Country | Row | Base year | 2024 | 2035 | 2050 |
|---|---|---|---|---|---|
| Guatemala | E5RESFIR | 296.0 (2018) | 351.0 | 503.8 | 824.5 |
| Guatemala | E5COMFIR | 9.15 (2018) | 10.86 | 15.58 | 25.5 |
| Honduras | E5RESFIR | 57.88 (2018) | 47.6 | 56.68 | 71.92 |
| Honduras | E5INDFIR, E5COMFIR | 3.88, 3.36 (2018) | 3.19, 2.76 | 4.96, 3.99 | 9.07, 6.58 |
| Dominican Republic | E5RESFIR | 12.23 (2018) | 15.0 | 15.0 | 15.0 |
| Ecuador | E5RESFIR | 6.93 (2021) | 5.85 | 4.41 | 3.70 |
| Ecuador | E5INDFIR | 2.16 (2021) | 2.34 | 3.06 | 4.15 |
| Jamaica | E5RESFIR, E5COMFIR | 1.77, 1.28 (2021) | 2.16, 0.92 | 2.16, 0.92 | 2.16, 0.92 |
| Costa Rica | none above zero | | | | |

### Leads from the demand trace jobs (read by those jobs, not by the hub unless marked)

- Official GDP paths: Ecuador to 2030 (2.2 percent in 2030), Dominican Republic finance ministry to 2030 (5.0 percent from 2027), Jamaica Fiscal Policy Paper to fiscal year 2029/30 (3.3, 2.6, 1.0 percent in its last three years; fiscal years, not calendar years), Costa Rica BCCR to 2028 (3.6 percent), Honduras BCH to 2027 (3.0 to 4.0 percent, read by the hub on Programa Monetario 2026-2027 p.7), Guatemala observed years only. Guatemala's 3.8 percent is Banguat's forecast for 2019 alone (PEGT 2020-2034 p.28, read by the hub), so it is no path.
- Documents to try first: Honduras Marco Macrofiscal de Mediano Plazo 2027-2030 (sefin.gob.hn); for Guatemala a medium-term path from Banguat, the finance ministry (multi-year budget or medium-term fiscal framework) or SEGEPLAN.
- Electricity plans and their end years: Ecuador PME to 2032, Dominican PEN to 2036, Jamaica IRP 2018 to 2035, Costa Rica ICE PEG to 2040, Honduras ODS to 2040, Guatemala PEG to 2054.
- Household surveys for cooking fuel: ENCOVI and the 2018 census (Guatemala), EPHPM (Honduras), and the equivalent survey of each other statistics institute.
- Vehicle registries: SAT (Guatemala) and the registry or tax office that publishes the vehicle fleet in each other country.
- Each country's trace folder on `main`, `_LAC_HUB/demand_trace_<cc>_<stamp>/`, holds `sources.csv`, `gdp_basis.csv`, `history_check.csv`, `loss_basis.csv` and `manual_downloads.csv`. The documents those jobs downloaded are not on this computer: take the URLs from their `sources.csv` and download again what you need into your own `downloads/`. Cite the original URL, never a local path.
- Literature leads for the REG run, values as reported by a fetch tool and not yet read on the page: Balza and others, IDB Technical Note IDB-TN-2922 (April 2024, DOI 10.18235/0012883): long-run income elasticity of total final consumption per capita for Latin America and the Caribbean 0.910 (Table A3 p.34) and 0.961 (Table A4 p.35), total energy supply 0.935 (Table 2 p.16), electricity 1.084 (Table A5 p.36), other regions 0.663 (Table A3). Burke and Csereklyei, Energy Economics 58 (2016), with a sector split. Marques, Uhr and Uhr, International Journal of Energy Sector Management (2023), residential electricity 0.92. OLADE Clean Cooking Outlook (August 2025). Pachauri, Rao and Cameron, PLoS ONE (2018). The World Bank report of 2013 on biomass cooking in Central America.

## 4. Setup

- This job runs on a shared lab computer, not the one earlier briefs describe: there is no `C:\clw_machine`, no source archive and no MODELS_LAC_5 copy. Ignore any mention of them in files you read. Tools, each called by its full path because none is on PATH in Git Bash (`python` there is a Microsoft Store stub):
    - Python: Anaconda 3.11.7 at `C:\Users\lfv1\AppData\Local\anaconda3\python.exe`, with pandas 2.1.4 and openpyxl 3.0.10. Use it as it is and never install into it: other jobs rely on it. If you need a package it lacks (a PDF reader, for example), create your own virtual environment at `D:\clw_bd_venv_<cc>` from that Python and install there; pip reaches PyPI from this computer.
    - GitHub CLI: `D:\tools\gh\bin\gh.exe`, signed in as `luviga`; git uses it for credentials. Never sign out or change its settings.
    - Git: 2.49 on PATH.
  Check all three first and record the versions in REPORT. If the push or the pull request fails, do all the work and the commit anyway and record in GAPS that the push or the pull request is still to do. Run Python with `-I` for your own scripts. No solver and no Excel are needed: read workbooks with openpyxl, values only.
- The computer is shared and other jobs run on it. Never stop a process you did not start; count only your own processes against any limit. Read-only, never write or delete: `D:\dxsew_build` and everything under it, `D:\lvg`, every `D:\github\dss-eulp-coupling*` folder, `D:\tools`, the SMART-DS data, and the Anaconda folder.
- New clone: `git clone https://github.com/luviga/clewise-lac D:\clw_bd_<cc>`. Branch `job/drivers-<cc>` from `origin/main`. Start check: `git rev-parse HEAD^{tree}` gives `d278ea390bed7b8fb1335c60d7ae910bb51f18fc` (the six trace merges on `e05dc05`). If it gives `deb9b9ff484a92f274f6ed9eeccea0b2f9389d26`, the merges are not done yet: continue, and read the trace folders from the pull request heads (`git fetch origin pull/<n>/head`, #36 GUA, #35 ECU, #37 HON, #40 DR, #39 JAM, #38 CR). Any other tree: record the head in REPORT and GAPS, read `git log e05dc05..origin/main`, and continue.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `D:\clw_bd_<cc>\_LAC_HUB\bau_drivers_<cc>_<stamp>\`; copy this brief into it.
- Write only inside `D:\clw_bd_<cc>` and `D:\clw_bd_venv_<cc>`. Also read-only, never write: `D:\LAC` (where this brief sits), every other `D:\clw_*` folder (the other runs work there), anything under Dropbox and OneDrive.

## 5. Work

### 5A. Country runs: the transport triangle

Step A1. Inventory. For each vehicle class of the country's model (JAM: the classes of JAM_TRANSPORT, with the road rows of JAM_ENERGY beside them; ECU: no classes, see step A4): the fleet, the occupancy or load, the km a year, the base year; for each vehicle technology of the class, the fuel, the compiled fuel per km in the base year and in 2030 and 2050, and its base-year share of the class activity. Confirm by value that the base-year demand equals the sum of fleet times occupancy times km, and that activity times fuel per km gives the model's road fuel by fuel in the base year (Guatemala expects 36.1 PJ diesel and 75.2 PJ gasoline in 2018). Record the transport growth inputs of `A-Xtra_Projections.xlsx` as they are.

Step A2. Sources for each leg, class by class, national official first:

- Fleet: the vehicle registry or the statistics institute, vehicles in circulation by type and, where published, by fuel, for every year from the base year to the latest. Say how the registry's types map onto the model's classes, and whether the count is registered vehicles or vehicles in circulation.
- km per vehicle a year: a national survey, the technical inspection body, the transport ministry or a national inventory report that prints the value.
- Fuel per km: a national study, the national greenhouse gas inventory's transport chapter, or a national fuel economy label or baseline.
- Occupancy and load: a national mobility or origin and destination survey, the transport ministry.

For every leg and class write one row per candidate value in `transport_legs.csv`, with the value as printed, then the chosen value and the one-sentence reason by the four criteria. Where no national official source prints a leg, try the international official sources, and failing those class the leg "no source" and leave the choice to the REG table: do not fill it with a guess. Propose an ASSUMPTION sentence only where the REG run cannot help either (a value specific to the country).

Step A3. Bottom-up road fuel. For each year from the base year to the latest balance year, compute road fuel by fuel twice: with the model's own legs, and with the chosen sourced legs (classes with a missing leg keep the model value for that leg, flagged). Hold km and fuel per km at their source year where only one year is published, and say so. Set both beside the road transport fuel of the national balance, converted with the publisher's own factor, read on its page (the trace jobs read 5.810 GJ per BEP in Guatemala, Honduras and Ecuador and 41.84 GJ per toe in the Dominican Republic; Jamaica prints none and 6.0 GJ per BOE follows from its electricity rows; Costa Rica needs none). Report the differences by fuel and year. Never adjust a leg to close the difference. Say in which leg the difference most plausibly sits and why, with the numbers.

Step A4. ECU only. The model has no vehicle classes. Build the same legs table from the national registry's own vehicle types (fleet by type and fuel, km a year, fuel per km), compute the bottom-up road fuel for 2021 to the latest year, and set it beside `E5TROGSL`, `E5TRODSL`, `E5TROLPG`, `E5TROELE` and the balance.

### 5B. Country runs: growth parameters

Step B1. GDP. The observed real GDP growth of every year from the model's base year to the latest, from the central bank's national accounts. The official projection, year by year to its last year, from the central bank or the finance ministry: document, table, page, value as printed. Where the publisher prints a range or scenarios, the central case is the central value and the range goes to low and high; otherwise leave low and high empty. State the last official year and its rate: under rule 2 that rate is held to 2050. Jamaica: the official path is in fiscal years; give it as printed and give the calendar-year series of STATIN beside it, and say which one the transport demand should follow and why. Then list every file and sheet of the country's energy model (and JAM_TRANSPORT) that holds a GDP value or growth rate, what reads it, and the sourced series that replaces it.

Step B2. Population and households. The statistics institute's projection of total population by year to 2050 (or to its last year, with the last rate), and the number of households or persons per household by year where published.

Step B3. Electricity. The demand projection of the operator's or ministry's current plan: the document, the scenario the plan calls its base or reference case, the values by year to the plan's last year, whether they are sales, final consumption or generation, any split by sector, and the last year's rate. Where a plan prints low and high cases, they go to low and high.

Step B4. Firewood. From each household survey or census wave available since 2010: the share and the number of households whose main cooking fuel is wood (urban and rural where published), and the shares of the other main cooking fuels in the same table. From a national source where one exists: wood use per household a year (kg or energy, with the heating value used). Compute households cooking with wood times use per household for each survey year and set it beside the balance's residential firewood and the model row. Report the observed change in the wood share between waves and which fuel gained share (this answers whether households leaving wood move to LPG). Where no national source prints use per household, class it "no source" and leave it to the REG table.

Step B5. National transport elasticity. Only if a national transport or energy plan prints an elasticity of passenger or freight activity to GDP, record it as printed.

All values of 5B go into `parameters.csv`, one row per parameter and year or period.

### 5C. REG run: the parameters all six countries share

Step C1. Income elasticity of energy use per capita. Download and read every lead of section 3, and search for further estimates published since 2018 that cover Latin America and the Caribbean or countries at similar income (record the search strings and the results list in REPORT). For each estimate: document, table, page, value as printed, what it is the elasticity of (total final consumption, total supply, electricity, a sector), per capita or not, long run or short run, the sample (countries, years), the method in one line. Choose the central value for non-residential fuel demand and, where the literature supports one, for electricity, by the four criteria, with a low and a high value taken from the estimates read. State the exact formula under which the chosen value is meant to be applied (demand per capita against GDP per capita).

Step C2. Transport activity elasticities: passenger-km and tonne-km against GDP or GDP per capita. Same procedure. Set the chosen central, low and high values beside each model's typed values (section 3).

Step C3. Firewood use per household. Read the three leads and search for more. Record every printed value of wood use per household or per person cooking with wood (unit, country, year, moisture or heating value), what the document says about households that use wood beside another fuel, and what it projects for wood cooking to 2035 or later. Choose a central value per country where the document gives one for that country (Guatemala, Honduras first), else a regional one, with low and high.

Step C4. Shared vehicle values. Find the origin of the occupancy, load and distance values that repeat across the models (section 3), by searching for the exact numbers together (for example 4.6365 and 11.16). Then collect, from international official sources, the fallback values per vehicle class for occupancy, load, km a year and fuel per km in Latin America, each as printed. These serve the classes for which a country run finds no national source.

All values of 5C go into `parameters.csv` (country column `LAC` or the country a value is printed for) and the candidate lists into `candidates.csv`.

### 5D. Gates (every run)

1. `git status --short` shows only your job folder; no file outside it changed.
2. Every row of `parameters.csv` and `transport_legs.csv` has exactly one class: `national official`, `international official`, `literature` (only where section 2 allows it), `no source` or `not yet sourced`, and every chosen value has its one-sentence reason.
3. Every row with a source has `source_id`, page or table, and `value_as_printed`; every source_id is in `sources.csv` with a URL; every cited document is in `downloads/`. Count the cited values and the values whose page you opened: the two counts are equal.
4. No internal file, trace-job table, CLG documentation page or CLG repository is a source in any row (search `sources.csv` for those hosts and for `_LAC_HUB`).
5. Country runs: the two identities of step A1 hold, with the numbers written in REPORT; the bottom-up table has no leg changed to match a balance.
6. `git diff --check` clean on your commits.

### 5E. Pull request

- One commit: the job folder (tables, scripts, the three outputs, PROGRESS.md; `downloads/` stays ignored). Author luviga as the clone is configured; no attribution line, no generated-with line (check `git log -1 --format=%B`), no em dash.
- Push the branch and open one draft pull request titled "LAC_BAU_DRIVERS <Country or Regional>: transport legs and growth parameters traced, no model change", body taken from CHANGES with the counts by class at the top.

## 6. Outputs

In the job folder, plain English, no em dashes.

Tables:

- `parameters.csv`: country, sector, parameter, year or period, central, low, high, unit, class, source_id, page or table, value_as_printed, definition (what the value measures and its coverage), choice_reason, assumption_sentence.
- `transport_legs.csv` (country runs): model, class, technology or fuel, leg (fleet, km a year, fuel per km, occupancy or load, fuel split), year, model value, candidate value, unit, class, source_id, page or table, value_as_printed, chosen (yes or no), choice_reason, assumption_sentence.
- `transport_bottom_up.csv` (country runs): fuel, year, PJ with the model's legs, PJ with the chosen legs, PJ in the balance with its factor and source_id, the two differences in PJ and percent.
- `candidates.csv` (REG run): every estimate read, chosen or not.
- `sources.csv`: source_id, title, issuer, class of source, year, URL, download file name, pages or tables used.
- `manual_downloads.csv`: URL, title, what it would settle.

`REPORT_LAC_BAU_DRIVERS_<CC>_<stamp>.md`: pull request number; the parameter table in short (central values and their sources); country runs: the legs chosen per class, the classes with no source, the bottom-up road fuel beside the balance by fuel and year with the leg where the difference sits, the GDP path with its last year and the rate held after, the population and electricity paths, the firewood table and the answer on LPG; REG run: the chosen elasticities and firewood use with their ranges, the origin of the shared vehicle values; gates with counts.

`GAPS_LAC_BAU_DRIVERS_<CC>_<stamp>.md`: every choice and its reason; documents that could not be opened; values classed "no source" or "not yet sourced"; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_BAU_DRIVERS_<CC>_<stamp>.md`: the files of the job folder, one line each.
