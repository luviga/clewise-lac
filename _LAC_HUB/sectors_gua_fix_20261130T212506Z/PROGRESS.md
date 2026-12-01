# PROGRESS LAC_SECTORS_GUA_FIX 20261130T212506Z

- Setup done: clone clean at the head of #25, branch job/sectors-gua equal to origin; job folder created, brief copied; tmp folder emptied of old runs (the pre-scaling copies pre_scaling/ and afolu_pre_scaling/ kept as inputs); head tables copied to the tmp folder head/.
- Step 0 done: test_gates 35 PASS, test_ao_safe_save 5 PASS, test_ao_cost_repair_manager 4 OK (run without -I, which in Python 3.12 drops the script folder from the import path); emissions_head.csv and scaling_cells_head.csv copied.
- Step 1 done: scripts/fix_unscale.py wrote 2,510 cells (GUA_IPPU 624, GUA_WASTE 676, GUA_AFOLU 1,210), exactly the cells of scaling_cells_head.csv; every NDC cell back to the pre-scaling value; LTS through 2035 equal to NDC, after 2035 rule 4b (IPPU, WASTE) or 4a (AFOLU) with no factor; no value below 0. Raw table work/unscaled_cells_raw.csv. fix_cells_check.py: 0 cells off, 52 measure cells at their published values.
- Step 2 done: compiled (IPPU, WASTE check mode; AFOLU with its own generate, solve, append scripts), 18 unchanged side files restored plus the reordered BAU data file of GUA_AFOLU (work/restored_files.csv); nine solves OPTIMAL (work/solve1_status.csv, work/solve1_emissions.csv); no fix needed.
- Step 3 started: 32 label-years with LTS above NDC (AFOLU 2036-2038, IPPU 2036-2049, WASTE 2036-2050; work/lts_ndc_check_solve1.csv).
- Step 3 done: fix_lts_ndc.py values wrote 589 LTS cells (IPPU 165, WASTE 390, AFOLU 34; lts_ndc_cells.csv); recompiled and solved: nine OPTIMAL, 0 label-years above NDC (lts_ndc_emissions_check.csv); step 3.4 not needed.
- Step 5.1 done: no reader of sector_scaling_gua.csv in 1,081 code, config, doc and table files outside _LAC_HUB (blobs fetched) nor in the GitHub code index of main; table removed with git rm.
- Step 4 done: published_totals_comparison.csv (11 rows) and sector_targets_check.csv (measures and checks) by fix_published.py.
- Step 5 done: register regenerated (120 rows), REPORT line added to the original job's REPORT.
- Step 6 done: every gate passes (compile diff 2,041 explained, 0 unexplained, 0 in BAU; history 0; LTS vs NDC through 2035 0; penalties and costs 0 findings; names 0; cells 0 off; suite 0 FAIL, 18 WARN; GUA_AFOLU checks pass; tests pass; wording clean). REPORT, GAPS, CHANGES written.
- Step 7: commit 1 made (models); commit 2 (table deletion, register, REPORT line, job folder) and push next.
