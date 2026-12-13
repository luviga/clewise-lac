# CHANGES LAC_RUN_GUARDS 20261212T073849Z

## Proof gates (one run of `py -I run.py --reference-results <copy of main's results>` from a clean clone of the pushed branch)

- 7.1 git status after the compile: no compiled file, data file or side file changed; the one changed tracked file was
  the difference register, which the next step rewrites. Pass.
- 7.2 check counts equal main at every point, 0 FAIL: b1: R8 93, S3 413, S6 514 WARN; final: R8 73, S3 383, S6 510,
  X12 2; final_stage4: R8 469, S3 2,338, S6 2,894, X12 2; results: X1 619, X3 16, X8 2, X12 18. R5 0 at every
  point. Pass.
- 7.3 solves: 119 energy and transport runs and 54 sector runs OPTIMAL in `results_runs.csv` (the 54 include the 3 of
  GUA_AFOLU); 137 OPTIMAL in the solve.py log; 75 OPTIMAL in the glpsol wrapper log (72 B1 runner solves and 3
  GUA_AFOLU). No solve with another status. Pass.
- 7.4 reproduction against main's results: 21 tables compared, all rows equal (largest difference 0) except the
  expected: 4 rows of `published_totals_comparison.csv` with a new kind (GUA-T005, HON-T008 and HON-T009 cut against
  BAU, GUA-T007 cumulative cut from 2026), 3 GUA_AFOLU rows added to `results_runs.csv`, 105 GUA_AFOLU rows added
  to `sector_emissions.csv`, and `run_record.csv` (B1 solves counted 75 with GUA_AFOLU). Pass.
- Tests: all pass but the two known on main (Stage 2 T9 soft, Stage 3 T1 without FINAL files). Gate 1a: 4,902
  compiled files byte-equal under hash seeds 0 and 12345. Gate 1b: 4,830 tracked compiled files equal to main by
  value.

## Commit A: lists built from sets are sorted, no hash seed

- The A2 compiler and B1 runner of each of the 24 rows of `config/gates/models.csv` (48 files): every
  `list(set(...))` in code, apart from a membership test, is `sorted(set(...))`; 724 lines (per file in
  `changed_lines_step1.csv`). The compiled rows then follow their names under any hash seed.
- `clewise/gates/standard.py`: five loops that walk the keys of a union of sets, and write rows of
  `gate_results.csv` in that order, walk them sorted.
- `config/execution/run_settings.csv`: row `python_hash_seed` removed. `run.py`: the line that set `PYTHONHASHSEED`
  from it removed, and its docstring sentence replaced.
- `tests/test_layout.py`: the named scripts build no list in hash order; no hash seed is set.

## Commit B: compiled files in their new order (values unchanged)

Each file holds the same rows with the same values as on main, in the order the sorted lists give. Line counts are
lines removed and added (equal).

- CostaRica/CR_ENERGY: 3 B1 parameter tables (TotalAnnualMaxCapacity, TotalAnnualMinCapacity), 90 lines.
- DominicanRepublic/RD_AFOLU: 10 BAU tables (A2: CapitalCost, EmissionActivityRatio, EmissionsPenalty, FixedCost,
  ResidualCapacity, VariableCost; B1: EmissionActivityRatio, EmissionsPenalty, FixedCost, ResidualCapacity),
  35,815 lines.
- DominicanRepublic/RD_ENERGY: 6 B1 tables (TotalAnnualMaxCapacity, activity lower and upper limits), 1,486 lines.
- Ecuador/ECU_Energy: 6 B1 tables (TotalAnnualMaxCapacity, activity lower and upper limits), 1,380 lines.
- Guatemala/GUA_ENERGY: 6 B1 tables (activity lower and upper limits), 1,683 lines.
- Honduras/HON_AFOLU: 5 B1 tables (activity lower and upper limits), 594 lines.
- Honduras/HON_ENERGY: 4 B1 tables (activity lower and upper limits), 264 lines.
- Jamaica/JAM_ENERGY: 6 B1 tables (TotalAnnualMaxCapacity, activity lower and upper limits), 910 lines.

## Commit C: side files untracked

- 38 copies of `SelectedResults.csv` (20) and `Blend_Shares_0.pickle` (18) under `areas/` no longer tracked
  (`git rm --cached`): the model files and B1 runners write them and nothing reads them.
- `.gitignore`: `/areas/**/SelectedResults.csv` and `/areas/**/Blend_Shares_0.pickle`.

## Commit D: a solve that fails stops the run

