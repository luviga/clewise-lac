# GAPS LAC_RUN_FIX 20261207T045249Z

## Judgement calls

- **Python and harness.** As LAC_RUN: the Anaconda Python of the machine file for every pipeline step, `-I` for the job
  scripts, the suite as `python -I gates ...`; the LAC_RUN harness copied to `scripts/` (machine file untracked).
- **Where the start-year rule acts (step 2.3).** The suite must find R14 clean at the b1 point, and the b1 point reads
  the compiled files as the runners print them (S0 compares them with `B1_Output_Params`). So the rule acts in the
  seven B1 runners, before they print (`lac_tables.apply_start_year_rule`), as the brief's "runners' copy of BAU
  history". `scenario_rules.py` and `stage3_apply.py` hold the same rule on the compiled and the FINAL files. The rule
  covers every year up to the start year, history included, so R4 at b1 is clean too.
- **Measure lines (step 2.3).** The vehicle adoption and mode shift lines of a policy scenario start at the start year
  at the earliest (`lac_tables.policy_start_year` on the workbook's `y_ini`), anchored on the BAU share of that year;
  the biofuel blend lines start at the start year from the BAU share (`lac_tables.blend_shares`). A first compile also
  moved the runners' `Initial_Year_of_Uncertainty` to the start year, but the runners use that year for BAU too (the
  transport capacity they leave open after it), so BAU changed in 2026 (RD 29, HON 15, GUA 11, JAM_TRANSPORT 14 keys).
  That change was taken back: the stylised demand and transport measures whose curve starts at the workbook year 2025
  are cut to BAU through 2026 by the copy rule and join their own curve in 2027 (see For the Discussion).
- **Stage 1 and the cutoff year.** The Stage 1 policy rule already copies the BAU shares through `cutoff_year` (2026,
  equal to the start year) and starts the renewable target line there from the BAU share; it reads `cutoff_year`, a
  table value, and was left unchanged. `trend_start_year` is only a printed trend of Stage 2; no line starts there.
- **LTS equals NDC.** After the restart of the lines, the LTS workbook's 2035 adoption milestones (set by an earlier job
  equal to the NDC line of that time) no longer met the new NDC line (R12, 33 FAIL in compile round 3). The runners'
  start-year rule now also copies NDC into LTS after the start year through `lts_equals_ndc_until`, the rule of
  30 November the brief keeps ("LTS stays equal to NDC through lts_equals_ndc_until").
- **Defaults of the copy rule.** A row the base lacks takes the default the data file declares; the runners write the
  integer part of a default that is not negative (B1_Default_Param 0.0001 is written 0), so the rule uses that value
  (R14, Guatemala TRANE6NOMOT CapitalCost, compile round 2).
- **Start year exceptions (step 2.2).** One group kept: Guatemala NDC and LTS, ethanol E10 started in 2026 (GUA-T014,
  NDC 3.0 p.46), on the 2026 keys the blend rule writes (gasoline supply cost and emission factors, 8 rows). The 2025
  value of that line (an interpolation) went back to BAU. Ecuador's blend rows of 2025 and 2026 are in every
  scenario, BAU included, so they make no difference; Costa Rica's ethanol is dated 2027 by its source. The two
  Costa Rica rows of 2027 in `scenario_values.csv` are after the start year.
- **Register rows of the restarted lines.** 23 cells of Costa Rica and JAM_TRANSPORT NDC and LTS that were equal to
  BAU now differ by little after the start year (the lines start from the BAU share of 2026). They have rows in this
  job's `scenario_difference_register.csv` (`scripts/base_register.py`, from the R5 findings), as each job registers
  its differences.
