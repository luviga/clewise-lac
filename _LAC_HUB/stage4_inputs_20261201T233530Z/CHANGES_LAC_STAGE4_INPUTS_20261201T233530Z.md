LAC_STAGE4_INPUTS: check fixes D1 to D4, OPT, LTS-OPT, fuel price and dry hydro cases (no energy solve)

# CHANGES LAC_STAGE4_INPUTS 20261201T233530Z

## Part A. The check suite

- `gates/standard.py`: new `ValueReader` used by R4, R5 and R12. Two values are equal only within the suite's
  tolerance or when both are declared no-limit values of the model's limit parameter (D1); a key absent from a file
  reads as the default the file declares, then the default of `config/gates/no_limit_values.csv`, then 0 (and the
  parameter is reported). R1 maps a register row's scenario through `config/gates/scenario_renames.csv`, counts rows
  of retired scenarios apart and keeps two unchecked counts, register rows and scenario-years (D2, step 4.2). R7
  reports one FAIL per scenario whose `A2_Output_Params` folder is missing and reads the A2 tables of the scenario a
  Stage 4 file starts from.
- `gates/run.py`: prints `r1_unchecked_register_rows`, `r1_unchecked_scenario_years`, `r1_retired_register_rows`
  and `no_default_read_as_0` per model; new option `--stage4` (final point) that reads OPT, LTSOPT and the case files
  of the energy-chain models and compares each with the file it starts from.
- `gates/findings.py`: `gate_summary.csv` also lists the named counts of the run (R1 counts) after the findings.
- `config/gates/no_limit_values.csv` (new): 276 rows, the declared defaults of the 11 limit parameters for each of
  the 24 models (from the source each B1 runner reads) and the Stage 3 open value for the six Stage 3 models, each
  with the file and line that declare it.
- `config/gates/scenario_renames.csv` (new): 14 old scenario names of the merged registers, their new name or
  `retired` and the merged job that renamed them.
- `config/gates/checks.csv`: R1, R4, R5, R7 and R12 say what they read (no-limit values, defaults, renames, the
  missing-folder FAIL, Stage 4 files). `config/gates/thresholds.csv`: `no_limit_at_or_above` says it serves R6, R7
  and R8 only.
- `test_gates.py`: R12 test on a temporary root with declared no-limit values; new tests for D1 (large values that
  differ, declared no-limit pair, absent key and its default), D2 (renamed and retired rows), the two R1 counts and
  the R7 missing folder; the R7 test creates the A2 folder. 46 tests.
- `test_ao_cost_repair_manager.py`: two import-path lines so it runs under `py -I`; nothing else changed.
- `PIPELINE_WORKFLOW.md`: Stage 4 section replaced by the Stage 4 commands and tables; new section with the suite
  commands and tables. `HANDOFF_STAGE4.md`: a note at its top that this job replaces its plan.

## Part B. Stage 4 inputs

- `stage4_apply.py` (new): rules only. `opt` writes OPT_FINAL_0 from the BAU FINAL file, releasing the `pin` keys of
  `config/scenarios/opt_limit_classes.csv`; `ltsopt` writes LTSOPT_FINAL_0 from OPT with placeholder
  AnnualEmissionLimit rows on the `energy_cap` labels; `ltsopt-limits` writes the limits from a solved LTS output
  (for the run); `case` writes `<scenario>_<case>_FINAL_0` for `fuel_high`, `fuel_low` and `dry_hydro`.
- `test_stage4.py` (new): data file editing, the LTS-OPT limit rule on a synthetic GLPK output, the first-match
  classification, the dry hydro and fuel case rules. 5 tests.
- `config/scenarios/scenario_catalogue.csv`: rows OPT (role `opt`) and LTSOPT (role `lts_optimal`, replacing the old
  Costa Rica row), group `stage4`, folders `OPT_FINAL_0` and `LTSOPT_FINAL_0`.
- `config/scenarios/opt_limit_classes.csv` (new): 20 rules that class every limit key of the BAU FINAL files.
- `config/scenarios/stage4_cases.csv` (new): the three cases, their parameter, technologies and value table.
- `config/scenarios/emission_labels.csv`: `energy_cap` labels for Costa Rica, Ecuador, Guatemala and Jamaica (the
  labels of their `energy_report` group), so LTS-OPT has a limit label in every country.
- `inputs/scenarios/fuel_prices_cases.csv` (new): central, high and low price of every row the central fuel price
  build writes (1,969 central rows), with ratio, benchmark, case factor and source ids.
- `inputs/scenarios/dry_hydro_factors.csv` (new): one factor per country from Ember yearly data 2000 to 2024.

## Job folder

`_LAC_HUB/stage4_inputs_20261201T233530Z/`: brief copy, PROGRESS, REPORT, GAPS, CHANGES, `sources.csv`,
`weo_readings.csv`, `gate_counts.csv`, `scenario_difference_register.csv` (rows covering the keys D1 and D3 made
visible and the Stage 4 rule differences), `published_totals_comparison_all.csv`, the step tables and the job scripts.
