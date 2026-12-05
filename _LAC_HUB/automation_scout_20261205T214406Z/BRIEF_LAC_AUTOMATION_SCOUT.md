# BRIEF LAC_AUTOMATION_SCOUT: published evidence on robotics and automation, sized against the six energy models

Repository: https://github.com/luviga/clewise-lac, `main` at `e507e0d`. Draft pull request #30 (branch `job/stage4-inputs`, head `71082ee`) is open and under review by the hub. This job reads one table from it and shares no file with it.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, try it at least three different ways, record the block, finish every step you still can, and write the three output files anyway. Never mark a pull request ready, never merge, never force-push and never rebase. Estimate: 3 to 6 hours, most of it reading reports and papers. Keep `PROGRESS.md` in your job folder current after every step, so a restart of this brief resumes from the first step not done.

This job is read-only for the models. It changes no workbook, no compiled file, no script, no stage output and no table outside its own job folder. It runs no model.

## 1. Goal

Luis asked on 1 December 2026 whether robotics and automation can enter the models: new demands, new costs, and their effect on the energy balance and on total cost. Nothing is decided. This job finds out what is published with numbers, and how large those numbers are next to the values the energy models hold, so that the decision rests on evidence.

Two earlier decisions frame the job. BAU, NDC and LTS hold only what the countries' documents publish, so nothing from this job enters those three scenarios. The candidate form is one more Stage 4 stress case beside fuel prices high, fuel prices low and the dry hydro year. The job delivers the evidence, its size in model units per country, and a proposal written in the column form of the Stage 4 case table. It proposes and writes no model value.

## 2. Rules

- A source is an external document that you downloaded and opened: an http(s) URL or DOI, title, publisher, date, retrieval date, the saved file and its SHA-256. Every value you report carries its source id and a page, table or figure. Never write a value from memory or from a search result snippet.
- Leads are different from sources. News articles, blogs, vendor pages, market research summaries, the web leads in section 3 and every CLG document (Read the Docs sites, CLG GitHub models, CLG reports) only tell you where to look. A value enters the evidence table from the report, dataset or paper itself. Where the full report is paid, the publishing body's own press release or free summary may supply a value; mark that row `press release` in `read_level`.
- A paper read only through its abstract may supply a value that the abstract prints; mark it `abstract`. Paid papers and reports worth reading in full go to `sources_pending.csv` with every URL tried, for Luis to download by hand.
- Any constant with no external source is labelled ASSUMPTION, in one to three present-tense sentences that state the value with its unit and coverage, the reason, a comparison with a public document where one exists (cited in the source column), and a range. An ASSUMPTION sentence never mentions jobs, agents, files, searches or what could not be found.
- A figure for the world, a region or another country applied to one of the six countries is an ASSUMPTION of transfer. Say what was transferred and on which basis.
- Quote at most one short phrase per document, under 15 words, and only where the wording matters. Describe everything else in your own words. Store no abstract and no full text in tracked files.
- Hydrogen is out of the models. Skip evidence that concerns hydrogen only.
- Write in plain English with no em dashes. Commit messages and the pull request description carry no `Co-Authored-By` line and no "Generated with" line of any kind; check `git log -1 --format=%B` after each commit and amend if one appears. The tables and notes you write name pull requests by number and hold no commit hashes and no machine paths.

Scope is frozen. Do only what section 5 lists. Anything else you notice goes to GAPS under "Known-limitation candidates", with where it is, the values, and one sentence on what it is. Do not fix it.

## 3. Facts checked by values (hub, 1 December 2026, `main` at `e507e0d`)

The seven energy-chain models and their folders:

| Model | Folder |
| --- | --- |
| CR_ENERGY | `CostaRica/CR_ENERGY/t1_confection` |
| RD_ENERGY | `DominicanRepublic/RD_ENERGY` |
| ECU_Energy | `Ecuador/ECU_Energy` |
| GUA_ENERGY | `Guatemala/GUA_ENERGY` |
| HON_ENERGY | `Honduras/HON_ENERGY` |
| JAM_ENERGY | `Jamaica/JAM_ENERGY` |
| JAM_TRANSPORT | `Jamaica/JAM_TRANSPORT` |

