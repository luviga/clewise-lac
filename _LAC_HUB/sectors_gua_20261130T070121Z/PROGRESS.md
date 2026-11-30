# PROGRESS LAC_SECTORS_GUA 20261130T070121Z

- Setup done: clone, branch job/sectors-gua from origin/main (tree matches), base snapshot, job folder, scripts/gates copied.
- Step 0 (partial): tests pass (test_gates 35, test_ao_safe_save 5, test_ao_cost_repair_manager 4). Base snapshot compiled with its own scripts (IPPU, WASTE through A2 and B1; AFOLU 1_csv_generation running). Base compile of GUA_IPPU equals the tracked B1_Output_Params. Suite on the baseline from a scratch root (scripts/gua_suite.py base <base snapshot> --no-job): GUA_IPPU R5 48 FAIL, GUA_WASTE R5 78 FAIL, equal to #20 (work/gates_base).
- Step 1 (readings started): NDC 3.0 p.26 to p.29, p.33, Cuadro 22 and matrix PIUP-1 read; ENDBE pages 34, 35, 41, 45, 46, 50, 55, 58 rendered and read (third readings of GUA-T064 753 Mt and GUA-T065 1,236 Mt agree).
- Step 0 done in data: baseline solves (work/base_status_b1.csv, work/base_status_afolu.csv, emissions in work/base_emissions_*.csv). All 11 baseline scenarios OPTIMAL.
- Step 2 written: A2 compilers and B1 runners patched (scripts/gua_patch_code.py; runner history rule logs to Executables/history_identity_log.csv); workbooks renamed (scripts/gua_step2_names.py); A2/B1 folders NDP moved to NDC with git mv, NDPhigh and NDPlow removed with git rm, LTS folders copied from NDC; edited A2_Extra_Inputs staged so the run's git checkout keeps them.
- Steps 3 and 4 written (scripts/gua_step3_4.py): AFOLU history 172 cells to BAU, AFOLU penalties 1,155 cells to 0, IPPU cost rule 100 cells (BAU rows copied from NDC CapitalCost rows). WASTE and IPPU penalties already 0.
- Kigali HFC baseline found (Ozone Secretariat data table, 1,217,998 t CO2e, downloads/GUA_ozone_HFC_baseline.html). Model HFC quantity equals inventory emissions, not consumption: measure PIUP-1 is a check, not a load.
- Next: compile clone (check mode), solve, then step 5 (AFOLU deforestation measure load, scaling of AFOLU and IPPU NDC).
- Step 1 done: sources.csv, third_readings.csv, sector_targets.csv, endbe_reference.csv.
- Step 5 done: GUA_IPPU NDC factor 1.0802 (physical bound, unreachable); GUA_WASTE NDC factor 1 (no figure); GUA_AFOLU deforestation measure loaded and factor 4.8275 (met, work/secant_GUA_AFOLU.csv).
- Step 6 done: GUA_IPPU LTS 0.9967 (bound), GUA_WASTE LTS 1.1742 (bound), GUA_AFOLU LTS 2.0420 (met).
- Step 7 done: scenario_difference_register.csv (120 rows).
- Step 8 done: compile diff 3,520 explained, 0 unexplained; history 0; LTS vs NDC 0; names 0; 9 of 9 OPTIMAL; suite 0 FAIL; GUA_AFOLU checks pass; wording clean; tests pass.
- Step 9: commit 1 pushed, draft pull request #25 opened; commit 2 (job folder and sector_scaling_gua.csv) next.