- **compile_vs_before.csv.** Both sides with `scenario_rules.py` applied (LAC_RUN's compiled files were left that way
  by its Stage 0; this job's were copied to the tmp folder and the rules applied there). No BAU key and no history key
  differs. NDC and LTS differ in 2025 and 2026 (start year) and after 2026 (category "line restart"): the restarted
  lines up to the next published or configured value (2029 before the 2030 milestones, up to 2049 where the next
  value is 2050), and in ECU and JAM_ENERGY LTS the power plant limits of 2027 to 2035 that now equal NDC (Stage 3
  writes those again). Four compile rounds were needed (see Incidents); the last is the one in the tables.
- **Step 3 rule (the generation the controller shares multiply).** The cause of the unused production and of the
  Guatemala join was found in the multiplier, not in a published or history value: the controller holds the
  anchor-year mix (distributed plants, imports) and multiplied it by the plant generation of the Stage 0 solve, which
  moves output between grid plants, distributed plants and imports and carries the network losses of its own mix. The
  rule (Stage 0 measures the delivered electricity and the delivery factor of each plant; Stage 2 sizes the plant
  generation so the controller shares deliver the plant need) holds the non-plant supply (imports, a backstop) at its
  anchor-year share of delivered electricity: an assumption of the rule, stated in `stage0_collect_outputs.py`. A
  first form kept frozen output and committed builds fixed and scaled the other plants; it moved the implied
  renewable share off the published targets (R9 FAIL at the final point: ECU LTS 2050, GUA NDC and LTS 2035) and was
  replaced by one factor for every plant of the year, which keeps the controller shares exactly.
- **X10 and money.** A cumulated discounted cost passes 99,999 M US$ (RD), so X10 leaves money out (columns ending in
  `_musd`, indicators in M US$); the no-limit value is a limit in PJ or GW.
- **OPT and LTS-OPT details.** A released lower value above the base value is capped at the base value (a release
  never tightens), so the solved base meets every released floor. Rule 2 never writes a maximum capacity below the
  solved base capacity (base-check found HON PPNGS built in BAU for the reserve margin and CR PWRSUG with free capacity
  99,999 and no activity). Every limit written from a solved value (rule 8 build limits, the rule 7 base term, the rule
  2 floor, the LTS-OPT emission limits) is `stage4_apply.solved_ceiling`: the solved value raised by the larger of half
  a printed unit and `solver_abs_tol`, rounded up at the sixth significant digit. The brief says "rounded up at the
  sixth significant digit"; without the raise CR and RD OPT were infeasible (see Incidents).
- **LTS-OPT emission limit in every year.** The brief's step 4.5 writes the limit after the start year only. Solved
  that way, LTS-OPT moved emissions into the years without a limit (Ecuador about 22,000 kt a year above BAU in 2021 to
  2026, Jamaica 860,959 kt in 2023, smaller moves in CR and RD; X6, X8 and X10 failed on them). The cause lies in the
  step 4.5 rule, so it was fixed once: the limit holds in every year (the solved LTS emissions, with the margin above),
  and the seven LTS-OPT files were written and solved again. R14 and R4 leave that limit out, as they leave out the
  rule 8 build limits.
- **Suite changes found by the Stage 4 files.** R4 leaves out the rule 8 build limits and the LTS-OPT emission limit
  (history years of OPT, LTS-OPT and their cases); R13 reads LTSOPT against LTS (its base since D3); P1 does not raise
  a floor for a shortfall below `p1_raise_rel_tol` (1e-5 of the requirement; ASSUMPTION row) and never for a
  technology that charges or discharges storage. Without the last change P1 failed on Costa Rica OPT 2024: with the
  history build limits at the solved values, a shortfall of the order of the printed digits made the propagation force
  the lossy storage route and reach a 0.5 PJ gap; base-check had proven the solved BAU a solution of the file.
- **base_feasibility_check.csv** lists every checked key that fails or differs from the base file (14,609 rows, all
  met); the keys equal to the base file are checked and counted (per file in REPORT).
- **ltsopt-limits step.** `stage4_apply.py ltsopt` writes the LTS-OPT limits with the file, from the solved LTS output;
  the `ltsopt-limits` step of `stage4_run.py` stays (it writes the same limits again) and was not run.
- **Tracked compile outputs.** The runners rewrite their tracked `B1_Output_Params`. The 90 NDC and LTS tables (changed
  by the start-year rule) and the Guatemala and Honduras `Blend_Shares_0.pickle` are in commit 3 with the stage
  outputs; the 3 BAU tables (equal by key) and two `SelectedResults.csv` were restored.
- **stage3_test T3 and T4.** They report the NDC and LTS power plant keys of 2025 and 2026 (sample in the log): the
  test compares each FINAL file with the controller row of its own scenario, and the start-year rule writes the BAU
  values there. Left as is (outside the diff scope).
- **Pull request body.** CHANGES without its title line, appended to the LAC_RUN body as section LAC_RUN_FIX; the
  generated-with line of the LAC_RUN body removed and none added.
- **Job folder in git.** The stage logs (compile copies of the data files, about 340 MB, and run logs with machine
  paths) stay out of git; the tables, gate folders, reports and scripts are committed.

## Known-limitation candidates

- **Equal-cost routes** (`equal_cost_routes.csv`, 86 pairs: RD 67, ECU 8, GUA 8, JAM 2, CR 1): two technologies make the
  same fuel at the same costs in every year with different emission factors, so the solver may split between them
  freely and move emissions at equal objective. The two-solver difference of RD (0.298 Mt CO2e_sources in 2030) is
  explained to the digit by DIST_COA against PRO_COA (imported coal booked on CO2e_sources, domestic coal on
  CO2e_FUG), not by crude (`rd_two_solver_explained.csv`). Proposed fix per pair: book both routes on the same label
  with the factor of their fuel, or give the domestic route its sourced cost, or hold the split at the history share
  with a published source; for supply pairs that differ only in the label (most RD pairs), the same label.
- **Perfect foresight through the start year** (`gates/results.py` X6; 53 FAIL rows): with identical inputs through 2026
  (R14 clean), a scenario invests and dispatches differently in 2025 and 2026 because it sees its later years: ECU NDC
  and LTS +284 kt in 2025 (less fuel-supply capital, more imported fuel booked on CO2e_sources), RD NDC, LTS, OPT and
  LTSOPT renewable share +1 percent (earlier vehicle purchases, more solar), JAM OPT renewable share 0.100 against
  0.101, and the cases on BAU, NDC, LTS and OPT. A rule that holds the decisions of every scenario through the start
  year at the solved BAU (as OPT rule 8 does for builds) would close it; it needs a decision.
- **Costa Rica 2027 and 2036** (X8): CR LTS falls 14.8 percent into 2027 (the published renewable share 0.95 dated
  2027 meets the BAU share 0.894 of 2026) and 17.3 percent into 2036 (the emission cap release of `cap_start_year`,
  Stage 3 rule); CR LTSOPT adds its 2027 release to the LTS step (18.0 percent).
- **Jamaica NDC and LTS unused electricity** (X9, 2034 to 2046, up to 2.25 percent): not forced by the activity floors
  (the floors give exactly what the network uses); the solve produces more renewable electricity than it uses to
  meet the renewable production target while the fossil plants are held by their pins (Stage 3 renewable rule).
- **Upper limits in OPT and LTS-OPT** are released at once after the start year (brief, step 4.2); only the floors fall
  gradually. Where upper pins held the mix more than the floors, the first free year can still move more than one
  fifteenth.
- `stage0_run.py` and the `stage3_test.py` start-year view: stage3_test compares NDC and LTS keys of 2025 and 2026 with
  their own controller rows (see Judgement calls).
- The `stage_runner.py` of the harness still puts the tracked batch bytes back before the Stage 0 solves; with step 6
  this is a no-op.

## For the Discussion

- **Join steps that are data** (`join_steps.csv`): BAU 2024 to 2025 by plant group after this run. The larger ones:
  ECU bioenergy 1.8 to 6.0 PJ and natural gas 4.0 to 6.7 PJ (Stage 1 anchor share of 2024 times the 2025 plant
  generation, against a 2024 history that ran those plants less), RD oil products +22.8 percent, GUA coal +14.5
  percent, HON wind +36 percent and solar +26 percent, JAM oil products +24 percent and wind -28 percent: each is the
  history share of 2024 (`STAGE0_RECOMMENDED_SHARES.csv`) applied to the plant generation of 2025, or a Stage 2 frozen
  output override where `join_steps.csv` names one. The step 3 rule fixed the total (Guatemala BAU plants 43.5 to 46.6
  PJ, +7.1 percent, against +18.7 in LAC_RUN); the mix of the first projection year is a history share.
- **Stylised measures that start in 2025** (workbook `Initial_Year_of_Uncertainty` 2025, CR 2026): cut to BAU through
  2026, they join their own curve in 2027 with two years of change at once. Moving that year by rule changes BAU
  (the runners share it); a workbook change of one cell per model would do it (not made: the brief allows a workbook
  only where step 2.3 cannot be done by rule, and the rule does hold the start year).
- **Published values dated at the start year plus one** (Costa Rica renewable share 0.95 and ethanol in 2027): a step
  in 2027 that no rule may smooth without moving a published value.
- **LTS-OPT definition.** Holding the LTS emissions in every year makes LTS-OPT equal to LTS through 2026 in emissions,
  as D1 wants; a decision could instead tie the limit to the start year only and close the earlier years another way.

## Left unchecked

- The sector models (out of scope).
- The cases on LTS-OPT (not in the run order).
- `ltsopt_limits_check.csv` compares the limits after the start year with the solved LTS; the limits up to the start
  year are written by the same function and proven by base-check.
- No GLPK solve of a Stage 4 file; the two-solver test was not repeated (brief).
- Whether the stylised measure kinks in 2027 matter for the papers: they are within X8 everywhere but Costa Rica.

## Incidents

- **Four compile rounds** (about 23 minutes each): round 1 changed BAU through `Initial_Year_of_Uncertainty`; round 2
  had R12 33 and R14 2; round 3 had R12 33 (LTS milestones); round 4 is clean. The logs of rounds 1 to 3 stay in
  `stage_logs/compile_round*` (untracked).
- **Stage 2 and Stage 3 apply ran twice**: the suite gate between apply and solve stopped the first run (R9, 3 FAIL)
  before any Stage 3 solve; Stage 2 was fixed and the stages run again from Stage 2.
- **Stage 4 first suite run failed** (714 FAIL: R4 on rule 8 keys, R13, P1) and the first base-check failed (rule 2,
  print rounding): fixed in the suite and in rule 2 before any Stage 4 solve.
- **Stage 4 solves stopped**: CR and RD OPT came back infeasible (UNDEFINED, CPLEX conflict on PWRDSL 2026 and
  PPICEGASFOI 2024: the floor needed 0.00002 PJ more than the build limits allowed; the solved BAU meets it only within
  the solver's tolerance). The run was stopped by process number (three solves in progress), the margin
  `solved_ceiling` added, the Stage 4 inputs written again and all Stage 4 solves run again (`solve_log.csv`, column
  `run`: stopped).
- **LTS-OPT solved twice** (see Judgement calls): the first seven solves are in `solve_log.csv` with run
  `first LTS-OPT`.
- **Clock.** `date -u` and the logged times drift; the times in the logs are those of the machine.
- **Temporary folder.** The job tmp folder holds the LAC_RUN data files, the compiled copies and scratch tables; its
  contents are removed item by item at the end where the session allows (see PROGRESS).
