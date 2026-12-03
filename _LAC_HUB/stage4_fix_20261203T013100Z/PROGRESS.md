# PROGRESS LAC_STAGE4_FIX 20261203T013100Z

Branch `job/stage4-inputs` of #30, on top of its head (four commits of LAC_STAGE4_INPUTS). Job scripts in `scripts/`
(machine.json stays out of git). Baseline data files in the temporary folder `head` (not tracked).

| Step | State | Note |
|---|---|---|
| Setup | done | clone clean at the #30 head, origin equal; job folder, brief copy, scripts of the #30 job copied, untracked files excluded |
| 0 Tests and baseline | done | tests 46/5/4/5 pass; 72 + 18 + 77 files copied with SHA-256 (baseline_files.csv); suite b1 0 FAIL 5,346 WARN; final --stage4 0 FAIL 4,732 WARN |
| 1 Guatemala emission factors | done | three cells swapped (IPCC 2006 Vol 2 Table 2.2); gate: 84 files identical, 6 GUA files differ only in the 99 Guatemala keys; DIST_GSL NDC/LTS within 4-decimal rounding; flex fuel years listed |
| 2 OPT rules as data | done | rows OPT2, OPT3, OPT6a, OPT6b, OPT7; rule 2 20 plants (9 change), rule 3 15, rule 6 43 + 41; R13 0 findings; tables written |
| 3 Build limits | done | 50 rows, six countries, 2000-2024; HON solar 388.0 MW 2015; DR PPPVTHYD added to solar; every open plant in one group; headroom 0 findings; pace 467 group-years above record |
| 4 Dry hydro factors | done | mid-year capacity; dry_hydro_factors.csv regenerated, all six within 0.002 of the brief's values |
| 5 Dry hydro case rule | done | 21 files, 6,333 limit cells; P1-P4 0 findings |
| 6 Rebuild and gates | done | 77 Stage 4 files rebuilt; compile_diff 0 unexplained; OPT, LTSOPT, case gates pass; suite b1 0 FAIL 5,346 WARN, final --stage4 0 FAIL 4,726 WARN; tests 48/8/4/5; glpsol --check 95 of 95 translated |
| 7 Pull request | done | four commits on job/stage4-inputs, pushed; PR body of #30 gains the section Fix of 2 December 2026; PR stays draft |
