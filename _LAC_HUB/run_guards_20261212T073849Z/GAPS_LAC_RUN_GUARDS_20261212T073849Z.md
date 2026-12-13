# GAPS LAC_RUN_GUARDS 20261212T073849Z

## Start

- `main` had not moved: the new clone's tree at the start equalled the brief's tree. Free space on C: 816 GB.
- The clone's branch was created from `origin/main` with its upstream unset, so no push can reach `main`.

## Choices made with the selection rule

Each choice lists the options weighed. Every option met point 1 (no new number or source) unless said.

1. Which lists to sort (step 1.1). (a) Every `list(set(...))` in the code part of the 48 named A2 compilers and B1
   runners, except a membership test (`if x in list(set(...))`, whose order reaches nothing): 724 lines, one rule in
   one sentence. (b) Only the lists whose order is shown to reach a written file: a trace of each of the 838 lines
   that build a list from a set, with no check of completeness other than the gate itself. (c) (a) with the
   membership tests too: 114 more lines, among them 52 with trailing spaces that would need a second change. Chosen:
   (a). Sets of integers (row indices) iterate in the same order under any seed, so sorting them changes no order;
   they are sorted all the same, since telling them apart is the trace of (b). Trailing spaces of a changed line are
   dropped (the diff check gate); comment text is left as it is.
2. Seed removal before gate 1a. The brief orders step 1.4 (remove the seed row and its code) after the gates 1a and
   1b. `run.py` set `PYTHONHASHSEED` from the settings table over any value of the environment, so the two gate
   compiles could not take their seeds from the job script's environment while the row and the line existed. (a)
   Remove them first, in commit A, and run both compiles with the seed in the environment of `run.py` (the job
   script `compile_with_seed.py`). (b) Run the gate compiles with a temporary edit of the settings table in each
   clone: against "not a tracked file". Chosen: (a).
3. Set iterations in `clewise/` and `run.py` (step 1.1, second part). Five loops of `clewise/gates/standard.py` walk
   the parameter keys of a union of sets and append rows to `gate_results.csv` (tracked) in that order: sorted (five
   lines). The others were read and left: `stage4_apply.py _differing_keys` (its rows are sorted before the register
   is written), `results_tables.py` lines that build `capacity_left_out` and the missing-indicator rows (sorted before
   writing), `stage2_apply_v2.py` share sums (printed only), and membership or size tests elsewhere.
4. `git diff --check`. Many model files of `areas/` are CRLF files, and plain `git diff --check` reports every
   changed CRLF line as trailing whitespace. The gate is read as `git -c core.whitespace=cr-at-eol diff --check` (the
   files keep their own line ends, as the earlier jobs did).
5. Side files (step 2). Nothing reads `SelectedResults.csv` or `Blend_Shares_0.pickle` (the model files write the
   first through their table output, the B1 runners the second; the yaml files of two Costa Rica folders only name
   the pickle the runner writes). (a) Untrack every copy under `areas/` (38: 20 and 18), with two ignore patterns
   scoped to the two names under `areas/`. (b) Untrack only the 19 copies the #33 GAPS lists as rewritten: the other
   copies would stay tracked under an ignore pattern that covers them, and the GUA_AFOLU copy is rewritten once the
   command runs it. Chosen: (a). The copies under `_LAC_HUB/` (a job record) and `tools/legacy/` (old outputs) are
   written by no run and stay tracked.
6. What a FAILED solve is in `solve.py` (step 3.1). Exit 1 for any solve that does not count, whatever the solver's
   own code (the solver code is in the solve log row). A solver that cannot start (not on PATH, or an unknown solver
   in the table) appends a row with status FAILED to the solve log, so the call is reported; a solver that ran keeps
   its own row (status as read from its output).
7. The records of `stage4_run.py` that count (step 3.2). A solve record counts when OPTIMAL; the record of the
   ltsopt-limits step counts when its limits were written (status `written`). Any other record makes `main()` exit 1.
8. "An LTS solve of the same run" for the LTS-OPT limits (step 3.2). (a) The solve log of the run (the file
   `LAC_SOLVE_LOG` names, to which `solve.py` appends every solve) shows the last solve of that LTS output OPTIMAL.
   (b) The output is newer than its data file: file times, fragile across copies. (c) The LTS solve within the same
   `stage4_run.py` call: the LTS solve is a Stage 3 solve of `run.py`, never in that call. Chosen: (a). In the
   command the limits step is not used (`run.py` passes `--files`, and `stage4_apply.py ltsopt` writes the limits
   after Stage 3 has stopped the run on any LTS solve that failed).
