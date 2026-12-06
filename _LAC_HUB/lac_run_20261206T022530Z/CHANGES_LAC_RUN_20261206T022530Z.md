# CHANGES LAC_RUN 20261206T022530Z

One solve of the energy chain, Stages 0 to 4, with the solver as a table. No model input changed: no workbook, no file
under `inputs/`, no `OSeMOSYS_Model.txt`, no scenario row; the only new configuration rows are the solver table, the
country totals table and two result groups of `technology_types.csv`.

## Commit 1: the solver as a table and one entry point

`config/execution/solver.csv` (new)
: Keys `solver` (cplex), `cplex_threads` 8, `cplex_random_seed` 12345 (the OSTRAM settings of the LAC area) and
  `two_solver_objective_rel_tol` 1e-6 (an ASSUMPTION sentence). The solver of a run is this one cell.

`solve.py` (new)
: `py -I solve.py -m <model> -d <data> -o <output>`. With glpk it runs glpsol and nothing else; with cplex it runs the
  OSTRAM recipe (glpsol --wlp --check, then cplex -c) and writes the solution in the layout of a GLPK -o file under
  the MathProg names, so the existing readers take it unchanged; an infeasible problem gets glpsol's status and a
  conflict file. Appends one row per solve to the file named by LAC_SOLVE_LOG. Standard library only.

`stage0_run_all.bat`, `stage3_run_all.bat`
: The solver line calls `py -I solve.py` instead of glpsol. No other line changed.

`test_solve.py`, `tests/solve/model.txt`, `tests/solve/data.txt`, `tests/solve/data_infeasible.txt` (new)
: Seven tests on a small model with one unique optimum and an infeasible data file: each solver through solve.py,
  read back by `parse_glpk_output`; the name converter; the layout; the bound reader; infeasible status and conflict.

## Commit 2: Stage 4 runner, result tables, Jamaica table, X5, workflow

`stage4_run.py` (new)
: Solves every Stage 4 data file through solve.py in the run order (JAM_TRANSPORT base scenarios, OPT, LTS-OPT limits
  from the solved LTS of the run, LTSOPT, the cases), folders and order from the scenario catalogue and the cases table.
  Records each solve; a solve that is not OPTIMAL does not stop the solves that do not depend on it.

`results_tables.py` (new, promoted from the LAC_ENERGY_FIX job script)
: Reads the outputs of Stages 3 and 4 and writes `results_summary.csv` (with columns model and case),
  `paper_indicators.csv`, `technology_activity.csv` (read by X5) and `build_limit_binding.csv`. Every group comes from
  `technology_types.csv`; country totals from `config/results/country_totals.csv`.

`config/scenarios/technology_types.csv`
: New rows of two new groups: `plant_group` (32 name tokens of plant groups: solar, wind, hydro, geothermal,
  bioenergy, nuclear, coal and petcoke, natural gas, oil products; first match wins) and `cost_group` (14 name
  prefixes of the cost groups power plants, fuel supply and imports, vehicles, other). Read by results_tables.py only.

`config/results/country_totals.csv` (new)
: Which model enters the total of its country: the six energy models yes, JAM_TRANSPORT no (decision of 5 December
  2026: Jamaica's energy, emissions and costs come from JAM_ENERGY alone).

`gates/results.py`
: X1 to X4 key the results rows by country, model and scenario label (scenario, or scenario and case), so two models
  of one country and the stress cases stay apart; files without the new columns read as before. New check X5:
  a power plant with a placeholder or absent capital cost after history_end_year produces nothing in any solved file.

`config/gates/checks.csv`
: Row X5 (layer X, FAIL).

`test_gates.py`
: Three tests: X5 on a table with a producing placeholder plant (FAIL), an idle one and a sourced one (pass); X5
  without the activity table (FAIL); rows of two models and a case kept apart.

`PIPELINE_WORKFLOW.md`
: Sections "Stage 4 run order", "Solver" and "Result tables" (solve.py, the two-solver gate, switching the solver by
  one cell, stage4_run.py, results_tables.py, X5, the Jamaica table). No result figure.

`solve.py` (follow-up to commit 1, made after the two-solver gate)
: The objective line carries GLPK's 10 significant digits; the CPLEX solution file is read line by line with a
  pattern (the XML parser stays as the fallback for any other layout); an unused count removed. A rerun of the gate's
  CPLEX solve gave an output equal in every column line.

## Commit 3: the job folder

`_LAC_HUB/lac_run_20261206T022530Z/`
: Brief copy, REPORT, GAPS, CHANGES, PROGRESS, the result tables of the brief (two-solver test and comparison,
  baseline files, compile and FINAL against the baseline, gate counts, pace limits by group, LTS-OPT limit check,
  results summary, paper indicators, technology activity, build limits at their bound, solve log, stage seconds),
  the gate folders of each point, `scenario_difference_register.csv` (the R5 rows of the 21 OPT case files, which
  no earlier job registered), the small stage logs with repository-relative paths, and the job scripts (the
  LAC_ALIGN harness with the changes listed in GAPS). Solver outputs, compiled data files and logs that hold machine
  paths stay out of git.
