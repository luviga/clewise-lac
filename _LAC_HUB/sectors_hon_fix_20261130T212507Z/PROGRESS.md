# PROGRESS LAC_SECTORS_HON_FIX 20261130T212507Z

Branch `job/sectors-hon`, draft pull request #27, head at the start as the brief names it (clone clean, origin at the
same commit). Times are read from `date -u` when written.

| time (UTC) | step | state | note |
|---|---|---|---|
| 2026-11-30T21:25Z | setup | done | stamp, job folder, brief and scripts copied, machine.json excluded; temporary folder emptied except the original job's unscaled NDC tables (kept as `keep_unscaled`); head compiled tables copied to `head` |
| 2026-11-30T21:40Z | step 0 | done | tests pass (35, 5, 4); `emissions_head.csv`, `scaling_cells_head.csv` copied |
| 2026-11-30T21:55Z | step 1.1, 1.2 | written | `scripts/unscale.py`: 2,604 cells back to the model value (AFOLU 1,517, IPPU 735, WASTE 352; 11 WASTE cells keep the model value where the factor 1 recomputation differs by the 4-decimal rounding); workbooks saved; compile running |
| 2026-11-30T22:05Z | step 1 | done | compiled NDC equals the model value in every key (0 differing keys in the three models); LTS equals NDC through 2035 (0 keys); LTS after 2035 rebuilt with no factor (`scripts/step6_lts_fix.py`: IPPU 315, WASTE 150, AFOLU 564 cells, of which 314 return to the NDC value) |
| 2026-11-30T22:10Z | step 2 | running | recompile and nine solves in the background |
| 2026-11-30T22:20Z | step 2 | done | nine solves OPTIMAL at the model's own level; no fix needed |
| 2026-11-30T22:22Z | step 3 | written | LTS above NDC after 2035: HON_IPPU CO2e_IPPU 2036-2050, HON_AFOLU CO2e_LULUCF_FERMEN 2036-2039; step 3.3 wrote 315 IPPU cells (HFC demands and limits, whole groups) and 8 AFOLU cells (enteric fermentation factors of GA_LEC, GA_CAR); recompile and solve running |
| 2026-11-30T22:25Z | step 5.1 | done | no reader of the scaling table outside `_LAC_HUB/` (checked-out cone and GitHub code search of main); `git rm` done |
| 2026-11-30T22:25Z | step 5.4 | traced | 330 EmissionsPenalty rows of `_LAC_HUB/align_20261124T021708Z/value_register.csv` name NDCcond and NDCincond; 6 as at the baseline |
| 2026-11-30T23:00Z | step 3 | done | 0 label-years where LTS exceeds NDC after 2035 after the recompile; nine solves OPTIMAL |
| 2026-11-30T23:10Z | steps 4, 5 | done | comparison table, measure checks (0 differing), register regenerated (448 rows), REPORT line added |
| 2026-11-30T23:20Z | step 6 | done | gates pass: compile diff 3,594 explained, 0 unexplained, BAU 0; suite 0 FAIL; tests pass; hygiene clean |
| 2026-11-30T23:30Z | step 7 | done | commit 1 (models), commit 2 (table removed, register, REPORT line, this folder), pushed; #27 stays a draft, its description has the section "Fix of 30 November 2026"; temporary files left (GAPS section 4) |
