# REPORT LAC_RUN_GUARDS 20261212T073849Z

Draft pull request #34, branch `job/guards`, base `main`. Not marked ready, not merged.

## Commits

- A: lists built from sets are sorted, no hash seed
- B: compiled files in the order of their names, values unchanged
- C: side files that nothing reads are no longer tracked
- D: a solve counts only when it wrote an OPTIMAL output, else the run stops
- E: published energy totals compared with the model quantity of their kind
- F: GUA_AFOLU run by the command through its own scripts
- G: docs for the solve rule, no hash seed, kind scripts and the published energy totals
- H: results of the proof run from a clean clone of the branch
- I: job folder

Each title starts with `LAC_RUN_GUARDS`. Author luviga on every commit; no attribution or generated-with lines.

## Step 1: no hash seed

- Lines changed: 726 in 49 scripts (`changed_lines_step1.csv`, count per file): 724 in the A2 compilers and B1
  runners of the 24 rows of `config/gates/models.csv` (48 files), 2 in `areas/Guatemala/GUA_AFOLU/1_csv_generation.py`
  (GAPS choice 17). Five more lines in `clewise/gates/standard.py` (GAPS choice 3). The row `python_hash_seed` and the
  line of `run.py` that set it are gone.
- Gate 1a (`order_gate.csv`): two full compiles of the branch in two clean clones, with `PYTHONHASHSEED` 0 and 12345.
  4,902 compiled files (A2 and B1 tables, compiled data files of every model), all byte-equal. Pass. The seed 0
  compile ran in two parts (GAPS incident 1).
- Gate 1b: the 4,830 of them that Git tracks equal `main` by value (relative tolerance 1e-9). Pass. 46 of them
  changed their row order (commit B, one line per model in CHANGES); both compiles wrote those 46 with the same bytes.
- GUA_AFOLU (`gua_afolu_gate.csv`): the 126 tracked files of the model byte-equal under both seeds; 125 equal to
  `main` by value; the one other file is `SelectedResults.csv` (untracked in commit C).

## Step 2: side files

38 copies untracked (`git rm --cached`) and ignored by two patterns scoped to `areas/`: 20 `SelectedResults.csv`
and 18 `Blend_Shares_0.pickle`. Nothing reads them; the model files and the B1 runners write them on every run. The
copies under `_LAC_HUB/` and `tools/legacy/` stay tracked (GAPS choice 5).

## Step 3: the solve rule

A solve counts only when this call of the solver wrote an output whose status is OPTIMAL. Before any solver starts,
the output and conflict files of an earlier solve of the same output are deleted; a solver that cannot start, an exit
code that is not 0 or a status other than OPTIMAL makes `solve.py` exit 1 and stops the run with the model, scenario
and status. `stage4_run.py` records such a solve FAILED and exits 1; `run.py` stops on that exit. Each B1 runner and
each model of kind `scripts` needs one OPTIMAL glpsol solve with exit 0 for every scenario in `b1_solves.jsonl`.

| test | with the fix | with the four code files of commit A |
|---|---|---|
| a: old OPTIMAL output, solver cannot start | pass (output deleted, exit 1, FAILED row) | fail (old output kept, read as new) |
| b: infeasible model, GLPK | pass (exit 1) | fail (exit 0) |
| b: infeasible model, CPLEX | pass (exit 1) | fail (exit 0) |
| c: `stage4_run.py` with one failed solve | pass (FAILED record, empty objective, exit 1) | fail (exit None) |
| d: `run.py` Stage 4 step with one failed solve | pass (run stops) | fail (the run went on) |

All 11 tests of `tests/test_solve.py` pass with the fix; the five rule tests above fail without it.

## Step 4: published energy totals by kind

`inputs/scenarios/published_energy_totals.csv`, 22 rows. Kinds from the document pages (GAPS choices 11 and 12).
Model kt is the value of the proof run; hand check: the model quantity computed again from `paper_indicators.csv`
(levels: the value of the scenario in the year; cut: BAU minus the scenario in the year; cumulative cut: the sum of
the yearly cuts from `from_year` to the year), in `energy_totals_hand_check.csv`.

