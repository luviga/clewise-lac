# PROGRESS LAC_SECTORS_CR_FIX (stamp 20261130T212450Z)

Clone on branch `job/sectors-cr`, head at the start: the head the brief names (#26), equal to `origin/job/sectors-cr`,
working tree clean. Temporary folder emptied of the original job's runs; the head's compiled tables
(B1_Output_Params of the three models) copied to `head/` there. Scripts reused from
`_LAC_HUB/sectors_cr_20261130T070101Z/scripts/` are copied unchanged into `scripts/` (same names); changed ones carry
new names (`fx_*.py`). `scripts/machine.json` stays out of git.

## Finished steps

- Setup.
- Step 0: tests pass (35, 5, 4); emissions_head.csv and scaling_cells_head.csv copied.
- Step 1: fx_scale.py (cr_scale2.py at factor 1) wrote the 450 CR_IPPU LTS cells of 2036 to 2050
  (unscaled_cells.csv; 405 equal the before column, 45 clinker cells follow rule 4a to 0.60). Dry reruns of every
  other model and mode change nothing (work/factor1_rerun.csv). Measure cells unchanged.
- Prepared (scripts written, not yet run on final results): fx_lts_ndc.py, fx_published.py, fx_targets_check.py,
  fx_checks.py; plan_table4_p34.csv and published_basis.csv. Step 5.1 search done: no reader of sector_scaling
  outside _LAC_HUB (main tree searched with git grep in the read-only full clone; this branch's checked-out files
  searched with grep).
- Step 2: compiled and solved (runs/step2): nine solves OPTIMAL; only CR_IPPU LTS compiled tables changed.
  SelectedResults.csv side files restored with git checkout.
- Step 3: rule N2 list empty (0 of 180 label-years above NDC after 2035); nothing changed;
  lts_ndc_emissions_check.csv written, lts_ndc_cells.csv header only.
- Step 4: published_totals_comparison.csv and sector_targets_check.csv (run step2).
- Step 5: table deleted (git rm); register regenerated (593 rows; no-limit skip removed, see GAPS); REPORT line added.
- Step 6 checks (fx_checks.py): history 0, LTS<>NDC to 2035 0, names 0, cost/penalty 0, measures 74 equal,
  unscaled 450 equal, compile diff 450, unexplained 0.
- LTS description cells of the three workbooks corrected (fx_desc.py); final compile and solve (runs/final):
  nine OPTIMAL, emissions identical to step 2; every check rerun on it; suite 0 FAIL, WARN counts equal to the head;
  tests pass; wording scan 0 hits.
- Outputs written: REPORT, GAPS, CHANGES. Next: step 7 (commits, push, pull request text).
