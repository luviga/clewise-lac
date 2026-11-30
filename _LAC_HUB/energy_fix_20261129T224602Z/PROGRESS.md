# PROGRESS of LAC_ENERGY_FIX (stamp 20261129T224602Z)

Clone of the repository, branch `job/energy-fix` from `origin/main` at #20. Start check: tree of `origin/main`
equals the tree the brief names. Scripts in `scripts/`; workbook edits through `scripts/wb_edit.py` (ao_safe_save,
Excel lock) with every edit in `value_register.csv`. A-O workbook edits are staged in git (the compile driver
restores A1_Outputs from the index). Parallel sector jobs (clw_sec_ecu, clw_sec_dr) run on this machine.

| Step | State | Note |
|---|---|---|
| Setup | done | job folder, brief, #20 scripts and machine.json copied (machine.json, downloads, stage_logs excluded from git) |
| 0 Tests | done | test_gates.py, test_ao_safe_save.py, test_ao_cost_repair_manager.py pass with TMP set to the temporary folder |
| 0 Baseline | done | scripts/baseline.py; 42 files in the baseline folder; suite from a clean worktree of origin/main: counts equal #20 for the seven models at b1 and final (work/gates_base) |
| 1 Long-term documents | done | lts_search.csv, third_readings.csv |
| 2 Tech_Adoption | done | step2_tech_adoption.py, patch_hon_runner.py, yaml; step2_remove_stored_rows.py (110 stored Electrical rows removed) |
| 3 Blends | done | blend_shares.csv, biofuel_prices.csv, lac_tables.apply_blend_rules, patch_blends.py, crlf_fix.py |
| 4 Storage | done | step4_storage.py (HON, JAM STOELE; CR PP_SPV_DG), step4_cr_storage.py (CR STOELE added), patch_cr_writer.py, patch_jam_writer.py, Stage 3 capacity-target rule |
| 5 Distances | done | step5_distances.py; R9 and the compile diff confirm the four distances |
| 6 History | done | 6.1 step6_cr_history.py; 6.2 every case a known-limitation candidate (GAPS); 6.3 step6_jam_rail.py |
| 7 Values to solver | done | CR DiscountRate from B1_Default_Param.xlsx; Ecuador emission factor digits (R1 passes for Ecuador); step7_discount.py |
| 8 Scenario folders | done | step8_scenarios.py; JAM_TRANSPORT runner: B1 folder created, policy-only ratios 0 in history (R4 passes) |
| 9 Caps and builds | done | step9_config.py, stage3_apply rules, caps from results with r of scenario_values; Honduras r = 0.40 (hon_r_search.py); register_tables.py; scenario_difference_register.csv |
| 10 Checks | done | gates/targets.py (R6, R9, R10), tests (35 pass) |
| 11 Origins | done (time box) | config/gates/runner_rules.csv and the R7 fallback |
| 12 Gates | done | 0 FAIL at b1 and final, R4 0 at final; compile_diff_unexplained.csv empty; history identical; LTS = NDC through 2035; tests pass; diff check, size, em dash and attribution checks clean |
| 13 Pull request | done | four commits, draft #22 (not ready, not merged); temporary folder not emptied (GAPS) |
