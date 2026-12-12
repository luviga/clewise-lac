# GAPS LAC_STRUCTURE_LAYOUT 20261210T203603Z

## Start

- `main` had not moved: the new clone's tree at the start equalled the brief's tree. Free space on C: 749 GB.
- This job ran in one session that was interrupted once by an unrelated command; it continued from PROGRESS.md with
  the same stamp, branch and job folder. No step was repeated.

## Choices made with the selection rule

Each choice lists the options weighed and the count of point 3 (files and lines changed). Every option met point 1
(no new number or source) unless said.

1. Model paths after the move into `areas/`. (a) Model paths of the tables stay relative to the area folder, which one
   row of `config/execution/paths.csv` names: 0 table rows, about 40 code lines that join a model path. (b) Prefix
   `areas/` in `Config_country_codes.yaml` (6 rows), `models.csv` (24 rows) and in the text the registers and results
   carry (the `model` column of about 27,000 register rows, the `output` column of `results_runs.csv`): the moved
   registers would no longer be unchanged and every text column with a path would differ from #32. Chosen: (a).
2. Imports of the moved modules. (a) A three-line bootstrap in each moved entry module plus `clewise/__init__.py`
   (about 30 modules, 3 lines each). (b) Package-qualified imports (`from clewise.pipeline import ...`): about 60
   import lines and every function-level import. (c) Only `run.py` sets PYTHONPATH: the commands of the documents
   would no longer run by hand. Chosen: (a).
3. `py -I gates`. Keeping it needs a root folder `gates/` with an entry file (1 new file against the target layout);
   removing it changes the documents, which change anyway for the paths. Chosen: removed; `py -I run.py check` and
   `python -I clewise/gates` replace it.
4. `ao_safe_save.py` and `ao_cost_repair_manager.py`. Rule 2 of step 2 sends to `tools/` only files the tests do not
   read; two tests read them. Chosen: `clewise/workbooks/` (1 new folder, 0 code lines).
5. The A2 mode and the pandas shim. (a) Key `a2_mode` on every country and `a2_pandas_compat` on Guatemala (7 yaml
   lines). (b) The shim on every A2 compiler (0 table lines): it could change a compiler that tests for the methods,
   and it cannot carry a B1 runner (the parallel solves re-import the main module). Chosen: (a).
6. The twelve country-folder scripts that reach the root by a fixed two levels. (a) One more `..` in each (12 lines,
   paths only, allowed by section 2). (b) An `areas/lac_tables.py` that loads the root module (1 new file): it does
   not help the four Ecuador compilers, which open the stage controller by a relative path. (c) PYTHONPATH from
   `run.py`: same gap as (b), and the runners fail by hand. Chosen: (a).
7. The Stage 0 and Stage 3 batch files. (a) Moved with the stage scripts and changed to start at the root (3 files,
   2 lines each, plus the same two lines in the text `stage0_run.py` writes). (b) Left at the root (against the
   layout). Chosen: (a). `run.py` does not call them: it solves the runs of `lac_tables.solver-runs` itself, three at a
   time (`run_settings.csv`), as the #32 harness did for Stage 3; the Stage 0 solves of the earlier runs went one by
   one through the batch file. The order of solves does not change a data file or a result.
8. Register file names. (a) `<table name stem>_<n>_<origin>.csv`, read in the order of n (0 new tables). (b) An index
   table of the files and their order (1 new table). Chosen: (a).
9. Rows of the scenario difference register. Computed rows are those whose source starts with `stage4_apply` or
   `stage3_apply` (rule 8, OPT, LTSOPT and the cases), the rule the #32 job script used to keep the other rows; 47,999
   of the 61,557 rows of the 17 job registers. The other rows (7,206 after exact duplicates are written once) form
   `config/scenarios/scenario_differences.csv`. Duplicates change nothing: R5 reads the register as a set of spans.
10. The measure sentences of the computed rows hold dates and source names, so they sit in
    `config/scenarios/register_measures.csv` (1 table, 7 rows) rather than in code.
11. R11 and the copied records. Copied unchanged into `config/`, the value registers and the scenario difference rows
    hold 978 and 248 cells with process terms (they were records, never scanned), and the Stage 2 correction tables
    under `inputs/` 4. (a) R11 leaves out the registers folder, the Stage 2 corrections folder and
    `scenario_differences.csv` (1 file, 8 lines). (b) Rewrite the cells (against "unchanged"). Chosen: (a).
12. Comparison columns of the #32 job tables. `pace_limits_by_group.csv` held `limit_at_head_gw` (the limit of the
    LAC_STAGE4_PACE job table) and `rule_a_shares.csv` `before_stage2_share` and `before_stage2_lower_pj` (the LAC_RUN_FIX3
    controller). The command reads nothing under `_LAC_HUB`, and these columns compare two runs rather than describe
    one. (a) Leave the three columns out (0 new tables). (b) Copy the two earlier tables into `config/` (2 new tables).
    Chosen: (a); `reproduction.csv` names them in `columns_not_compared`.
