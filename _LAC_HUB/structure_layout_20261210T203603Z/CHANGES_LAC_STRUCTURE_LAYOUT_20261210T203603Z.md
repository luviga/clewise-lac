# CHANGES LAC_STRUCTURE_LAYOUT 20261210T203603Z

The repository in the OSTRAM layout, one tracked command from the compile to the paper tables, the paper tables in
the tracked folder `results/`. No model input changes: no `OSeMOSYS_Model.txt`, no workbook, no input value. The
only row edits of `config/` and `inputs/` are the ones the brief names (section 5), listed below.

## Moves (commit 1, `git mv` only, 6,583 files, no content change)

Every move is a pure rename; the full list (old path, new path) is `moves.csv` in this job folder.

| Old path | New path |
|---|---|
| `CostaRica/`, `DominicanRepublic/`, `Ecuador/`, `Guatemala/`, `Honduras/`, `Jamaica/` | `areas/<Country>/` (model folders inside unchanged) |
| `stage0_run.py`, `stage0_clean.py`, `stage0_collect_outputs.py`, `stage0_capacity_check.py`, `stage0_recommend_shares.py`, `stage0_run_all.bat`, `stage0_run_all.sh`, `stage1_share_analyzer_v16.py`, `stage2_apply_v2.py`, `stage3_apply.py`, `stage3_emission_cap.py`, `stage3_results.py`, `stage3_run_all.bat`, `stage4_apply.py`, `stage4_run.py`, `scenario_rules.py`, `normal_hydrology.py`, `renewable_targets.py`, `solve.py` | `clewise/pipeline/` |
| `results_tables.py` | `clewise/results/results_tables.py` |
| `gates/` (13 files) | `clewise/gates/` |
| `ao_safe_save.py`, `ao_cost_repair_manager.py` | `clewise/workbooks/` (the tests read them, so not `tools/`) |
| `test_gates.py`, `test_stage4.py`, `test_solve.py`, `test_ao_safe_save.py`, `test_ao_cost_repair_manager.py`, `stage0_test.py`, `stage1_test_v16.py`, `stage2_test_v2.py`, `stage3_test.py` | `tests/` |
| `PIPELINE_WORKFLOW.md`, `FEASIBILITY_PROTOCOL.md`, `AO_COST_REPAIR_WORKFLOW.md`, `HANDOFF_STAGE4.md`, `Jamaica_PlannedCapacity_Assessment.md` | `docs/` |
| `clean_repo_apply.py`, `clean_repo_identify.py`, `clean_repo_outputs.py`, `clean_repo_scenarios.py`, `cleanup_audit_models_lac_4.py`, `compare_bau_pre2027.py`, `compare_upstream.py`, `consolidate_a2_cost_audit.py`, `consolidate_b1_cost_audit.py`, `ecuador_non_energy_cost_repair_manager.py`, `folder_size_analyzer.py`, `pre_copy_clean.py`, `scan_large_files.py`, `snapshot_stage.py`, `stage1_clean.py`, `stage2_post_clean.py`, `stage2_demand_verify.py` | `tools/` |
| `_COST_AUDIT_OUTPUT/`, `_COST_REPAIR_OUTPUT/`, `cleanup_audit_report.csv`, `deprecation_candidates_report.csv`, `folder_analysis.csv`, `upstream_comparison_report.csv`, `upstream_vs_working_pre2027.csv`, `LAC_Fuel_Price_Projections_2026_v2_audit.xlsx`, `SelectedResults.csv` | `tools/legacy/` |
| `_STAGE2_INPUTS/` (12 files) | `inputs/stage2_corrections/` |
| `_STAGE0_OUTPUT/`, `_STAGE1_OUTPUT/`, `_STAGE2_OUTPUT/`, `_STAGE3_RESULTS/` | `results/stages/stage0`, `stage1`, `stage2`, `stage3` |

Proof that `tools/` and `tools/legacy/` hold nothing the command or the tests read: a search of `run.py`,
`clewise/`, `tests/` and `lac_tables.py` for every moved name finds only `ao_safe_save` and
`ao_cost_repair_manager` (read by two tests, so they went to `clewise/workbooks/`). Two scripts inside country folders
that the command does not run import `ao_safe_save` from the old root (GAPS, known-limitation candidates).