| value | kind | scenario, year | document | page | published kt | model kt | hand check |
|---|---|---|---|---|---|---|---|
| ECU-T020 | level | LTS 2035 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.102 | 39,200.0 | 31,042.6 | equal |
| ECU-T021 | level | LTS 2050 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.102 | 35,800.0 | 33,275.7 | equal |
| ECU-T022 | level | LTS 2070 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.102 | 33,900.0 |  | no model year |
| ECU-P105 | level | LTS 2018 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.101; p.102 | 38,400.0 |  | no model year |
| ECU-P106 | level | LTS 2035 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.101; p.102 | 39,200.0 | 31,042.6 | equal |
| ECU-P107 | level | LTS 2050 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.101; p.102 | 35,800.0 | 33,275.7 | equal |
| ECU-P108 | level | LTS 2070 | Ecuador PLANMICC, Plan Nacional de Mitigacion del Cambio Climatico (2024) | p.101; p.102 | 33,900.0 |  | no model year |
| GUA-T005 | cut against BAU | NDC 2035 | Guatemala NDC 3.0 (2026) | p.26; p.27; p.29 | 1,184.9 | 6,392.4 | equal; new kind |
| GUA-T006 | level | NDC 2035 | Guatemala NDC 3.0 (2026) | p.29 | 27,320.2 | 30,503.6 | equal |
| GUA-T007 | cumulative cut against BAU from 2026 | NDC 2035 | Guatemala NDC 3.0 (2026) | p.26; p.27 | 7,211.6 | 24,216.5 | equal; new kind |
| GUA-P028 | level | NDC 2035 | Guatemala NDC 3.0 (2026) | p.29 | 27,320.2 | 30,503.6 | equal |
| HON-T008 | cut against BAU | NDC 2030 | Honduras NDC 3.0 (2026) | p.25 | 2,519.1 | 2,091.6 | equal; new kind |
| HON-T009 | cut against BAU | NDC 2035 | Honduras NDC 3.0 (2026) | p.25 | 3,778.6 | 2,368.0 | equal; new kind |
| HON-T055 | level | NDC 2022 | Honduras NDC 3.0 (2026) | p.11 | 10,880.0 | 9,790.01 | equal |
| JAM-T017 | level | NDC 2030 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 5,800.0 | 4,826.75 | equal |
| JAM-T018 | level | NDC 2035 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 5,700.0 | 4,522.66 | equal |
| JAM-T019 | level | NDC 2030 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 5,500.0 | 4,826.75 | equal |
| JAM-T020 | level | NDC 2035 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 4,900.0 | 4,522.66 | equal |
| JAM-P004 | level | NDC 2030 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 5,800.0 | 4,826.75 | equal |
| JAM-P005 | level | NDC 2035 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 5,700.0 | 4,522.66 | equal |
| JAM-P006 | level | NDC 2030 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 5,500.0 | 4,826.75 | equal |
| JAM-P007 | level | NDC 2035 | Jamaica NDC 3.0, ICTU report (2025) | p.21 | 4,900.0 | 4,522.66 | equal |

Hand checks named in the brief: GUA-T005 6,392.4 kt, HON-T008 2,091.6 kt, HON-T009 2,368.0 kt, GUA-T007 24,216.5 kt
(sum of the yearly GUA_ENERGY NDC cuts 2026 to 2035), each equal to the table. Every row that stays `level` keeps its
model value of `main` (18 of 18; three of them, ECU 2018 and twice ECU 2070, have no model year, as on `main`). The 55 sector
rows are unchanged.

## Step 5: GUA_AFOLU in the command

Kind `scripts`, steps in `config/execution/model_scripts.csv`; `run.py` runs them in `compile_models` and checks
their solves as a B1 runner's. Objectives of the proof run, all OPTIMAL with glpsol:

| scenario | objective |
|---|---|
| BAU | 6,450.390903 |
| NDC | 6,515.149307 |
| LTS | 6,532.001161 |

`results/sector_emissions.csv` gains 105 rows: emission `co2e`, Mt CO2e, years 2016 to 2050, for BAU, NDC and LTS (35
each). Selected years:

| year | BAU | NDC | LTS |
|---|---|---|---|
| 2016 | 35.8360 | 35.8360 | 35.8360 |
| 2030 | 31.0544 | 26.4780 | 26.4780 |
| 2035 | 28.2840 | 19.6601 | 19.6601 |
| 2050 | 11.7277 | -0.9359 | -5.4816 |

`results/results_runs.csv` gains the three runs.

## Proof run

One run of `py -I run.py --reference-results <copy of main's results>` in a clean clone of the pushed branch (head:
commit G); exit 0.

