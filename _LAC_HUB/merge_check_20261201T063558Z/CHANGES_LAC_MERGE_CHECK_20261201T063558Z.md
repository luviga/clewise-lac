# CHANGES LAC_MERGE_CHECK 20261201T063558Z

File by file, what this pull request changes and why. No model input, compiler, runner, check or test changes.

## config/gates/models.csv

Rebuilt with `py -I gates/models_table.py` on the tree `main` will hold after #26, #25 and #27 are merged. Eight
rows change their `scenarios` column to `BAU|NDC|LTS` (base `BAU` unchanged): CR_AFOLU, CR_IPPU, CR_WASTE (were
`BAU|NDCincond|NDCcond|DCC`), GUA_IPPU, GUA_WASTE (were `BAU|NDP|NDPhigh|NDPlow`), HON_AFOLU (was `BAU|NDP|NDC`),
HON_IPPU, HON_WASTE (were `BAU|NDCincond|NDCcond`). No other row or column changes. The new lists are the scenarios
the Scenarios sheet of each model's `B1_Scenario_Config.xlsx` activates after the three sector pull requests, so the
suite checks the scenarios those models now compile. On this branch alone the table is ahead of the model folders,
so `test_gates.py` (test_models_table_is_current) fails until #26, #25 and #27 are merged.

## _LAC_HUB/merge_check_20261201T063558Z/BRIEF_LAC_MERGE_CHECK.md

Copy of the brief this job carried out, kept with its outputs as every job folder does.

## _LAC_HUB/merge_check_20261201T063558Z/REPORT_LAC_MERGE_CHECK_20261201T063558Z.md

Results of the merge check: the merged tree of `main` with #26, #25 and #27, the eight table rows before and after,
the copied data files, suite FAIL and WARN totals at `b1` and `final` against the baselines of each pull request,
the three counts that moved and their cause, the R1 unchecked and D1 counts, and the test counts.

## _LAC_HUB/merge_check_20261201T063558Z/GAPS_LAC_MERGE_CHECK_20261201T063558Z.md

Judgement calls and their reasons, known-limitation candidates, what was left unchecked and the incidents of the job.

## _LAC_HUB/merge_check_20261201T063558Z/CHANGES_LAC_MERGE_CHECK_20261201T063558Z.md

This file; also the body of the pull request.

## _LAC_HUB/merge_check_20261201T063558Z/source_files.csv

The 90 compiled data files the suite read (72 at `b1`, 18 at `final`), with the job clone each came from, its size,
last write time and SHA-256 in the source and in the copy. Git ignores the data files themselves, so this table is
the record of what the suite checked.

## _LAC_HUB/merge_check_20261201T063558Z/gate_counts.csv

Rows of the suite results by point, check, class and model, with the count at the baseline (the job's own
`gate_counts.csv` of #28, #26, #25 or #27), the count on the merged tree, whether they are equal, and the pull request
the model belongs to.

## _LAC_HUB/merge_check_20261201T063558Z/gates_b1/gate_summary.csv and gate_results.csv

Suite output at `b1` on all 24 models of the rebuilt table: 0 FAIL, 5,346 WARN. Written by the suite; the suite
never reads these names from job folders.

## _LAC_HUB/merge_check_20261201T063558Z/gates_final/gate_summary.csv and gate_results.csv

Suite output at `final` on the six energy models: 0 FAIL, 970 WARN. Written by the suite, as above.
