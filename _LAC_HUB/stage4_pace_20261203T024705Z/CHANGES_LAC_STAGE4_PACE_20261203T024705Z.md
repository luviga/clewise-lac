# CHANGES LAC_STAGE4_PACE 20261203T024705Z

Building pace of 2 December 2026, on #30 (branch `job/stage4-inputs`). The energy chain is not solved.

- `stage4_apply.py`: OPT rule 7 now writes, per power plant and year after `history_end_year`, the larger of the
  group's record and its pathway pace. New functions: `build_rate_groups` (the groups and records of the build rate
  table), `pace_view` and `pathway_builds` (the build each group needs in a FINAL file, the computation behind
  `pace_against_pathways.csv` of LAC_STAGE4_FIX), `pathway_pace` (the largest build over the `in_use` scenarios of
  the catalogue and every year after the first projection year), `group_limit` (record or pace, rounded up to the
  file's 6 decimals) and `build_rate_detail`. The computed set is renamed `record_or_pathway_pace`; the two guards
  are unchanged. `fmt` takes its digits from the new constant `FILE_DIGITS`.
- `config/scenarios/opt_limit_classes.csv`: row OPT7, `computed_set` `record_or_pathway_pace` and a basis that states
  the rule, the files it reads (the build rate table and the FINAL files of the `in_use` scenarios) and that the
  pace is computed every run and stored in no table.
- `config/scenarios/scenario_catalogue.csv`: the rule 7 sentence of the OPT row now reads "no plant group is built
  faster than the country's largest single-year addition on record, 2000 to 2024, or than its own BAU, NDC and LTS
  pathways build it, whichever is larger"; the LTSOPT row gains the same sentence inside its bracket.
- `PIPELINE_WORKFLOW.md`: item 7 of the OPT definition in the Stage 4 section states the new rule, the pathway pace
  and where it is computed.
- `test_stage4.py`: five tests on a synthetic root with BAU, NDC and LTS FINAL files: pace above record (the pace is
  written), record above pace (the record), no record with a pace (the pace), neither (no limit), and the first
  projection year left out. 13 tests in all.
- `_LAC_HUB/stage4_pace_20261203T024705Z/`: brief copy, PROGRESS, REPORT, GAPS, this file; the tables
  `opt_build_limits.csv`, `pace_limits_by_group.csv`, `pace_against_pathways.csv`, `build_rate_headroom.csv`,
  `build_rate_min_capacity.csv`, `compile_diff.csv`, `compile_diff_unexplained.csv`, `baseline_files.csv`,
  `scenario_difference_register.csv`, `glpsol_check_OPT_LTSOPT.csv`, `gate_counts.csv`; the suite results at `final`
  with `--stage4` (`gates_final`, without provenance); the job scripts in `scripts/`.

Not tracked: the 14 rebuilt OPT and LTSOPT data files (generated files stay out of git), the job's `work/` folder and
the baseline copy in the temporary folder.
