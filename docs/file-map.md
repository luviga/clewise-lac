# File map

Each folder and key file of the repository, what it holds and what reads it. The folders of the stage outputs, the
results and the area of the country folders come from `config/execution/paths.csv`; model paths in the tables are
relative to the area folder `areas/`.

## Top level

| Path | What it holds | Read by |
|---|---|---|
| `README.md` | The front page. | People. |
| `run.py` | The one command: compile, sector models, Stages 0 to 4, result tables, checks; also `test` and `check`. | People. |
| `lac_tables.py` | The table reader of the pipeline. It stays at the root: every B1 runner finds the root by this file. | Every stage script, A2 compiler, B1 runner and `run.py`. |
| `.gitignore`, `.gitattributes` | Ignore rules (among them `workspace/`, `Executables/` and `config/execution/machine.local.json`) and the line-ending rule. | Git. |
| `areas/` | The six country folders. See the table below. | Every step of `run.py`. |
| `clewise/` | The Python package. See the table below. | `run.py` and the tests. |
| `config/` | Configuration tables. See the table below. | The pipeline and the check suite. |
| `inputs/` | Model inputs the stages read. See the table below. | The stages. |
| `results/` | The paper tables of the last full run (listed in `config/results/paper_tables.csv`), `results/stages/`, `results/checks/<point>/` and `results/run_record.csv`. | The papers; the check suite reads `results/scenario_difference_register.csv` and `results/results_summary.csv`. |
| `docs/` | `PIPELINE_WORKFLOW.md`, `FEASIBILITY_PROTOCOL.md`, `AO_COST_REPAIR_WORKFLOW.md`, `HANDOFF_STAGE4.md`, `Jamaica_PlannedCapacity_Assessment.md` and this map. | People. |
| `tests/` | Every test file and the small model of `tests/solve/`. | `py -I run.py test`; the stage tests also run inside `run.py`. |
| `tools/` | Scripts the command does not run: cost audit and repair, cleanup, compare, folder analysis and scan scripts. `tools/legacy/` holds their old outputs and reports. | People, by hand. |
| `workspace/` | Generated files of a run outside the model folders: logs, timings, solver logs, the copy of the compiled files. Git ignores it. | `run.py` writes here. |
| `_LAC_HUB/` | The job records (briefs, reports, job tables and scripts). | People. The command reads nothing here. |

## clewise

| Path | What it holds | Read by |
|---|---|---|
| `clewise/__init__.py` | Puts the root and the folders `pipeline/`, `results/` and `workbooks/` on the import path, so the modules import each other by their plain names. | Every module of the package. |
| `clewise/pipeline/stage0_*.py`, `stage1_share_analyzer_v16.py`, `stage2_apply_v2.py`, `stage3_*.py` | Stages 0 to 3. | `run.py`. |
| `clewise/pipeline/stage4_apply.py`, `stage4_run.py` | Stage 4 inputs (OPT, LTSOPT, stress cases, base check), the scenario difference register, the Stage 4 tables of `results/`, and the Stage 4 solves (`stage4_run.py` records a failed solve as FAILED and exits 1 when any solve is not OPTIMAL). | `run.py`. |
| `clewise/pipeline/scenario_rules.py`, `normal_hydrology.py`, `renewable_targets.py` | The scenario rules on the compiled files, the normal hydrology rules (rule A, rule K) with their tables, the renewable target curves. | The stages and `run.py`. |
| `clewise/pipeline/solve.py` | One solve with the solver of `config/execution/solver.csv`; it deletes an earlier output and conflict file first and exits 1 unless this solve wrote an OPTIMAL output. | `run.py`, `stage4_run.py`, the batch files. |
| `clewise/pipeline/stage0_run_all.bat`, `.sh`, `stage3_run_all.bat` | The Stage 0 and Stage 3 solves by hand (`run.py` solves them itself). `stage0_run.py` writes the Stage 0 files again with the same text. | People. |
| `clewise/pipeline/glpsol_wrap.py`, `pandas_compat.py` | The glpsol wrapper that records each solve of the B1 runners and model scripts (after it deletes an earlier output), and the pandas 1.x methods for the A2 compiler that needs them (`a2_pandas_compat` of the country table). | `run.py`. |
| `clewise/results/results_tables.py` | The result tables of the energy-chain models. | `run.py`. |
| `clewise/results/sector_tables.py` | Sector emissions, the sector rows of `results_runs.csv` and the published totals comparison (each total beside the model quantity of its kind). | `run.py`. |
| `clewise/results/reproduction.py`, `run_record.py` | The comparison of `results/` with a reference run, and `results/run_record.csv`. | `run.py`. |
| `clewise/gates/` | The check suite (`python -I clewise/gates --point ...`, or `py -I run.py check`) and `models_table.py`, which builds `config/gates/models.csv`. | `run.py` and the tests. |
| `clewise/workbooks/ao_safe_save.py`, `ao_cost_repair_manager.py` | Safe save of the A-O workbooks through Excel, and the A-O cost repair (`docs/AO_COST_REPAIR_WORKFLOW.md`). | Their tests; people. |