## Code (commit 2)

| File | What changed and why |
|---|---|
| `run.py` (new) | The one command: 19 named steps from the A2 and B1 compile to the run record, `--from`, `--to`, `--steps`, `--reference` (comparison of every data file before its solve with the file of a solved clone: equal bytes, or else the same value at every parameter and key, listed in `results/checks/reference_files.csv`; a value difference stops the run), `--reference-results`, `test`, `check`. Every step runs with the Python hash seed of `run_settings.csv`, so the B1 runners, which order their tables by Python sets, write the same bytes on every run. The scenario difference register of the run is written before each check point that reads it (b1, final, final `--stage4`). Countries, A2 modes and models come from the tables; logs and timings go to `workspace/<run>/`. |
| `lac_tables.py` | Paths only: `folder_rel`, `folder` and `area` read `config/execution/paths.csv`; the country folders, `model_of_folder` and `solver_runs` resolve model paths under the area folder. |
| `clewise/__init__.py` (new) | Puts the root and `pipeline/`, `results/`, `workbooks/` on the import path, so the moved modules keep their plain imports. |
| `clewise/pipeline/*.py` | Import bootstrap (three lines), root from `lac_tables`, every stage folder and the area folder read through the paths table. No rule changed. `stage0_run.py`, `stage0_clean.py`: the batch files are written and removed beside `stage0_run.py`. `stage4_run.py` calls `solve.py` and `stage4_apply.py` beside it. Date writes removed (Stage 0 log, batch header, Stage 1 and Stage 2 README rows). |
| `clewise/pipeline/stage0_run_all.bat`, `.sh`, `stage3_run_all.bat` | Change to the root before calling `lac_tables.py` and `clewise/pipeline/solve.py` (they now sit in `clewise/pipeline/`). |
| `clewise/pipeline/normal_hydrology.py` | `normal_shares()`, the normal share part of `build()` and its helpers removed; `table()` no longer needs share rows; the two 1e-9 margins read `equal_rel_margin`; new writers of `capacity_factor_floor.csv`, `cf_floor_plants.csv` and `rule_a_shares.csv` (`tables` command), ported from the #32 job scripts. |
| `clewise/pipeline/stage4_apply.py` | New `register` command (the scenario difference register of the run: tracked rows plus the rows rule 8, OPT, LTSOPT and the cases write, computed from the files on disk) and `tables` command (`pace_limits_by_group.csv`, `release_factors.csv`, `opt_build_limits.csv`, `ltsopt_limits_check.csv`), ported from the #32 job scripts. |
| `clewise/pipeline/glpsol_wrap.py`, `pandas_compat.py` (new) | The glpsol wrapper that records the status and objective of each B1 runner solve, and the pandas 1.x methods of the job shim, both from job folders. |
| `clewise/results/results_tables.py` | Import bootstrap; output paths of `results_runs.csv` relative to the area folder (same text as before). |
| `clewise/results/sector_tables.py`, `reproduction.py`, `run_record.py` (new) | `sector_emissions.csv`, the sector rows of `results_runs.csv` and `published_totals_comparison.csv`; the comparison with a reference results folder; `run_record.csv`. |
| `clewise/gates/config.py` | `job_files` and `latest_job_file` read the registers folder of `config/`; `results_path`, `folder_rel`, `area`. |
| `clewise/gates/standard.py`, `run.py`, `targets.py`, `models_table.py`, `results.py`, `__main__.py` | Paths through the paths table and the area folder; R5 reads `results/scenario_difference_register.csv`; the results point reads `results/results_summary.csv` unless `--results-file` names another; X13 is a FAIL. |
| `clewise/gates/wording.py` | R11 leaves out the records copied unchanged into `config/` (registers folder, `scenario_differences.csv`) and the Stage 2 corrections, none of which it read in their earlier place. |
| `tests/*.py` | Root and imports after the move; synthetic model folders under the area folder; X13 test expects FAIL; the `normal_shares` test removed and the normal share checks of the build test removed; register tests write to the registers folder and `results/`. |
| `tests/test_layout.py` (new) | Four tests: the paths table, the reproduction comparison, the published totals arithmetic, the step list. |
| 12 scripts in `areas/` | Path only: the sector A2 compilers of Ecuador (4), the B1 runners of RD_AFOLU, RD_IPPU, RD_WASTE, GUA_IPPU, GUA_WASTE, JAM_AFOLU, JAM_WASTE and JAM_TRANSPORT reached the root by a fixed two levels up; the country folder now sits one level deeper, so one more `..`. Without it the runners stop (no `lac_tables`) or the compilers find no stage controller. |
| `.gitignore` | `workspace/` and `config/execution/machine.local.json`; the five ignore rules of files inside country folders gained the `areas/` prefix so they still match. |

