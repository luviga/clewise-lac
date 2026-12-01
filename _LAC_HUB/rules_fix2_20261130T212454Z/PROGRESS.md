# PROGRESS LAC_RULES_FIX2 20261130T212454Z

Branch job/rules-fix of pull request #28. Scripts in `scripts/` (machine.json stays out of git). Head data, rounds and
the final data were kept in the temporary folder of the job (not tracked).

| Step | State | Note |
|---|---|---|
| Setup | done | job folder, brief, scripts, excludes |
| 0 Tests and baseline | done | tests 39/5/4 at the head; head compiled, 18 FINAL, 27 solves OPTIMAL; head suite 8 FAIL (R12) |
| 1 Restriction type by period | done | patch_runner_n4.py and n4b.py; R12 0 at b1 and final |
| 2 Energy caps removed | done | rows deleted, EMISSION_CAPS header only, 585 plant-years as the controller |
| 3 Check X4 | done | gates/results.py, tests, checks.csv, protocol |
| 4 Record defects | done | lts_ndc_cells.csv (738 cells), R5 wording, JAM_TRANSPORT cause in GAPS |
| 5 Sector factors to 1 | done | unscaled_cells.csv; RD_AFOLU balance fix (405 cells) |
| 6 LTS never above NDC | done | 48 label-years before, 0 after; lts_ndc_sector_cells.csv |
| 7 Comparison tables, registers | done | comparison, measures, tables deleted, registers, REPORT lines |
| 8 Gates | done | 0 FAIL at b1 and final; compile diff 0 unexplained; history 0; 27 OPTIMAL |
| 9 Pull request | done | commits 1 to 4 on #28, pushed, section "Fix of 30 November 2026" appended to the description |
