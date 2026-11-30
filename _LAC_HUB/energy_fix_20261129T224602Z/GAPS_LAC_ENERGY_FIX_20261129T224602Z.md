# GAPS LAC_ENERGY_FIX (stamp 20261129T224602Z)

## Judgement calls and their reasons

### Rule E and published values

- **Before the first published year.** Rule E fixes published years, the lines between them and the level after the
  last one; it says nothing before the first. Blends, storage and distributed capacity start at the last history
  year (2024) with the BAU value (0) and run straight to the first published value; Tech_Adoption keeps the runner's
  own start (the class share of `y_ini`). Changing least.
- **Guatemala E10 from 2026.** GUA-T014 is dated 2035, but the same text on p.27, p.46 and p.106 says the E10 blend
  started in 2026 and is maintained to 2035, so 2026 is a published year of the same value (0.10 from 2026, 0.05 in
  2025 on the line from 2024).
- **Volume and energy shares.** Blend shares are applied as published (volume shares for Costa Rica and Guatemala,
  an energy share for Honduras) to energy flows. Ethanol carries about two thirds of the heating value of gasoline
  per litre, so a volume share applied to energy overstates the ethanol energy (10 percent by volume is about 7
  percent of the energy). No conversion was made: the brief names the share b of the table as the input ratio.
- **Honduras biofuel split.** HON-T024 (5 percent of the final energy of transport) states no split by fuel, so the
  one share applies to ethanol in gasoline and biodiesel in diesel. The diesel rule scales the diesel supply
  (DIST_DSL, label CO2e_sources), so the biodiesel share reaches all diesel sold, not only transport.
- **Costa Rica blend emissions.** Transport emissions sit on the end-use technologies (CO2e_TRN on T4GSL_*, CO2e_DE
  on T5GSLIND), not upstream, so the CO2 and CO2e factors of the technologies that take blended gasoline or diesel
  take pure factor x (1 - b). CH4, N2O and black carbon stay unscaled (they come from combustion of either fuel).
- **Costa Rica BLEND_DSL.** No biodiesel target exists, so b = 0: the diesel mixer now takes 1 of pure diesel and 0
  of biodiesel (it took 1 and 1 before, which asked for as much biodiesel as diesel). This changes BAU (blend
  history, allowed).
- **Ecuador and Jamaica blend numbers** move to `blend_shares.csv` as ASSUMPTIONs: no technology of either model is
  in the blend groups, so they reach no model input. They are written in BAU, NDC and LTS so the table's history is
  identical (they describe existing practice, not a policy).
- **Honduras long-term document.** The SEN electromobility strategy (ENME 2023, official version) states 15 percent
  of the national fleet electric in 2050; the text also calls itself a proposal under socialisation. It is a
  published government document with a dated target after 2035, so rule E part 3 applies (0.1 in 2040, 0.15 in
  2050 on the nine electric classes). Rule E part 4 would have given 0.21 in 2050.
- **Dominican long-term document.** The INTRANT plan of 2020 (prepared with the IDB) holds proposed 2050 fleet
  targets and passes both tests of step 1, but it is not loaded: step 2 covers the Tech_Adoption of Costa Rica and
  Honduras, and the Dominican model holds no published NDC value of these levers to start a rule E line from
  (Decisions for Luis).
- **Costa Rica distributed solar.** CR-T042 and CR-T043 load on PP_SPV_DG ("Solar distributed", output E3_ELE, no
  history); PWRSPVDTR ("Photovoltaic in Distribution") keeps its BAU path. A cumulative target counts existing
  self-generation too; the model holds none of it in PP_SPV_DG.
- **Costa Rica residual capacity in Tech_Adoption.** The Costa Rica runner adds the residual capacity of an
  electric class to its activity lower limit, so the compiled share is above the sheet share by residual / group
  (taxis 2035: 0.2021 against 0.2). R9 uses the suite's target tolerance (0.005, `x2_tolerance`), within which every
  share agrees.
- **Classes without a published value.** Their LTS rows stay as they were (step 2 item 2), so through 2035 their LTS
  path still differs from NDC where the stylised rows differ (`lts_ndc_check.csv` lists them apart; gate 12.5 is
  read on the published levers). Known-limitation candidate.

### Storage

- **Battery proxies.** STOELE of Honduras ("Secondary - Battery Storage") and Jamaica ("Secondary - Storage") take
  generation electricity and give transmission electricity with a capacity factor of 0.13 (Jamaica input 1.15): a
  battery proxy without OSeMOSYS storage sets. The targets load on them. Costa Rica gets a technology of the same
  kind (2-hour battery, ATB 2024). The model's storage sets are not used: a proxy keeps the three countries alike and
  needs no new parameters in the runners.