Each holds `B1_Output_Params/BAU`, `NDC` and `LTS`, one CSV per parameter, with the columns `PARAMETER, Scenario, REGION, TECHNOLOGY, FUEL, EMISSION, MODE_OF_OPERATION, YEAR, TIMESLICE, SEASON, DAYTYPE, DAILYTIMEBRACKET, STORAGE, Value`. These are the values the models receive.

Electricity demand in BAU, from `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv`, demand codes ending in `ELE`, values for 2024 and 2050 in the models' energy unit (PJ; confirm the unit in step C):

| Model | Industry | Commercial | Residential | Other electricity rows | Total 2024 | Total 2050 |
| --- | --- | --- | --- | --- | --- | --- |
| CR_ENERGY | `E5INDELE` 12.09, 21.46 | `E5COMELE` 12.87, 22.85 | `E5RESELE` 16.43, 29.17 | `E5EXPELE` 3.04, 3.88 | 44.43 | 77.36 |
| RD_ENERGY | `E5INDELE` 35.78, 85.76 | `E5COMELE` 17.72, 42.49 | `E5RESELE` 29.70, 71.20 | none above zero | 83.20 | 199.45 |
| ECU_Energy | `E5INDELE` 44.59, 78.92 | `E5COMELE` 29.50, 50.43 | `E5RESELE` 31.53, 38.28 | `E5CONELE` 3.02, 5.65; `E5TROELE` 0.23, 0.33 | 108.87 | 173.61 |
| GUA_ENERGY | `E5INDELE` 18.57, 50.31 | `E5COMELE` 12.62, 40.48 | `E5RESELE` 16.88, 35.59 | none above zero | 48.07 | 126.38 |
| HON_ENERGY | `E5INDELE` 10.27, 23.26 | `E5COMELE` 8.68, 19.68 | `E5RESELE` 12.21, 27.67 | `E5EXPELE` 0.05, 0.02 | 31.21 | 70.64 |
| JAM_ENERGY | `E5INDBAXELE` 1.39, 2.56; `E5INDOTMELE` 0.93, 1.48; `E5INDCEMELE` 0.19, 0.19 | `E5COMELE` 5.34, 6.52 | `E5RESELE` 4.24, 5.18 | `E5CONELE` 0.07, 0.12; `E5TROELE` 0.00, 0.39 | 12.15 | 16.44 |

Model years start in 2018 (RD_ENERGY, GUA_ENERGY, HON_ENERGY) or 2021 (CR_ENERGY, ECU_Energy, JAM_ENERGY) and end in 2050; JAM_ENERGY runs to 2055.

No model holds a demand row for data centres, robots or digital services. The demand codes (33 to 92 per energy model) show none; any such load sits inside the industry and commercial rows above.

Transport demand rows (values and units for you to read in step C):

- CR_ENERGY: `DEMTRNPASPRI`, `DEMTRNPASPUB`, `DEMTRNFREHEA`, `DEMTRNFRELIG`.
- RD_ENERGY, GUA_ENERGY, HON_ENERGY: `E6TDPASPRI`, `E6TDPASPUB`, `E6TDFREHEA`, `E6TDFRELIG` (RD_ENERGY also `E6TDPASTUR`).
- ECU_Energy: only `E6TDFREHEA` as a transport service demand; road transport enters as fuel demands (`E5TROGSL`, `E5TRODSL`, `E5TROELE` and others).
- JAM_ENERGY holds no transport service demand. JAM_TRANSPORT holds `E6TDPASPRI`, `E6TDPASPUB`, `E6TDFREHEA`, `E6TDFRELIG`, `E6TDFREMAM`, `E6TDPASAVI`, `E6TDPASMAR`.

The Stage 4 case table, at the head of pull request #30 (`config/scenarios/stage4_cases.csv`, not merged, not yet reviewed): columns `case, changes, parameter, applies_to, value_table, source_ids, description`; three rows, `fuel_high` and `fuel_low` (VariableCost, value table `inputs/scenarios/fuel_prices_cases.csv`) and `dry_hydro` (CapacityFactor, value table `inputs/scenarios/dry_hydro_factors.csv`). A stress case changes only its own parameters, applies after the history end year 2024, and leaves history identical across cases.