13. B2 results creators. They import `local_dataset_creator_0`, a module that is not tracked, and stop at once in a
    clean clone (JAM_WASTE tried in this job: exit 1, nothing written). The sector emissions come from the B1 outputs.
    (a) Leave B2 out of the command (0 lines). (b) Run it and accept the failure (a new column in `models.csv` and code
    to find the script). Chosen: (a).
14. Published totals. `inputs/scenarios/scenario_values.csv` holds no emission totals (its levers are renewable shares
    and capacities), so it gives no row. The energy rows are the 22 rows of the newest published values table that it
    marks as emission levels reported after the solve (reason starting "not imposed: an emission level"); the
    LAC_ALIGN job table had 18 of them. The sector rows come from the 55 rows of the LAC_RULES_FIX2 comparison, copied
    into `inputs/scenarios/published_sector_totals.csv` by `scripts/build_published_sector_totals.py` with the
    published value and unit of the merged LAC_STAGE4_INPUTS table (1 new input).
15. Sector emission units. The model units differ (Mt, kt, t). They come from the factors the sector jobs used
    (`config/results/model_emission_units.csv`, 1 new table); the conversions of published units to kt are four names
    in `sector_tables.py`.
16. Sector status and objective. The B1 runners solve three scenarios in parallel and print into one log; the glpsol
    wrapper of the #32 harness records the header of each output before the runner deletes it. Tracked as
    `clewise/pipeline/glpsol_wrap.py`; `run.py` puts it first on PATH for the B1 runners.
17. Check point b1: run on the seven energy-chain models, as LAC_RUN_FIX3 did.
18. The X13 test is the existing one with FAIL expected; no second test was added for it.
19. Machine paths: `config/execution/machine.local.json` is ignored; `run.py` runs with the interpreter of its `python`
    key (the pipeline needs pandas 2 and openpyxl), and puts the glpsol and CPLEX folders first on PATH.
20. Order of the compiled tables. The B1 runners of the energy models build their lists of names with
    `list(set(...))`, so the order of rows in `B1_Output_Params` and of blocks in the `_0` data files follows the hash
    seed Python draws for each process. The committed files and the #32 files were written under seeds no one
    recorded. (a) `run.py` gives every step one fixed seed (`run_settings.csv` `python_hash_seed`, 1 row, 1 code line)
    and `--reference` compares a data file by parameter and key when its bytes differ (about 30 lines): the next runs
    repeat their bytes, the #32 bytes stay out of reach, values are still compared in full. (b) Sort the lists in the
    24 runners: a change of model code the brief does not allow, and the bytes would still differ from #32. (c) Leave
    the seed random: no run would repeat another's bytes. Chosen: (a). Gates 1, 2 and 7 therefore fail in bytes and
    pass in values (REPORT).
21. When the register of the run is written. R5 reads `results/scenario_difference_register.csv`, which the command
    wrote after the Stage 3 hold and after `stage4_apply`; at check point b1 in a clean clone there was none, and the
    second proof run stopped there with 1,484 R5 FAIL. (a) `run.py` writes the register (tracked rows only at that
    point) before the b1 check (1 line). (b) R5 reads `config/scenarios/scenario_differences.csv` as well (about 4
    lines in `standard.py`, and two files read where the brief asks for the register of the run). Chosen: (a).
22. Side files the compile rewrites that nothing reads: `SelectedResults.csv` (written by glpsol from every model file
    at every solve, so the scenario that ends last wins) and `Blend_Shares_0.pickle` (written by two AFOLU runners with
    the scenarios of the run). (a) Leave them as the compile writes them and report them under gate 1 (0 lines). (b)
    `run.py` restores them from git after the compile (about 3 lines): the proof would then hide what the compile
    does. Chosen: (a).