- `clewise/pipeline/solve.py`: the output and conflict files of an earlier solve of the same output are deleted
  before any solver starts (GLPK and CPLEX); exit 0 only when this solve wrote an OPTIMAL output, else 1; a solver
  that cannot start logs FAILED.
- `clewise/pipeline/stage4_run.py`: a solve that exits non-zero is recorded FAILED with an empty objective; its
  output is deleted before the call, so no earlier output is read; `main()` exits 1 when any record is not OPTIMAL
  (limits: not written); LTS-OPT limits only from an LTS output whose last solve in the run's solve log is OPTIMAL.
- `clewise/pipeline/glpsol_wrap.py`: deletes the `-o` output before glpsol starts, so the logged header is this
  solve's.
- `run.py`: a Stage 0 or Stage 3 solve that does not count stops the run with model, scenario and status; each B1
  runner's solves are read from `b1_solves.jsonl` and every scenario needs an OPTIMAL solve with glpsol exit 0; the
  Stage 4 step stops on the exit 1 of `stage4_run.py` (as on any non-zero exit).
- `tests/test_solve.py`: tests a (old OPTIMAL output, solver cannot start), b (infeasible model exits 1, GLPK and
  CPLEX), c (`stage4_run.py` exits 1 with a FAILED record), d (the Stage 4 step of `run.py` stops).

## Commit E: published energy totals compared by kind

- `inputs/scenarios/published_energy_totals.csv` (new, 22 rows): the energy totals the comparison lists, with
  document, page, quantity as printed, basis and kind (level, cut against BAU, cumulative cut against BAU with
  `from_year`).
- `clewise/results/sector_tables.py`: `published_totals` reads the energy rows from that table and compares each with
  the model quantity of its kind; the register lookup it replaced is gone.
- `config/results/paper_tables.csv` (outside the listed scope): the new input gets its row, as the sector input has,
  and the comparison's description names the kinds.
- `tests/test_layout.py`: a level, a cut and a cumulative cut on a small results folder.

## Commit F: GUA_AFOLU in the command

- `config/execution/model_scripts.csv` (new): the three script steps of GUA_AFOLU, with the data file and model file
  of its solving step.
- `clewise/gates/models_table.py` and `config/gates/models.csv`: column `checks`; one row of kind `scripts` per model
  of the step table (GUA_AFOLU, left out of the checks with the reason).
- `clewise/gates/config.py`: `script_steps`, `data_file`, `output_file` (the data file of a model's scenario in either
  layout). `clewise/gates/run.py`: the suite skips a model with a checks reason.
- `run.py`: `compile_models` runs the steps of a model of kind `scripts` with the glpsol wrapper and checks its
  solves as a B1 runner's.
- `clewise/results/sector_tables.py`: emissions and runs found through `data_file`, for every model outside the
  energy chain.
- `config/results/model_emission_units.csv`: GUA_AFOLU, Mt CO2e.
- `areas/Guatemala/GUA_AFOLU/1_csv_generation.py`: the two lists it builds from sets are sorted (step 1's rule; GAPS
  choice 17). The 20 files it writes again in a new order or last printed digit (3 data files, 17 parameter tables)
  are committed with them; values unchanged.
- `tests/test_layout.py`: the sort test covers the scripts of the step table.

## Commit G: docs

- `README.md`: the sector model count, the solve rule, no hash seed, kind `scripts`, published totals by kind.
- `docs/file-map.md`: the rows of the changed modules and tables, the new step table and input, the checks column,
  the GUA_AFOLU model file.

## Commit H: results of the proof run

Copied from the proof clone after the run (14 files):

- `results/published_totals_comparison.csv`: the four re-kinded energy rows (comparison column and model quantity).
- `results/results_runs.csv`: the 3 GUA_AFOLU runs. `results/sector_emissions.csv`: 105 GUA_AFOLU rows.
- `results/run_record.csv`: B1 solves counted 75 (with GUA_AFOLU); the steps list ends at reproduction (the record
  step writes the file before it counts as done).
- `results/checks/reproduction.csv` and `reproduction_differences.csv`: this run against main's results.
- `results/checks/<point>/provenance.csv` (b1, final, final_stage4) and `results/stages/stage0/STAGE0_CHANGES_DETAIL.csv`:
  the same lines in the new row order.
- Stage workbooks of Stages 0 to 3 (4 files): every sheet equal cell by cell; the files differ only in bytes the
  writer sets on each save.

## Commit I: job folder

- `_LAC_HUB/run_guards_20261212T073849Z/`: brief copy, PROGRESS, REPORT, GAPS, CHANGES, the gate tables and the
  job scripts.