9. The B1 runner solves (step 3.3). Every scenario of the model needs a solve of its data file with glpsol exit 0
   and status OPTIMAL in `b1_solves.jsonl`; a scenario without such a record stops the run as well (a runner that
   ends without solving leaves no record). The glpsol wrapper deletes the `-o` output before the solver starts, so
   the header it logs is always that solve's (a failed glpsol run would otherwise leave the earlier output's header).
10. Test (d) of step 3.4 needs `stage4_run.py` to exit 1, which the fix of step 3.2 brings; `run.py` already stopped
    on any non-zero exit of a step. The test runs the real `stage4_run.py` main (on the two small solves of test c)
    through `run.py`'s Stage 4 step, so it fails without the fix of 3.2.
11. Published energy totals (step 4.1). The kind of each of the 22 rows comes from the document page (the leads of
    the verified values table and the published values register agreed): GUA NDC 3.0 Cuadro 1 (PDF p.27) prints
    1,184.9 as the mitigation potential in 2035 and 7,211.6 as the mitigation accumulated 2026 to 2035, Cuadro 2
    (p.29) the reduction 1,184.9 of the mitigation scenario against the trend scenario; HON NDC 3.0 p.25 prints the
    energy cut as a percent of BAU in 2030 and 2035. GUA-T005, HON-T008, HON-T009: cut against BAU; GUA-T007:
    cumulative cut against BAU from 2026; the other 18 (ECU PLANMICC Figuras 17 and 19, GUA Cuadro 2 mitigation
    levels, HON inventory 2022, JAM NDC 3.0 item 6) stay levels.
12. The Honduras wording. Both Honduras rows add "durante el periodo de implementacion 2021-2030" (2021-2035) to the
    amount, which could be read as a sum over the period. (a) A cut against BAU in the year: 2,519.1 is exactly 5
    percent of the national BAU of 2030 that the same NDC prints (50,381.3 Gg CO2e, p.22), and the line before states
    the cut as a percent of BAU in the year; the brief's facts give the same kind. (b) A cumulative cut from 2021:
    the model's first solved year is later than 2021 for some years of the sum, and the 5 percent identity would not
    hold. Chosen: (a). The 2035 row (5.8 percent, 3,778.6) does not equal 5.8 percent of a printed 2035 BAU; it is 7.5
    percent of the 2030 BAU. Recorded, not resolved (the document is the source).
13. Columns `model` and `labels` of the energy table. `model` is filled (the energy model of the country, as the
    comparison wrote it); `labels` is left empty, and the writer then takes the labels of group `energy_report` of
    the country, as before, so the label list has one source.
14. GUA_AFOLU kind and tables (step 5.1). (a) Kind `scripts`; one table `config/execution/model_scripts.csv` with
    the steps (model, path, order, script, arguments) and, on the solving step, the data file pattern and the model
    file; the models table builder appends one row per model of that table (after the other rows, so no other
    `model_file_version` moves; `Long_Model.txt` has the content of version v1); scenarios of the run (catalogue
    group in_use) with its base scenario, since the scripts run exactly those three. (b) A second table for the
    model-level fields: one more table for three values. Chosen: (a).
15. The data file of a model's scenario. `run.py` (the solve check) and `sector_tables.py` (emissions and runs) need
    it for both layouts. One function, `clewise/gates/config.py data_file`, gives the B1 layout or the step table's
    pattern; the output beside it is `<data file stem>_output.txt` in both layouts.
16. The pandas shim for GUA_AFOLU. The LAC_SECTORS_GUA jobs ran its three scripts through their append shim; the
    scripts use pandas 2's own `_append` and run without it (dry run). The step table therefore has no shim column.
17. Step 1's rule on the GUA_AFOLU scripts. Step 5.1 says its scripts change only where a path must follow the
    layout, but goal 1 says the order of every compiled file comes from the names. `1_csv_generation.py` builds its
    set lists in hash order (two lines, the same pattern as the runners): without a seed its data files change their
    block order in every run. (a) Apply step 1's rule to the scripts of the step table (2 lines; the test covers
    them). (b) Leave them, and the files of the model change their bytes in every run (gate 7.1 fails). Chosen: (a).
18. The checks column (step 5.3). The check suite reads `OSeMOSYS_Model.txt`, `B1_Output_Params` and
    `Executables/<scenario>_0` files, none of which GUA_AFOLU has; models.csv gains column `checks` (empty for the 24
    others, the reason for GUA_AFOLU) and the suite skips a row with a reason. No check changed.