23. The one published sector total that is a reference projection (JAM-LTS-p89, Jamaica waste 2050, the long-term
    strategy's own baseline outlook). The LAC_RULES_FIX2 comparison set it beside the NDC and LTS values; this job's
    table takes one scenario per row, and no model scenario is named "reference". (a) Its scenario is the base
    scenario (1 cell of the new input table, a value solved by the same run). (b) Leave the model value empty (0
    cells). (c) The LTS value, as the LAC_RULES_FIX2 column order would give (a policy scenario beside a baseline).
    Chosen: (a).
24. Duplicate rows in the runner output tables. A `<scenario>_0_Output.csv` can hold two rows for one emission and
    year (the second with AnnualEmissions 0, CR_AFOLU CO2E_ACCIONES). `sector_tables.py` keeps the first row, which
    carries the solved value; the CR_FIX job table kept the last (0). The GLPK output, when present, is read first.

## Other judgement calls

- Workbook metadata: openpyxl 3.1.2 sets the modified time of a workbook on every save and the zip entries carry the
  time of writing, so a workbook a run writes never keeps its bytes. The proof compares those workbooks cell by cell.
- Files a solver writes into a working folder (`SelectedResults.csv` of the GLPK model files, `cplex.log`) are moved
  into `workspace/<run>/solver_files/` when untracked, so a run leaves no new file at the root or in a model folder.
- `run.py check` and the stage steps run the suite as `python -I clewise/gates` (with -I, `-m clewise.gates` does not
  find the package).
- The record step stops the run when a table of `config/results/paper_tables.csv` is missing from `results/`.
- `#32`'s `rule_a_shares.csv` was written in its first pass, before the rule K fix took Guatemala PPCOA out of the
  rule, and its second pass did not write it again: its PPCOA `output_potential_pj` of 2025 and 2026 (13.9197) is the
  potential at the 2024 factor. The writer of this job gives the potential of the rule as coded (13.8761 and 13.8342).
  Every other cell of the table is equal.
- Numeric margins met in the moved modules, left where they are: `clewise/pipeline/stage4_apply.py` 9 (among them
  `FILE_DIGITS`, `PACE_TIE` and 1e-12 tests of a changed value), `scenario_rules.py` 5, `normal_hydrology.py` 3
  (`rule_a_capped`), `stage2_apply_v2.py` 3, `stage3_apply.py` 2, `solve.py` 2, `stage3_results.py` 1,
  `clewise/gates/` 12 (layers 4, results 3, standard 4, targets 1). New code uses `equal_rel_margin`; the rounding
  digits of the ported job writers (4, 6 and 9 decimals) are kept so the tables keep their values (`SHARE_DIGITS`,
  `CHECK_DIGITS`, `FILE_DIGITS`).

## Known-limitation candidates

- `areas/Jamaica/JAM_ENERGY/apply_ao_edits.py` finds the root as `parents[2]` and
  `areas/Ecuador/ECU_Energy/A1_Outputs/patch_ao_ecuador_hydro.py` imports `ao_safe_save` from the root: both are
  one-off edit scripts the command does not run; they need the new paths before they run again.
- B2 results creators of 26 model folders need the untracked module `local_dataset_creator_0`.
- `clewise/workbooks/ao_cost_repair_manager.py` writes to `_COST_REPAIR_OUTPUT` under the root by default (the old
  outputs are now in `tools/legacy/`).
- `docs/PIPELINE_WORKFLOW.md` (normal hydrology paragraph) still says the other plants take the normal shares of their
  groups after the history years; rule A replaced that in the plateau years. For the docs cleanup job.
- `tests/stage3_test.py` holds the six countries and model folders in code.
- `areas/Guatemala/GUA_AFOLU` is not in `config/gates/models.csv` and is not run by the command.
- The paper drafts build tables and figures from data no tracked writer gives: a GDP series per country (intensity
  indices, cost over GDP), costs of the sector models (CAPEX and OPEX of AFOLU, IPPU and waste), base-year inventory
  against the model (calibration table), and the input tables of the Data in Brief draft (population, fleet, activity
  data, emission factors). They are listed in `paper_tables_from_drafts.csv` of this job folder.

- `clewise/pipeline/stage4_run.py` takes the status and objective of a solve from the output file when `solve.py`
  fails, so an output left by an earlier solve is reported as the result of the failed one (met in the proof run,
  incident 3). Unchanged here (no result change); a later job could record the exit code as the status.

## Unchecked

- The #32 bytes of the data files, of `B1_Output_Params` and of `STAGE0_CHANGES_DETAIL.csv`: out of reach (choice
  20); checked by value and by rows instead.
- The B2 results creators and `areas/Guatemala/GUA_AFOLU` (not run).
- The `py -I run.py` path through `--reference` was met only with the #32 clone; the commands of the documents were
  read, not each run by hand, apart from `run.py test`, `run.py check` and `models_table.py --check`.
- The batch files of Stage 0 and Stage 3 (`run.py` does not call them): their two changed lines were read, not run.

## Incidents

1. First proof run (branch head after commits 1 to 3): Costa Rica compiled with its tables in another order than the
   committed and #32 files (same values). Cause and fix: choice 20. Stopped by its own process tree; fresh clone,
   second run.
2. Second run stopped at check point b1 with 1,484 R5 FAIL: no register of the run yet in a clean clone. Fix: choice
   21; rerun from `check_b1`.
3. Stopped at `stage4_apply`: the base check found 27 OPT and 5 LTSOPT limits of JAM_TRANSPORT not met. Cause:
   `stage4_run.py` called `solve.py` and `stage4_apply.py` at the root (missed by the path edits of commit 2, which
   looked for imports and folder names, not for script paths in a subprocess call); the three JAM_TRANSPORT base
   solves failed and the outputs of the B1 compile were read as theirs. Fix: the two scripts beside `stage4_run.py`
   (2 lines); rerun from `stage4_base`.
4. Stopped at `results`: `sector_tables.py` passed a string to the GLPK output reader, which takes a path (the dry
   run had read only CSV outputs). Fix: 1 line; rerun from `results`.
5. Stopped at `record`: the step listed missing paper tables before it wrote `run_record.csv`. Fix: write first (3
   lines moved); rerun of `record`.
6. Hand check of `published_totals_comparison.csv`: JAM-LTS-p89 without a model value (choice 23); rerun from
   `results`.
7. The session was interrupted once by an unrelated command and continued from PROGRESS.md.