- 7.1 git status after the compile: no compiled file, data file or side file changed. The one changed tracked file
  was `results/scenario_difference_register.csv`, written by the next step (0.3 s later) before the snapshot was
  taken; it is a result of the run and equal to `main` at the end (7.4). Pass.
- 7.2 check counts: every count equal to section 3 of the brief (`check_counts.csv`, 87 rows, 0 changed); 0 FAIL at
  every point; R5 0 at every point. Pass.
- 7.3 solves: all OPTIMAL. Pass.
- 7.4 reproduction (`reproduction_status.csv`): 21 tables, every compared row equal (largest difference 0); the
  differences are exactly the allowed ones. Pass.

### Check counts beside section 3

| point | section 3 | proof run |
|---|---|---|
| b1 | R8 93, S3 413, S6 514 WARN | R8 93, S3 413, S6 514 WARN |
| final | R8 73, S3 383, S6 510, X12 2 | R8 73, S3 383, S6 510, X12 2 |
| final_stage4 | R8 469, S3 2,338, S6 2,894, X12 2 | R8 469, S3 2,338, S6 2,894, X12 2 |
| results | X1 619, X3 16, X8 2, X12 18 | X1 619, X3 16, X8 2, X12 18 |
| FAIL, every point | 0 | 0 |
| R5, every point | 0 | 0 |

### Solves by status

| source | OPTIMAL | other |
|---|---|---|
| `results_runs.csv`, energy and transport runs | 119 | 0 |
| `results_runs.csv`, sector runs (GUA_AFOLU included) | 54 | 0 |
| solve.py log (tag S0 18, FINAL 116, other 3) | 137 | 0 |
| glpsol wrapper log (72 B1 runner solves, 3 GUA_AFOLU) | 75 | 0 |

### Reproduction against `main`

| table | rows on main | rows | equal | missing | added |
|---|---|---|---|---|---|
| `published_totals_comparison.csv` | 77 | 77 | 73 | 4 | 4 |
| `results_runs.csv` | 170 | 173 | 170 | 0 | 3 |
| `sector_emissions.csv` | 6,144 | 6,249 | 6,144 | 0 | 105 |
| the other 18 tables | as on main | as on main | all | 0 | 0 |

The 4 missing and 4 added rows of the comparison are the four energy rows with a new kind (the kind is part of the
row key). `run_record.csv` is compared on its numbers and is equal; its text differs in two rows (B1 solves counted
75 with GUA_AFOLU; the step list ends at `reproduction`, as the record step writes it before it is done). Outside the
reproduction table, the run rewrote `results/checks/<point>/provenance.csv` (b1, final, final_stage4) and
`results/stages/stage0/STAGE0_CHANGES_DETAIL.csv` with the same lines in the new row order, and the four stage
workbooks with every sheet equal cell by cell (commit H).

### Seconds per step

| step | seconds |
|---|---|
| compile_energy | 1,313.0 |
| compile_models | 3,318.2 |
| check_b1 | 13.0 |
| stage0 | 1,033.6 |
| stage1 | 46.7 |
| stage2 | 49.7 |
| stage3_apply | 75.2 |
| stage3_base | 314.7 |
| stage3_hold | 57.6 |
| check_final | 51.7 |
| stage3_policy | 737.2 |
| stage4_base | 54.9 |
| stage4_apply | 868.0 |
| check_final_stage4 | 87.9 |
| stage4_solves | 4,049.3 |
| results | 892.4 |
| check_results | 5.1 |
| reproduction | 9.2 |
| record | 1.5 |
| total | 12,980 (3 h 36 min) |

The reproduction step exits 1 when any table differs from the reference; the run records that and goes on, as on
`main`.

## Job gates

- Tests (`py -I run.py test`) at commit G: every suite passes but the two failures known on `main` (Stage 2 T9 soft,
  Stage 3 T1 without FINAL files); `models_table.py --check` exit 0.
- `git diff --check` (with `cr-at-eol`) on the branch: clean but 25 lines of the three GUA_AFOLU data files (GAPS).
- Diff scope: code, config rows, tests, docs; one new input table; compiled files in their new order (values equal);
  side files untracked; GUA_AFOLU compiled files rewritten by its sorted script (values equal); results of the proof
  run. No `OSeMOSYS_Model.txt`, `Long_Model.txt`, model workbook or input value changed.
- Author luviga on every commit; no attribution or generated-with lines; no em dash added.