The published NDC and LTS targets already extracted: the six `targets_<country>.csv` tables of the merged job folder `_LAC_HUB/ndc_scout_20261121T204620Z/` (549 target rows) hold no target on robots, automation, autonomous vehicles, data centres or artificial intelligence. That folder's `sources.csv` lists 46 documents with URL and SHA-256, of which 19 are of kind NDC, 4 LTS and 2 LTS-national-not-submitted.

Leads from web search results (hub, 1 December 2026). The hub read search results only. Open each document and confirm before you use it:

- IEA, Energy and AI (2025): https://www.iea.org/reports/energy-and-ai. Global and regional data centre electricity outlook to 2030 and 2035.
- IEA, Key Questions on Energy and AI (2026): https://www.iea.org/reports/key-questions-on-energy-and-ai. Updated outlook.
- OLACDE (formerly OLADE), monthly bulletin of March 2025: https://www.olade.org/wp-content/uploads/2025/04/ING-BOLETIN-MARZO-2025.pdf. A projection of the share of artificial intelligence in the electricity consumption of Latin America and the Caribbean in 2035, with a count of data centres in the region. Find the technical document behind it and read how the figure is built. OLACDE also publishes a regional Energy Outlook 2025.
- IDB, Capturing the Data Center Opportunity in Latin America and the Caribbean (October 2025): https://publications.iadb.org/publications/english/document/Capturing-the-Data-Center-Opportunity-in-Latin-America-and-the-Caribbean.pdf.
- UNDP, Data in the Clouds, Centers on the Ground (data centre counts by country in the region): https://www.undp.org/latin-america/blog/data-clouds-centers-ground-role-data-centers-lacs-digital-future.
- International Federation of Robotics, World Robotics 2026 (paid report; free contents and press releases at https://ifr.org/ifr-press-releases/news): robot stock, installations and robot density. Whether it prints figures for any of the six countries is unknown.
- Wadud, MacKenzie and Leiby (2016), vehicle automation and travel, energy and carbon, Transportation Research Part A: https://eprints.whiterose.ac.uk/id/eprint/92861/.
- Taiebat and others (2018), review of energy and environmental implications of connected and automated vehicles: https://arxiv.org/abs/1901.10581.
- Brown and Dodder (2019), automated vehicles in the MARKAL model of the United States energy system: https://pmc.ncbi.nlm.nih.gov/articles/PMC6961821/.
- EIA, Annual Energy Outlook 2018, Autonomous Vehicles: Uncertainties and Energy Implications: https://www.eia.gov/outlooks/aeo/av.php. EIA (2017), Study of the Potential Energy Consumption Impacts of Connected and Automated Vehicles: https://www.eia.gov/analysis/studies/transportation/automated/pdf/automated_vehicles.pdf.

## 4. Setup

- Windows, Git Bash. Create a virtual environment with python.org Python (`py -m venv /c/clw_auto_venv`), install `pypdf`, `pdfplumber`, `pandas` and `openpyxl` in it, and run your own scripts with its interpreter and `-I`. Open workbooks read-only.
- New clone: `git clone --filter=blob:none https://github.com/luviga/clewise-lac /c/clw_auto`. Branch `job/automation-scout` from `origin/main`. Record the commit it starts from; if it is no longer `e507e0d`, go on and say so in REPORT (section 3 was checked at `e507e0d`).
- The Stage 4 table: `git fetch origin pull/30/head`, then read `config/scenarios/stage4_cases.csv` with `git show FETCH_HEAD:config/scenarios/stage4_cases.csv`. That ref exists whether or not pull request #30 has been merged. If the file is on `origin/main` by then, read it there.
- Take one UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder: `/c/clw_auto/_LAC_HUB/automation_scout_<stamp>/`. Copy this brief into it. Downloads go to its `downloads/` subfolder, which the repository's ignore rules keep out of git, as they do every PDF and HTML file under `_LAC_HUB`.
- Temporary folder `/c/clw_auto_tmp` for the search script and anything else that must stay out of git.
- Literature search script: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5\_LAC_HUB\openalex_search.py` (standard library only). Copy it to `/c/clw_auto_tmp/` and run it from there; do not commit it. It reads the key from the environment variable `OPENALEX_API_KEY` and sends it in a header. Never print the key and never write it to a URL, a file, a log or a report. If the variable or the script is missing, record it in GAPS and do step A1 with web searches on the same terms.
- Earlier downloads, read-only, reuse by SHA-256 where they are the same document: `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- Background tasks: at most two at a time. Check every value a background task reports against its file before it enters a table.
- Write scripts and text with the file tool. Never use shell heredocs. Your scripts go in the job folder's `scripts\`.
- Commit and push the job folder as work in progress after each step of section 5.
- Write only inside `/c/clw_auto`, `/c/clw_auto_tmp` and `/c/clw_auto_venv`. Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5`, `LAC_sources_archive`, `C:\clw_machine`, `C:\clw_stage4`, `C:\clw_stage4_tmp`, every other `C:\clw_*` folder, anything under Dropbox and OneDrive.

## 5. Work

The evidence is sorted into eight channels. Use these ids everywhere:

| Id | Channel | What to look for |
| --- | --- | --- |
| D1 | Robots and automated production in industry and logistics | electricity use per robot or per automated plant or warehouse; the measured effect of robot adoption on energy or electricity intensity; projections of robot stock |
| D2 | Service and humanoid robots outside factories | electricity use per unit; stock projections; any national or global demand estimate |
| D3 | Data centres and the computing that automation runs on | electricity demand outlooks for the world, the region and the six countries; announced capacity in MW; load factor |
| T1 | Automated passenger vehicles | change in travel demand, occupancy, empty running, energy use per kilometre and fleet size |
| T2 | Automated freight | change in energy use per tonne-kilometre, in freight demand and in cost; platooning |
| C1 | Costs of power technologies | change in capital or operation and maintenance cost of solar, wind and batteries through automated manufacturing, robotic installation, cleaning or inspection |
| C2 | Costs of vehicles and transport service | price added by automation hardware; cost per kilometre of automated taxi or freight service |
| P1 | Precedents | how an energy system model or a national or agency outlook represented any channel above: the model, the parameter changed and by how much |

### Step A. Search

A1. Literature through OpenAlex. Write `searches.csv` with Python's `csv` module from the table below (columns `search_id, title, title_abstract, anywhere, from_year, to_year, extra_filter, note`; `anywhere` and `extra_filter` empty, `from_year` 2015, `to_year` 2027, the channel in `note`). Run `count` first. A search with 0 hits is loosened once by dropping its last `AND` group in `title_abstract`; a search above 1,000 hits is tightened once by adding `AND (scenario OR projection)` to `title_abstract`. Keep both versions in the file with ids such as `S03` and `S03b`. A search still at 0 or above 1,000 after one change is logged and skipped. Then run `search` with `--max 1000` into `downloads/openalex/`. Copy `search_log.csv` from there into the job folder and commit it with `searches.csv`; the result files, which hold abstracts, stay in `downloads/`.

| search_id | title | title_abstract | channel |
| --- | --- | --- | --- |
| S01 | `(robot OR robots OR robotics OR automation)` | `("electricity demand" OR "energy demand" OR "electricity consumption") AND (national OR economy OR "energy system" OR scenario)` | D1 |
| S02 | `("industrial robot" OR "industrial robots")` | `("energy consumption" OR "electricity consumption") AND (factory OR plant OR manufacturing)` | D1 |
| S03 | `(automation OR robotization OR robotisation OR "robot adoption")` | `("energy intensity" OR "energy efficiency" OR "energy consumption") AND (firm OR industry OR country)` | D1 |
| S04 | `(warehouse OR logistics) AND (automation OR automated OR robot OR robots)` | `("energy consumption" OR electricity)` | D1 |
| S05 | `(humanoid OR "service robot" OR "service robots")` | `("energy consumption" OR "electricity demand" OR "power consumption")` | D2 |
| S06 | `("data centre" OR "data center" OR "data centres" OR "data centers" OR "artificial intelligence")` | `("electricity demand" OR "electricity consumption") AND (projection OR scenario OR forecast)` | D3 |
| S07 | `("data centre" OR "data center" OR "data centres" OR "data centers")` | `("Latin America" OR Caribbean OR "Costa Rica" OR "Dominican Republic" OR Ecuador OR Guatemala OR Honduras OR Jamaica)` | D3 |
| S08 | `("automated vehicles" OR "autonomous vehicles" OR "self-driving" OR "vehicle automation" OR driverless)` | `("energy demand" OR "energy consumption" OR "travel demand") AND (scenario OR review)` | T1 |
| S09 | `("shared autonomous" OR robotaxi OR robotaxis OR "automated taxi")` | `("fleet size" OR occupancy OR "empty" OR "cost per")` | T1, C2 |
| S10 | `("autonomous trucks" OR "automated trucks" OR "truck platooning" OR "automated freight")` | `(energy OR "fuel consumption") AND (scenario OR cost)` | T2, C2 |
| S11 | `(solar OR photovoltaic)` | `(robot OR robotic OR "automated installation" OR "automated construction") AND (cost OR LCOE OR "operation and maintenance")` | C1 |
| S12 | `(battery OR batteries OR "wind turbine" OR "electric vehicle")` | `(automation OR robot OR robotic) AND manufacturing AND ("cost reduction" OR "learning rate" OR "learning curve")` | C1, C2 |
| S13 | `("automated vehicles" OR "autonomous vehicles" OR automation OR robots OR "data centres" OR "data centers")` | `("energy system model" OR TIMES OR MARKAL OR OSeMOSYS OR MESSAGE OR "capacity expansion" OR "integrated assessment")` | P1 |
| S14 | `(digitalisation OR digitalization OR automation)` | `("developing countries" OR "Latin America" OR "Global South") AND ("energy demand" OR "electricity demand")` | D1, D3 |

Screen each search in the order returned, the first 300 records at most: title first, then abstract. Keep a record when it reports a number for a channel or reviews studies that do. Write `screening.csv` (search ids, OpenAlex id, DOI, title, year, kept or dropped, channel, one-phrase reason). Follow the reference lists of the three most useful reviews per channel one level deep.

A2. Agency and industry reports, which OpenAlex covers thinly. Search the sites of IEA, IRENA, OLACDE, IDB, ECLAC, the World Bank, UNDP, the International Transport Forum, the International Federation of Robotics, ITU, NREL, Lawrence Berkeley National Laboratory and EIA for each channel. Start from the leads in section 3.

A3. The six countries. For each country, at most six documents: the newest power expansion plan or official demand forecast (does it name data centres, digital loads, automation or automated vehicles, and with what number); a national artificial intelligence or digital strategy that prints an energy or data centre figure; official or operator figures on data centre capacity in MW; official statistics on robots or automation in manufacturing and free zones. Search in Spanish for the five Spanish-speaking countries.

A4. The NDC and LTS documents. For every document of kind NDC, LTS and LTS-national-not-submitted in the `sources.csv` of `_LAC_HUB/ndc_scout_20261121T204620Z/` (25 documents): take the file from `LAC_sources_archive` when its SHA-256 matches, download it again from its URL otherwise, and search its text for robot, automation, autonomous or automated vehicle, data centre, artificial intelligence and digitalisation, in English and Spanish. Write `ndc_lts_term_hits.csv`: document id, page, term, what the passage says in your own words (at most 25 words), and whether it carries a number.

A5. Download every kept document into `downloads/` and write `sources.csv` (id, channel, country or region, kind, URL or DOI, title, publisher, date, accessed, SHA-256, file, pages, language, read_level) and `sources_pending.csv`.

### Step B. Evidence

B1. Write `evidence.csv`, one row per quantified effect: source id; page, table or figure; channel; quantity in plain words; low, central and high value as printed (leave low and high empty when the source gives one figure); unit; geography; base year; target year; the source's scenario name; what the value is relative to (a baseline, a year, a vehicle without automation); method (`measured`, `modelled`, `expert judgement`, `vendor claim`); peer reviewed or not; `read_level` (`full text`, `abstract`, `press release`).

B2. Where sources disagree in direction, keep every row. Do not average and do not choose.

B3. Spot check: reopen 15 values chosen across channels and confirm value, unit, year and locator. Write `spot_checks.csv`. Fix every error the check finds, then check 15 more, until 15 of 15 are confirmed.

### Step C. What the models hold (read-only)

C1. Write `model_levers.csv` from `B1_Output_Params/BAU` of the seven models, one row per model, channel and model row that the channel would move: parameter, technology or fuel, unit, the BAU value in 2024, 2030, 2035 and 2050, and the file. Cover at least:

- D1, D2, D3: the electricity demand rows of section 3 (confirm the values and the unit);
- T1, T2: the transport service demand rows and their unit; for the private passenger and the freight groups, where occupancy, annual distance per vehicle and energy use per unit of service enter (parameter and row, or the workbook, sheet and row under `A1_Outputs` or `A2_Extra_Inputs` when it is not a compiled parameter);
- C1: `CapitalCost` and `FixedCost` of the solar, wind and battery storage technologies (list the technology names you counted);
- C2: `CapitalCost` and `FixedCost` of the road vehicle technologies, by group.

Where a model has no row for a channel, write one line with `none` and say what is missing (for example, ECU_Energy has no passenger service demand).

C2. For each country, note whether the demand forecast behind the model's electricity demand already counts data centre or automation load, from the country documents of step A3: `yes`, `no` or `unknown`, with the source id. A load already inside BAU must not be added a second time.

### Step D. Size in model units

D1. Write `sizing.csv`: one row per country, channel, year (2030, 2035, 2050) and level (low, central, high) for every channel where `evidence.csv` supports a number. Columns: the quantity in the model's unit; the BAU value of the lever from `model_levers.csv`; the quantity as a percentage of that BAU value; the formula in words with every constant; the source ids; the ASSUMPTION sentence for every constant and every transfer that has no source. Use 1 TWh = 3.6 PJ. A level is filled only when a source prints it; invent no range.

D2. Write `scripts/check_sizing.py`, which recomputes every row of `sizing.csv` from `evidence.csv` and `model_levers.csv` and fails on a difference above 0.1 percent.

### Step E. Proposal and verdict

E1. Write `proposed_stress_case.csv` with the columns of the Stage 4 case table plus `class` and `note`, one row per parameter an automation case would change. Classes: `A` a sourced range exists and it moves a row the models already hold; `B` a sourced range exists and the models need a new row or structure (say which); `C` no quantified, sourced range, or no way to represent it. Propose only what `evidence.csv` supports.

E2. Write `verdict.md`, one page: per channel, the number of evidence rows by `read_level` and method; whether a sourced range exists; the size from `sizing.csv` in 2035 and 2050 as a percentage of the BAU lever, lowest and highest across the six countries; the class. Then rank the channels by size in 2050, and list separately the channels whose central value stays under 1 percent of the BAU lever in 2050 in every country. The 1 percent line only orders the report. State facts and sizes, and leave the choice of whether a case enters the models to Luis.

### Step F. Gates

1. `git diff --name-only origin/main...HEAD` lists only files under the job folder, and `git status --short` shows nothing outside it.
2. Every row of `evidence.csv`, `sizing.csv` and `proposed_stress_case.csv` has source ids that exist in `sources.csv`, and every evidence row has a page, table or figure.
3. Every source file exists with a matching SHA-256.
4. The spot check of B3 ends with 15 of 15 confirmed.
5. `scripts/check_sizing.py` passes.
6. No tracked file holds an abstract, a full text, the search script or the API key; no file you wrote holds an em dash; every ASSUMPTION sentence reread against the rule of section 2.

### Step G. Pull request

Commit the job folder, push `job/automation-scout`, and open one draft pull request titled "LAC_AUTOMATION_SCOUT: published evidence on robotics and automation against the energy models", body taken from CHANGES.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_AUTOMATION_SCOUT_<stamp>.md`: failed, blocked or pending items first; the commit the job started from; search counts per search and the number of records kept; one section per channel (what is published, the main values with source and locator, where sources disagree, the size per country in 2035 and 2050, the class); the term hits in the NDC and LTS documents; the per-country answer of step C2; gate results; the pull request number.

`GAPS_LAC_AUTOMATION_SCOUT_<stamp>.md`: every judgement call and its reason; every ASSUMPTION of transfer; documents not fetched and the files Luis must download by hand; "Known-limitation candidates"; what was left unchecked; incidents.

`CHANGES_LAC_AUTOMATION_SCOUT_<stamp>.md`: the files of the job folder, two or three lines each.

End your session with a final message that states the pull request number, the number of sources and evidence rows per channel, the class of each channel, the three largest sizes in 2050 with their countries, and the number of files left for Luis to download.
