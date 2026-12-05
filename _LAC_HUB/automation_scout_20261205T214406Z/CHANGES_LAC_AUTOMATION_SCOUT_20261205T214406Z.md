# CHANGES LAC_AUTOMATION_SCOUT (stamp 20261205T214406Z)

Published evidence on robotics and automation, sized against the BAU values of the six energy models. The job is read-only for the models: every file is new and sits in `_LAC_HUB/automation_scout_20261205T214406Z/`. Downloads stay out of git.

## Outputs

- `REPORT_LAC_AUTOMATION_SCOUT_20261205T214406Z.md`: pending and blocked items, search counts, one section per channel with values, locators, sizes and class, the NDC and LTS term hits, the per-country answer on whether demand forecasts count data centre or automation load, and the gate results.
- `GAPS_LAC_AUTOMATION_SCOUT_20261205T214406Z.md`: judgement calls, every transfer, documents for Luis to download by hand, known-limitation candidates in the models, what was left unchecked, and incidents.
- `verdict.md`: one page per channel. It gives evidence counts by read level and method, the size in 2035 and 2050 as a percentage of the BAU lever, the class, a ranking by size in 2050, and the channels below 1 percent.
- `proposed_stress_case.csv`: eleven rows in the column form of the Stage 4 case table, plus class and note. Six rows are class A (data centre load, humanoid robot load, passenger demand, car and truck energy per km, car price), two class B (separate data centre load shape, shared automated taxi) and three class C (industrial robots, power technology costs, service costs). It writes no model value.
- `sizing.csv`: 176 rows by country, channel, year and level. Each row holds the quantity in the model's unit, the BAU lever value, the percentage, the formula in words, every constant as a reference to `evidence.csv` or `model_levers.csv`, and the ASSUMPTION sentences.
- `model_levers.csv`: 310 rows from `B1_Output_Params/BAU` of the seven energy-chain models. They cover electricity demand rows and totals, transport service demand and its units, occupancy and distance per vehicle from the A-O_Demand workbooks, energy use per vehicle-km, the solar, wind and battery costs, and road vehicle costs by group.
- `evidence.csv`: 202 quantified effects, each with source id, page, table or figure, channel, low, central and high as printed, unit, geography, years, scenario, base, method, peer review and read level.
- `sources.csv` and `sources_pending.csv`: 101 sources with URL or DOI, date, SHA-256, file and pages; 21 documents not fetched, with every URL tried.
- `spot_checks.csv`: 15 values reopened across the eight channels, all confirmed in the first round.
- `ndc_lts_term_hits.csv`: term search of the 25 NDC and LTS documents, 60 rows, with the passage in plain words and whether it carries a number.
- `searches.csv`, `search_log.csv`, `screening.csv` and `screening_overrides.csv`: the OpenAlex searches, their counts, and the rule and manual screening decisions. These files hold titles only, no abstracts.
- `PROGRESS.md` and the brief copy.

## Scripts (`scripts/`)

- `make_searches.py`, `screen.py`, `manual_keep.py`: the searches and the screening.
- `archive_index.py`, `ndc_fetch.py`, `ndc_terms.py`, `ndc_terms_describe.py`: the NDC and LTS term search.
- `fetch_lit.py`, `fetch_lit2.py`, `lit_to_staging.py`: literature downloads and conversion of extracted rows to the staging tables.
- `build_sources.py`, `build_evidence.py`: assemble `sources.csv` and `evidence.csv` from the staging tables and compute the SHA-256 and page counts.
- `check_values.py`, `evidence_items.py`, `spot_context.py`: confirm that each printed value sits on its cited page, and show the text around it for the spot check.
- `model_levers.py`: reads the BAU levers, read-only.
- `sizing.py`: writes `sizing.csv`. `check_sizing.py` recomputes every row from `evidence.csv` and `model_levers.csv` and fails on a difference above 0.1 percent.
- `gates.py`: gates 2, 3, 4 and 6.