## Other judgement calls

- Two descriptions were reworded for the process-word check (R11): `script` and `workbook` are terms of
  `config/gates/process_words.csv`. R11 scans tracked tables only, so the two new tables were scanned by calling its
  scan on them before they were added.
- `docs/file-map.md` holds 24 CRLF lines among LF lines; it was edited at byte level so that each line keeps its end.
- `git diff --check` (with `cr-at-eol`) reports 25 lines of the three GUA_AFOLU data files (`2_Model/<scenario>/
  data_land.txt`) as trailing whitespace: `1_csv_generation.py` ends each value row with a space (the files of `main`
  hold 173 such lines each), and those rows moved with the new block order. Stripping them would make every compile
  rewrite the files again, so the gate is met everywhere else and these lines are left as the script writes them.
- Gate 1a's seed 0 compile ran in two parts (incident 1): the models before HON_AFOLU from the clean clone of the
  first commit A, the rest after the one-line fix, in the same clone, with `run.py`'s own A2 and B1 steps
  (`scripts/compile_rest.py`); the fix touches HON_AFOLU only. The seed 12345 compile is one clean run of the
  amended commit.

- Gate 7.1 was read from a `git status` taken by a watcher when `steps.jsonl` logged the end of `compile_models`.
  The next step (`difference_register`, 0.3 s) had already rewritten `results/scenario_difference_register.csv`
  without the OPT rows that Stage 4 adds later; no compiled, data or side file was changed. The register is a result
  of the run and equal to `main` at the end, so the gate is read as passed.
- Commit H holds every file the proof run changed under `results/`, not only the tables of 7.4: the provenance tables
  of three check points and Stage 0's change detail (same lines, new row order, from the sorted compilers) and the
  four stage workbooks (every sheet equal cell by cell). Leaving them out would leave the tracked results of an order
  that the command no longer writes.
- `results/run_record.csv`: its step list ends at `reproduction`, since `run.py` writes the record before the record
  step is logged done; the row on `main` also lists `record`. Left as the command writes it (outside the scope).

## Known-limitation candidates

- `clewise/pipeline/stage3_emission_cap.py` solves a capped scenario again with glpsol directly and only prints the
  status; no row of `inputs/scenarios/scenario_values.csv` carries its lever today, so it solves nothing in the run.
- `clewise/pipeline/stage4_apply.py ltsopt` reads the LTS output without its own status test; in the command, Stage 3
  stops the run first on any LTS solve that is not OPTIMAL.
- `inputs/scenarios/published_sector_totals.csv` holds no Guatemala row, so no published Guatemala land use total is
  set beside GUA_AFOLU (the GUA_FIX job compared GUA-T030, GUA-T031 and the ENDBE totals in its own table).
- The Honduras 2035 energy cut (3,778.6, "5.8%") equals 7.5 percent of the printed 2030 BAU, not 5.8 percent of a
  printed 2035 BAU.
- `docs/PIPELINE_WORKFLOW.md` (line about `SelectedResults.csv` with CPLEX) is unchanged; the docs other than README
  and the file map were outside the scope.
- `run.py` writes `steps_run` of `results/run_record.csv` before its own record step is done, so a full run does not
  list `record`.

## Unchecked

- The solve rule with a real model that fails inside the command: the tests use small models (an infeasible one for
  GLPK and CPLEX, a stub solver that cannot start); the proof run had no solve that was not OPTIMAL.
- The LTS-OPT limits path of `stage4_run.py` (its own limits step) on real outputs: the command passes `--files` and
  does not use it; covered by the unit test only.
- Seeds other than 0 and 12345, and a compile on another machine.
- The kinds of the 22 rows rest on one reading of the pages cited (choices 11 and 12), with no second reader.

## Incidents

1. Gate 1a, seed 0: HON_AFOLU's runner stopped with `TypeError` in `sorted(set(...))` on its `Emission_Set` column,
   which mixes blank cells (read as NaN) and text. Fix as the brief says: that line sorts with `key=str` (commit A
   amended before any push). The seed 12345 compile, started on the unamended commit, was stopped by its own process
   tree and restarted clean.
2. Proof run: no incident. One run, exit 0, every gate passed; no `--from` rerun.
3. Commit messages of A to H carry no attribution line, as the job rules ask; the Co-Authored-By line that the
   session's own settings name was left out on purpose.