## config

| Path | What it holds | Read by |
|---|---|---|
| `config/preparation/Config_country_codes.yaml` | The six countries of the energy models: folders, scripts, A2 mode, pandas compatibility. | `lac_tables.py`, `run.py`. |
| `config/compilation/Config_MOMF_T1_A.yaml`, `config/execution/Config_MOMF_T1_AB.yaml` | Numbers of the A2 compilers and the B1 runners. | `lac_tables.py`. |
| `config/execution/paths.csv` | The folders of the repository. | `lac_tables.py`, the check suite, `run.py`. |
| `config/execution/solver.csv` | The solver and its settings. | `solve.py`, `run_record.py`. |
| `config/execution/run_settings.csv` | Solves at the same time, check jobs, pruning limits (no hash seed: the compilers sort the lists they build from sets). | `run.py`. |
| `config/execution/model_scripts.csv` | The script steps of each model of kind `scripts` (scripts, order, arguments) and the data file and model file of its solving step. | `run.py`, `models_table.py`, `sector_tables.py`. |
| `config/execution/machine.example.json` | The keys of the untracked `machine.local.json`. | People. |
| `config/scenarios/scenario_catalogue.csv`, `stage4_cases.csv`, `opt_limit_classes.csv`, `technology_types.csv`, `fuel_types.csv`, `emission_labels.csv` | Scenarios, cases, rule classes and the name groups of technologies, fuels and emissions. | The stages and the check suite. |
| `config/scenarios/rules/` | The stage controller and the rule tables (build rates, routes, start year exceptions). | The stages. |
| `config/scenarios/scenario_differences.csv` | The policy measures of the compiled inputs, with their sources, as rows of the scenario difference register. | `stage4_apply.py register`. |
| `config/scenarios/register_measures.csv` | The measure sentences of the register rows the rules of a run write. | `stage4_apply.py register`. |
| `config/gates/` | The tables of the check suite: checks, thresholds, models, process words and the other check tables. In `models.csv`, column `checks` gives the reason a model is left out of the checks (the models of kind `scripts`). | The check suite. |
| `config/gates/registers/` | The value tables and published values tables of earlier runs, one file per origin, read in the order of the number in their name. | The check suite (R1, R6, R7, X2), `sector_tables.py`. |
| `config/results/paper_tables.csv` | Every table a paper analyses, with the module that writes it. | `run.py` (each must exist after a run). |
| `config/results/country_totals.csv`, `model_emission_units.csv` | The models in a country total; the emission unit of each sector and transport model. | `results_tables.py`, `sector_tables.py`. |

## inputs

| Path | What it holds | Read by |
|---|---|---|
| `inputs/scenarios/` | Published scenario values, blend shares, biofuel and fuel prices, heating values, dry hydro factors, published energy totals (`published_energy_totals.csv`) and sector totals, each with its document, page and kind of comparison. | `lac_tables.py`, the stages, `sector_tables.py`. |
| `inputs/history/` | The operator records of normal hydrology and their sources. | `normal_hydrology.py`. |
| `inputs/stage2_corrections/` | The per-country correction tables of Stage 2. | `stage2_apply_v2.py`, the check suite. |

## results

| Path | What it holds | Read by |
|---|---|---|
| `results/*.csv` | The paper tables of `config/results/paper_tables.csv`. | The papers. |
| `results/stages/stage0` to `stage3` | The outputs of Stages 0 to 3 (shares, denominators, controllers, renewable targets, emission caps, Stage 3 results). | The later stages and the check suite. |
| `results/checks/<point>/` | `gate_results.csv`, `gate_summary.csv` and, at the final points, `provenance.csv` of each check point; `reproduction.csv` when a reference was given. | People. |
| `results/run_record.csv` | Solver, settings, versions, solves by status and steps of the last full run. | People. |