- **Jamaica minimum investments.** The BAU rows build 0.04 GW of STOELE in 2022 and 2024 and 0.5 GW in 2030-2037,
  more than JAM-T120's 0.493 GW in 2041. The policy rows keep the history builds and set the later minimum
  investments to 0, so the line from 0.04 GW (2024) to 0.493 GW (2041) is exact.
- **Storage in LTS.** Each storage lever has one published value, so LTS equals NDC (rule E part 4 holds it flat
  after its year and part 6 keeps LTS at or above NDC). Jamaica's long-term strategy was not read for a storage
  value.
- **Costa Rica battery costs** are ATB 2024 values in US$ of 2022; the model's other costs are of 2021-2024 vintage
  and were not deflated to one dollar year.

### Removed rows, rules and writers

- **Stored rows removed.** 110 Electrical rows "History 2018-2024 equal to BAU (decision D2); own values from 2025"
  (Costa Rica 36, Guatemala 54, Honduras 20) held the activity lower limits and capacities of road transport from an
  earlier compile in every year. They overrode the Tech_Adoption rule (Costa Rica's compiled electric shares were
  0.3 where the sheet holds 0.2, also on tracked main) and the distance rule (Guatemala heavy freight), and they are
  values stored from an earlier run. History identity is written by `scenario_rules.py` on the files that Stage 0 and
  Stage 3 solve; at b1 the history differences are R4 WARN rows, as for the other energy models.
- **Biofuel cost.** No separate biofuel supply technology was added to Guatemala and Honduras (block below); the
  blend rule prices the blended supply instead.
- **Stage 3 orphan rule.** PP_SPV_DG is not in the controller, so Stage 3 capped its activity at 0 from 2025 and
  the target capacity could not run. Plants that carry a capacity target (`technology_types.csv`
  capacity_target_plant) are now kept out of the orphan rule in the scenarios that carry the target.
- **Controller regenerated.** Stage 1 and Stage 2 (no solve) rerun on the tracked Stage 0 outputs. On clean main
  they reproduce the tracked controller exactly (every sheet); with rule E part 6 the controller changes only for
  Ecuador NDC and LTS (0.89 from 2032) and Jamaica NDC (0.63 held after 2035). Without it, R10 fails for Ecuador LTS
  after 2035 and Jamaica NDC goes beyond its published share. LAC_RUN recomputes Stages 0 to 2 after new solves.
- **Caps.** The Stage 3 build computes the caps from the tracked LAC_ALIGN results (solved NDC 2035, BAU 2050) and r
  of `scenario_values.csv` (the rule of `stage3_emission_cap.py`), instead of reading the tracked
  `EMISSION_CAPS.csv`, which still holds Honduras r = 0.37; LAC_RUN recomputes that file.
- **Build rate limits** are written on every technology of a group (OSeMOSYS has no group investment constraint):
  a group of two plants can add up to twice the record in one year. Groups without a record get no limit: Dominican
  biogas and Honduran biogas and nuclear (the records do not report them apart). The Dominican oil engine limit uses
  225.20 MW (2013): the 376.05 MW step of 2012 crosses the break between Tablas 35 and 36 of the OC record, where new
  agents enter.
- **Scenario difference register.** `scripts/scen_register_build.py` writes it from the compiled and FINAL files and
  names the rule behind each Stage 3 difference (decision k). It is a job script; LAC_RUN runs it again on its files.
- **Discount rates.** Dominican Republic 0.12 to 0.081 (official MEPyD 2022). Jamaica's rate is the mean of the
  other five by decision (e); with 0.081 it becomes 0.09482 (decision (e) quoted 0.10262, the mean before this
  change). Costa Rica and Honduras keep their values with the official guides as sources; Guatemala keeps 0.07 with
  the secondary source (SEGEPLAN behind a CAPTCHA; `manual_downloads.csv`).
- **Ecuador emission factors.** The runner rounded every built-in SmartGrid value to 4 digits, which erased CH4 and
  N2O factors near 1e-7 and moved the CO2 factors (0.003753 to 0.0038), so the register values never reached any
  scenario. Emission factors now keep 12 digits; this changes BAU factors too (step 7).
- **Honduras r.** P2 proves the cap of r = 0.47 unreachable from 2047 to 2050; r = 0.40 is the largest value in 0.01
  steps it allows (`work/hon_r_search.csv`; Decisions for Luis).
- **JAM_TRANSPORT history.** The policy input folders hold a non-motorised output ratio (TRANE6NOMOT, 1) that BAU
  does not hold; the runner now sets activity ratios that only a policy scenario holds to the BAU default (0) up to
  the last history year (R4 passes).

