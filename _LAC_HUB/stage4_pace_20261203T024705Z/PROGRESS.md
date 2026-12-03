# PROGRESS LAC_STAGE4_PACE 20261203T024705Z

Branch `job/stage4-inputs` of #30, on top of its head (commits of LAC_STAGE4_INPUTS and LAC_STAGE4_FIX). Job scripts in
`scripts/` (machine.json stays out of git). Baseline data files in the temporary folder `head` (not tracked).

| Step | State | Note |
|---|---|---|
| Setup | done | clone clean at the #30 head, origin equal; job folder, brief copy, scripts of LAC_STAGE4_FIX copied, untracked files excluded |
| 0 Tests and baseline | done | tests 48/8/5/4 pass; 18 FINAL + 77 Stage 4 files copied with SHA-256 (baseline_files.csv), none missing; head suite counts from LAC_STAGE4_FIX: b1 0 FAIL 5,346 WARN, final --stage4 0 FAIL 4,726 WARN |
| 1 The rule | done | pathway pace functions in stage4_apply.py; OPT7 row (computed set record_or_pathway_pace); 5 new tests (13 pass); catalogue OPT and LTSOPT rows and PIPELINE_WORKFLOW.md item 7 reworded |
| 2 Rebuild and tables | done | 14 OPT and LTSOPT files rebuilt; 2,873 build limit keys (record 1,580, pathway 1,292, committed build 1); pace table equals LAC_STAGE4_FIX in all 4,035 rows; 0 group-years after 2025 above the new limit; headroom 0 findings |
| 3 Gates | done | compile_diff 0 unexplained (83 byte-identical, 12 only build limits); no limit below the head; GUA PPNGS and RD PPDBGS gained a limit; 12 section 3 values within 0.001; suite final --stage4 0 FAIL 4,726 WARN after this job's register (first run 2 R5 FAIL); tests 48/13/5/4; models_table --check 0; glpsol --check 14 of 14 translated |
| 4 Pull request | done | two commits on job/stage4-inputs (rule, row, tests and wording; job folder), pushed; PR body of #30 gains the section Building pace of 2 December 2026; PR stays draft; temporary folder emptied except downloads |