## areas

Each country folder holds its model folders as they were: the A2 compilers, B1 runners, workbooks,
`A2_Output_Params`, `B1_Output_Params` and the model file `OSeMOSYS_Model.txt`. `Executables/` (the compiled data
files and solver outputs) is generated by each run and ignored by Git. GUA_AFOLU (kind `scripts`) has its own scripts,
workbooks and model file `Long_Model.txt`, and keeps its data files and solver outputs in `2_Model/<scenario>/`. The 25
model files come in four versions (column `model_file_version` of `config/gates/models.csv`):

| Model file | Model | Kind | Version |
|---|---|---|---|
| `areas/CostaRica/CR_AFOLU/t1_confection/OSeMOSYS_Model.txt` | CR_AFOLU | sector | v1 |
| `areas/CostaRica/CR_ENERGY/t1_confection/OSeMOSYS_Model.txt` | CR_ENERGY | energy | v1 |
| `areas/CostaRica/CR_IPPU/OSeMOSYS_Model.txt` | CR_IPPU | sector | v2 |
| `areas/CostaRica/CR_WASTE/OSeMOSYS_Model.txt` | CR_WASTE | sector | v3 |
| `areas/DominicanRepublic/RD_AFOLU/OSeMOSYS_Model.txt` | RD_AFOLU | sector | v2 |
| `areas/DominicanRepublic/RD_ENERGY/OSeMOSYS_Model.txt` | RD_ENERGY | energy | v2 |
| `areas/DominicanRepublic/RD_IPPU/OSeMOSYS_Model.txt` | RD_IPPU | sector | v2 |
| `areas/DominicanRepublic/RD_WASTE/OSeMOSYS_Model.txt` | RD_WASTE | sector | v3 |
| `areas/Ecuador/ECU_AGR/OSeMOSYS_Model.txt` | ECU_AGR | sector | v2 |
| `areas/Ecuador/ECU_Energy/OSeMOSYS_Model.txt` | ECU_Energy | energy | v2 |
| `areas/Ecuador/ECU_IPPU/OSeMOSYS_Model.txt` | ECU_IPPU | sector | v2 |
| `areas/Ecuador/ECU_USCUSS/OSeMOSYS_Model.txt` | ECU_USCUSS | sector | v2 |
| `areas/Ecuador/ECU_WASTE/OSeMOSYS_Model.txt` | ECU_WASTE | sector | v2 |
| `areas/Guatemala/GUA_ENERGY/OSeMOSYS_Model.txt` | GUA_ENERGY | energy | v4 |
| `areas/Guatemala/GUA_IPPU/OSeMOSYS_Model.txt` | GUA_IPPU | sector | v2 |
| `areas/Guatemala/GUA_WASTE/OSeMOSYS_Model.txt` | GUA_WASTE | sector | v3 |
| `areas/Honduras/HON_AFOLU/HON_AFOLU/OSeMOSYS_Model.txt` | HON_AFOLU | sector | v1 |
| `areas/Honduras/HON_ENERGY/OSeMOSYS_Model.txt` | HON_ENERGY | energy | v1 |
| `areas/Honduras/HON_IPPU/OSeMOSYS_Model.txt` | HON_IPPU | sector | v2 |
| `areas/Honduras/HON_WASTE/OSeMOSYS_Model.txt` | HON_WASTE | sector | v3 |
| `areas/Jamaica/JAM_AFOLU/OSeMOSYS_Model.txt` | JAM_AFOLU | sector | v2 |
| `areas/Jamaica/JAM_ENERGY/OSeMOSYS_Model.txt` | JAM_ENERGY | energy | v2 |
| `areas/Jamaica/JAM_TRANSPORT/OSeMOSYS_Model.txt` | JAM_TRANSPORT | transport | v1 |
| `areas/Jamaica/JAM_WASTE/OSeMOSYS_Model.txt` | JAM_WASTE | sector | v2 |
| `areas/Guatemala/GUA_AFOLU/Long_Model.txt` | GUA_AFOLU | scripts | v1 |