- **Figures from model results.** `work/emission_caps_built.csv` (the caps with the solved emissions they come from)
  stays out of git. The REPORT names `_STAGE1_OUTPUT/RENEWABLE_TARGETS.csv` for the capacity-rule shares that rule E
  part 6 did not use instead of quoting them, because they rest on Stage 0 generation; the release note of decision
  (i) is given as ratios for the same reason.
- **Compile diff of the regenerated controller.** The FINAL plant activity limits of Ecuador NDC and LTS and Jamaica
  NDC differ from the baseline because the controller was regenerated (rule E part 6); `compile_diff_job.py` ties
  them to step 2 (rule E) by that rule.
- **Commit order.** The stray NDP and LTSOPT compiled folders of JAM_TRANSPORT and the new
  `B1_Output_Params/NDC` folder that its runner now writes (main tracked only BAU and LTS) are in commit 3 with the
  other compiled inputs.

## Known-limitation candidates

- History build cases of LAC_ALIGN (step 6.2), all with a reason why no record value settles them:
  Costa Rica PWRHYDROR (the record prints all hydro, no reservoir or run-of-river split; the 105 MW build needs an
  active history cap row); Dominican PPICEFOI (the recorded capacity after the 2022 retirement cannot produce the
  2022 history generation; the generation record needs checking); Dominican PPAFOI, PPANGS, PPDGSL and Ecuador
  PPCRU, PPHRORAM, PPIHD, PPWNDD (no capacity record by fuel or class); Ecuador PPNGS (the cap row is empty in every
  year; a cap needs 30 years written); Ecuador PPPVT (the 27.65 MW of PV need a split between two classes); Ecuador
  PPRDSL (engine capacity printed only in total); Ecuador PPWNDON and Jamaica PPNGS (the capacity factor row is Flat
  for every year and the records give one history year, so a history-only factor needs yearly records); Jamaica
  PPHDAM (its yearly lower-limit row broke the runner in LAC_ALIGN).
- `Guatemala/GUA_ENERGY`, `Honduras/HON_ENERGY`: no biofuel supply technology (a fuel, a technology and a two-input
  end-use rule would be needed); the blend rule prices the blended fuel supply instead.
- `CostaRica/CR_ENERGY` runner: adds the residual capacity of an electric class to its activity lower limit.
- `CostaRica/CR_ENERGY`, `Honduras/HON_ENERGY` Tech_Adoption: LTS rows of classes without a published value differ
  from NDC through 2035 (stylised rows).
- `Dominican INTRANT plan 2020`: proposed 2050 fleet targets not loaded (no Dominican NDC fleet value).
- `config/scenarios/emission_labels.csv`: three energy_report rows hold an unquoted comma in their description.

## Unchecked

- Jamaica's long-term strategy (JAM-02) was not read for storage or blend values dated after 2035.
- The import-parity price of biofuels has no freight adder (no published freight cost to Central America found in
  the sources of the register); the OECD-FAO price is a US wholesale price for ethanol and a German producer price
  for biodiesel.
- Nothing is solved: whether the released LTS scenarios with the build rate limits and the Honduras cap of 0.40 are
  feasible is known only from the checks (P2 passes; joint limits across technologies are invisible to them).

## Blocks

- Separate biofuel supply technologies for Guatemala and Honduras (see above).
- Honduras Hoja de Ruta 2050 (bot check on the transparency portal) and the Guatemala SNIP norms (CAPTCHA) could not
  be read (`manual_downloads.csv`).

## Incidents

- The temporary folder (about 1.8 GB of compile copies, check results and logs) could not be emptied: the harness
  safety check refused the removal of its contents. The baseline worktree in it was removed through
  `git worktree remove`. The rest is left for Luis to delete.
- The Excel lock folder was created before every workbook save and compile and removed afterwards; it is absent at
  the end.

- Bash heredocs in this harness halved backslashes and broke on apostrophes twice; one patch ran twice and was
  restored from git before any compile. Patches read in text mode wrote LF into CRLF runners; `scripts/crlf_fix.py`
  restored the endings (every runner diff holds only the intended lines).
- `config/scenarios/emission_labels.csv` was truncated once by a failed rewrite and restored from git; new rows are
  appended since.
- Compile round 1 was stopped before its FINAL translation (inputs had changed meanwhile); the Ecuador `_0` files it
  left with the history rule applied were restored from the round's pristine copies before round 2.
- Two parallel sector jobs (clw_sec_ecu, clw_sec_dr) ran on the machine; compiles were slower; the Excel lock was
  never found held by another job.
