# PROGRESS LAC_SECTORS_HON 20261130T070115Z

Branch `job/sectors-hon` from `origin/main` (tree fe96f6a18be53df5af1f2eb693b26987d6e702c2, as the brief states).
Baseline snapshot: a copy of the three sector model folders outside the clone, made before any edit.
Clock note: times are read from `date -u` when written.

| time (UTC) | step | state | note |
|---|---|---|---|
| 2026-11-30T07:05Z | setup | done | clone, sparse cone, branch, job folder, scripts, machine.json excluded, base snapshot |
| 2026-11-30T07:30Z | step 0 | done | tests pass (35, 5, 4); base compile reproduces the tracked inputs (0 keys differ); 9 baseline scenarios OPTIMAL (work/base_solve.csv); suite on the baseline: FAIL counts equal the #20 counts |
| 2026-11-30T07:30Z | step 1 | readings done | NDC 3.0 p.25 prints a separate figure per sector; Tabla 2 p.24 gives the NDC's own sector BAU (linear projection of 2011-2020), a different inventory than the models (BTR): rule 1d; LTS 2025-2050 document of the SERNA library is a lead (CLG authors, unfilled foreword) |
| 2026-11-30T07:40Z | step 2 | done | patch_code.py, patch_code2.py (compilers, history rule in runners); step2_names.py (IPPU, WASTE NDCcond to NDC, NDCincond removed; AFOLU NDP deactivated until step 6; LTS rows); git mv / git rm of compiled folders |
| 2026-11-30T07:45Z | step 3 | done | EmissionsPenalty 0 everywhere (no change); hydrogen open in AFOLU (GAPS); AFOLU history differences are measure paths, no sourced BAU error |
| 2026-11-30T07:45Z | step 4 | done | cost_cells.csv: AFOLU 60, IPPU 185 + 50 x 2, WASTE 50 |
| 2026-11-30T07:55Z | step 5 IPPU, WASTE | done | measures (clinker, per capita waste, valorisation); f IPPU 1.2346 / 1.1158, WASTE 1.2971 / 1.0858; cuts met (0.0, 0.0, -0.015, +0.048 percent) |
| 2026-11-30T08:03Z | step 6 IPPU, WASTE | done | rule 4b written (360, 330 cells); LTS = NDC to 2035; history identity 0; all OPTIMAL |
| 2026-11-30T08:41Z | step 5 AFOLU | done | agriculture at its bound f 1.3443 (unreachable); land f 0.0372 / 0.0190 (cuts 0.0998, 0.0990 Mt against 0.0999, 0.0991) |
| 2026-11-30T08:41Z | step 6 AFOLU | done | rule 4a on agriculture and land rows (642 cells); NDP rows and compiled folders removed |
| 2026-11-30T08:41Z | step 5 AFOLU | redone | LULUCF on 4-decimal trial values: steps between levels, closest factors 0.0372 / 0.0224 kept (gaps +14.4, +15.0 percent) |
| 2026-11-30T09:45Z | step 7, 8 | done | register 445 rows; compile_diff 5,660 explained, 0 unexplained; history 0; LTS vs NDC to 2035 0; names 0; 9 of 9 OPTIMAL; suite 0 FAIL; tests pass; wording scan clean |
| 2026-11-30T09:45Z | step 9 | done | commit 1 (models), push, draft pull request #27; commit 2 (sector_scaling_hon.csv and this folder) |