## Tables (commit 2)

| File | What changed and why |
|---|---|
| `config/execution/paths.csv` (new) | The folders of the repository, read by `lac_tables.py`, the check suite and `run.py`. |
| `config/execution/run_settings.csv` (new) | Solves at the same time, check jobs, pruning limits, the wait before an A2 compiler (values of the earlier full runs), and the Python hash seed of every step (0). |
| `config/execution/machine.example.json` (new) | The keys of the untracked machine file. |
| `config/preparation/Config_country_codes.yaml` | New key `a2_mode` per country (with its basis), `a2_pandas_compat` for Guatemala. |
| `config/gates/checks.csv` | X13 class FAIL; its sentence loses the WARN clause. |
| `config/gates/thresholds.csv` | New key `reproduction_rel_tol`; the four register and results descriptions say where the files are read now. |
| `config/gates/registers/` (new) | The three value registers and the three published values tables of the job folders, copied unchanged, one file per origin. |
| `config/scenarios/scenario_differences.csv` (new) | The policy measure rows of the 17 job registers (7,206 after exact duplicates); the rows rules of a run write are left out. |
| `config/scenarios/register_measures.csv` (new) | The measure sentences of the register rows the rules of the run write. |
| `config/scenarios/rules/stage_controller.csv` | Rule K sentence rewritten as given in the brief; new row `equal_rel_margin`. |
| `config/results/paper_tables.csv` (new) | Every table a paper analyses with its writer, reader and paper use. |
| `config/results/model_emission_units.csv` (new) | The emission unit of each sector model and JAM_TRANSPORT. |
| `inputs/history/normal_hydrology.csv` | The 32 normal share rows removed. |
| `inputs/scenarios/published_sector_totals.csv` (new) | The 55 published sector totals the sector comparison of the LAC_RULES_FIX2 job read, as a tracked input; the one reference projection (Jamaica waste 2050) is set beside the base scenario. |

## Documents (commit 3)

| File | What changed and why |
|---|---|
| `README.md` (new) | What the repository is, the layout, the command, the tests command, the file map link. |
| `docs/file-map.md` (new) | Every folder and key file, what it holds and what reads it; the 24 model files and their four versions. |
| `docs/PIPELINE_WORKFLOW.md`, `FEASIBILITY_PROTOCOL.md`, `HANDOFF_STAGE4.md`, `AO_COST_REPAIR_WORKFLOW.md` | Every path and command made true in the new layout (stage folders, `clewise/...` scripts, `tests/...`, `py -I run.py check`); the sentence on the unused normal shares removed. |

## Fixes the proof run found

| File | What changed and why |
|---|---|
| `run.py` | Writes the scenario difference register before the b1 check (a clean clone had none, so R5 failed); writes `run_record.csv` before it lists missing paper tables. |
| `clewise/pipeline/stage4_run.py` | Calls `solve.py` and `stage4_apply.py` beside it; it called them at the root, where they no longer are. |
| `clewise/results/sector_tables.py` | Passes a path to the GLPK output reader of `stage3_results.py`. |
| `inputs/scenarios/published_sector_totals.csv` | The reference projection of the Jamaica waste sector set beside the base scenario. |

## Results and job folder

`results/` holds the tables of the proof run from a clean clone: the 20 paper tables at its top, the check tables of the four
points, `reproduction.csv` and its differences, `reference_files.csv`, the run record, and the stage outputs whose
content the run changed (the Stage 0 log without its date line, the Stage 0 change detail in the order of the fixed
hash seed, the Stage 1 and Stage 2 workbooks without their Generated row). The job folder holds this file, REPORT,
GAPS, PROGRESS, `moves.csv`, `gate_counts.csv`, `reproduction.csv`, the other proof tables and the job scripts.
