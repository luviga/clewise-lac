# PROGRESS LAC_STAGE4_INPUTS 20261201T233530Z

Branch `job/stage4-inputs` from `origin/main`. Job scripts in `scripts/` (machine.json stays out of git). Compiled and
FINAL data files of the head in the temporary folder `head` (not tracked).

| Step | State | Note |
|---|---|---|
| Setup | done | clone, branch, job folder, brief copy, scripts of the #28 job copied, machine.json excluded |
| 0 Tests and baseline | done | tests 41/5/4; 72 + 18 files translated; head suite b1 0 FAIL 5,346 WARN, final 0 FAIL 970 WARN, equal to merge check |
| 1 D1 no-limit reading | done | 264 CR_IPPU keys visible, all covered by the Costa Rica register |
| 2 D2 old scenario names | done | d2_counts.csv; 450 renamed checked, 780 retired |
| 3 D3 Dominican register | done | no Dominican key missing |
| 4 Merge check limitations | done | R7 missing folder FAIL, R1 counts, cost repair test under -I, workflow doc |
| 5 D4 comparison table | done | 86 rows |
| 6 Suite after Part A | done | 0 FAIL, counts equal to head |
| 7 Design | done | stage4_apply.py, tables, test_stage4.py |
| 8 OPT and LTS-OPT | done | gates pass in 7 models; 64 cost completeness findings |
| 9 Fuel prices high and low | done | gates pass; 42 case files translated |
| 10 Dry hydro year | done | factors, 21 case files translated, 0 static findings |
| 11 Suite, tests, pull request | done | suite 0 FAIL at b1 and final (--stage4); tests 46/5/4/5; 95 of 95 files translated; commits pushed; draft PR #30; temporary folder emptied except downloads |

Notes: step 0 suite at head runs from a worktree of origin/main (head code and config) with --data-dir pointing to the compiled files. Central fuel prices: per-country fuel_prices.csv of the six cost_src jobs (STEPS, CPS, NZE rows), written by cost_write_run (D4, D6) and fix_run (R3); WEO 2025 Table 2.3 p.109.
