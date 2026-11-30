# BRIEF LAC_ENERGY_FIX: energy model inputs fixed to the rules of 29 November until every input check passes, with no solve

Repository: https://github.com/luviga/clewise-lac, `main` at `13fad74` (#20 on #19). No open pull request.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready and never merge. This is a long run (estimate 8 to 12 hours). Keep `PROGRESS.md` current after every step so a restart of this brief resumes from the last finished step. A sector job (LAC_SECTORS) may run on this machine at the same time; section 4 says how to share Excel with it.

## 1. Goal

Change the inputs of the six energy models (CR_ENERGY, RD_ENERGY, ECU_Energy, GUA_ENERGY, HON_ENERGY, JAM_ENERGY) and JAM_TRANSPORT so that they follow the rules Luis set on 29 November 2026 (hub 19) and so that the check suite of #20 reports no FAIL for these seven models at the `b1` and `final` points. Defects get fixed, not listed. Nothing in the energy chain is solved: the only solver call allowed is `glpsol --check` (translation, no solve) through the check-mode wrapper of #20. The whole chain is solved once, later, in LAC_RUN.

Sector models (AFOLU, IPPU, WASTE, ECU_AGR, ECU_USCUSS) are out of scope: their FAILs belong to the LAC_SECTORS jobs.

## 2. The standard

- The models run only on externally sourced values, values a rule computes every run from sourced inputs, and labelled ASSUMPTIONs. Every derived value names its inputs and formula. Nothing is stored from an earlier run, except the tracked Stage 2 controller and `_STAGE3_RESULTS/EMISSION_CAPS.csv`, which LAC_RUN recomputes.
- Every source is downloaded, readable and listed in `sources.csv` (id, title, publisher, year, URL, retrieval date, local copy, SHA-256, what it supports) before a value from it enters a model. CLG documents and Read the Docs pages are leads, never sources; the sources they cite may be used once downloaded (`_LAC_HUB/report_cited_sources_leads.csv` in `MODELS_LAC_5`, read only). Earlier downloads: `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\` and the two downloads folders under `C:\clw_scout\_LAC_HUB\` (read only; copy what you use into your job folder's `downloads\`, gitignored, and record the SHA-256).
- No value lives in a script. Values go in workbooks (written through `ao_safe_save.py`), `inputs/scenarios/scenario_values.csv`, `config/` tables, or a new table under `config/scenarios/rules/`. Code holds rules only. Every ASSUMPTION sentence says what the value is, what it rests on and why no source gives it; it never says "not found", "kept as used" or "retained".
- Model files hold structure only: no `OSeMOSYS_Model.txt` changes.
- Rules still in force: no input differs between BAU and a policy scenario unless it is a policy measure; history (years up to 2024) is identical in every scenario; LTS equals NDC through 2035; every EmissionsPenalty is 0; hydrogen stays out of every model.
- Writing: plain English, no em dashes, in every file you write. Commits and the pull request carry no "Co-Authored-By" line and no "Generated with Claude Code" line; check `git log -1 --format=%B` after each commit and amend if one appears. REPORT, GAPS and CHANGES name pull requests by number and quote no commit hashes. Tracked files hold no machine paths and no figures from model results.

Scope is frozen. Do only what section 5 lists. A new finding outside it goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is.

## 3. Decisions taken and facts checked by values

### Rule E, published targets (Luis, 29 November)

Applied per lever (an electric fleet share, a blend share, a storage or distributed capacity target) and per year:

1. NDC is exact: a published value is met exactly in its own year (lower limit equal to upper limit, or minimum capacity equal to maximum capacity), on a straight line between published years, and held exactly after the last one. NDC never goes beyond a published value.
2. LTS equals NDC through 2035.
3. After 2035, where the country's long-term document gives a value for that lever dated after 2035, LTS is exact on it, on a straight line from the NDC 2035 value, held after its year. A long-term document counts when a government body has published it (Costa Rica's National Decarbonization Plan, Jamaica's long-term strategy, Ecuador's PLANMICC), or when a government body has published a plan with dated targets after 2035. A scenario projection without a target does not count.
4. Where it gives none, LTS continues the NDC's own pace exactly: the slope between the last two published NDC values of that lever, extended to 2050, never above 1 (or the physical maximum of the lever). A lever with one published NDC value, or two equal values, is held flat. Each such value carries an ASSUMPTION sentence naming the two published values it extends.
5. A long-term value dated 2035 or earlier is overruled by the NDC and is not used; it is never moved to another year.
6. The conservative value wins (decision c, Luis 29 November). A share the pipeline computes from a published capacity (the capacity rule) never exceeds a published share of the same country and lever: where it does, the published share is used, in NDC and LTS alike, and the computed value is written in the note column of `inputs/scenarios/scenario_values.csv` and in REPORT as the more ambitious value not used. Ecuador is the known case: the PME capacities (4,034 MW hydro and 1,683 MW other renewables by 2032, ECU-T069 and ECU-T070) give a share of 1.35, which #19 capped at 1.0, while PLANMICC publishes 0.89 for 2050 (ECU-T028 plus ECU-T030); the share takes the PLANMICC level instead of 1.0 (the hydro capacity is still built exactly). After that, LTS is never below NDC in any year and lever.

Renewable share targets are exact too, through the data (Luis, 29 November): `REMinProductionTarget` sets the floor, and the lower and upper activity limits that Stage 3 writes on the power plants from the stage controller shares keep the non-renewable plants producing their part, so the share cannot rise above the target. Tracked #19 results show this already holds where the pins apply (Honduras NDC renewable share 0.7000 in every year 2035 to 2050). Check that the Stage 3 limits fix the share in every year a published share holds, in NDC and in LTS, and extend the rule rows where a year or scenario is missing. One exception, settled in hub 16: in the capped LTS scenarios of Honduras and the Dominican Republic the plant pins are released after 2035 so that the emission cap decides the mix; there the published share is a floor, and decisions (b) and (i) keep the change gradual. Add the R9 case for renewable shares: the share implied by the FINAL limits equals the published share in its own year, except the capped LTS after 2035.

### Other decisions (Luis, 29 November, hub 19 defaults accepted)

- (c) See rule E part 6: the conservative value wins, and the more ambitious value is recorded, never used.
- (b) Biomass, biogas, bagasse and geothermal plants keep their BAU upper limit after 2035 in the capped LTS scenarios, labelled ASSUMPTION (resource limit not published), as #19 left them. Check that the rule rows exist in `config/scenarios/rules/stage_controller.csv` for all six countries and add any missing one.
- (d) Write the four sourced vehicle distances and adjust what depends on them until the checks pass (section 5, step 5).
- (e) Discount rates: Guatemala 7 percent and Jamaica the mean of the other five (0.10262) stay. Costa Rica's sourced 0.0831 must reach the solver (it does not today).
- (f) Costa Rica and Dominican policy plant rows stay at BAU values up to 2024; the four Costa Rica plants whose history capacity exceeds the policy maximum are fixed.
- (g) History cases: fix those with a regulator record; the rest go to the known-limitations list.
- (i) Released power plants after 2035 (the capped LTS scenarios of Honduras and the Dominican Republic): new capacity per year of each technology group is limited to the largest single-year capacity addition of that group in the country's regulator record.
- (k) Stage 3 plant limits and caps that differ between BAU and a policy scenario get rows in the scenario difference register, written by rule each run; no value changes.
- Sector items (h RD_AFOLU, j sector costs) belong to LAC_SECTORS, not here.

### Emission caps (hub 15, unchanged)

`r` is the fraction by which a capped LTS scenario's 2050 energy emissions sit below the same model's BAU 2050 emissions; cap in 2050 = BAU 2050 x (1 - r), straight line from the solved NDC 2035 level from 2036. Values in `inputs/scenarios/scenario_values.csv`, lever `energy_emission_reduction_vs_bau`: Dominican 0.56, Honduras 0.47 (both ASSUMPTION). #19 wrote Honduras 0.37 because the electric vehicle ceilings made 0.47 infeasible; Honduras goes back to 0.47 in this job (step 9). Tracked #19 results: Honduras BAU 2050 19,238.3 kt, NDC 2035 12,757.1 kt.

### Facts checked by values at `13fad74` (hub 19)

- `main` tree is `eb8cfc6200557b651274a5600b65740e39ff9d96`.
- Honduras `HON_ENERGY/B1_Scenario_Config.xlsx`, sheet `Tech_Adoption`, has year columns `v_2030`, `v_2040`, `v_2050` only; the runner `B1_Base_Scenarios_Adj_Parallel_Honduras.py` maps them to `milestone_years` [2030, 2040, 2050] in `config/execution/Config_MOMF_T1_AB.yaml` (lines near 3124 to 3202). #19 wrote the 2035 published values HON-T027 (0.075, nine electric classes), HON-T028 (0.2, TRAUTHG) and HON-T029 (0.15, TRYTKHD and TRYLFHD) into `v_2040` and `v_2050`, 24 cells per scenario pair, so the compiled NDC lower limit of TRAUTELE is 0.0848 PJ in 2030, 0.1621 in 2035 and 0.2501 in 2040: the share reaches 7.5 percent in 2040, not 2035. Costa Rica's sheet has a `v_2035` column and its 2035 values sit in it.
- Costa Rica long-term values in the #13 table (`_LAC_HUB/ndc_verify_20261121T233937Z/scenario_values.csv`), all 3 of 3, source CR-02: CR-T084 passenger rail 100 percent electric, 2035, p.41; CR-T085 light vehicle fleet 30 percent electric, 2035, p.46; CR-T083 public transport fleet 85 percent zero emission, 2050, p.41; CR-T086 light vehicle fleet 95 percent zero emission, 2050, p.46. #19 wrote CR-T084 and CR-T085 into the LTS `v_2050` column and did not load CR-T083 and CR-T086 (`published_values_loaded.csv`, reason "not a model quantity"). Hydrogen is out of every model, so zero emission is read as electric (reading taken by the hub; restate it in REPORT).
- Published Tech_Adoption values loaded by #19 are listed in `_LAC_HUB/align_20261124T021708Z/published_values_loaded.csv` (Costa Rica CR-T012, T013, T015, T016, T019, T027, T028, T084, T085; Honduras HON-T026 to T029), all written with `Restriction_Type` Min/Max.
- Suite results on main (`_LAC_HUB/gates_20261125T055704Z/gate_results.csv`), energy models and JAM_TRANSPORT:
  - b1 B5 FAIL 8 and B8 FAIL 8, CR_ENERGY NDC and LTS: residual capacity above the policy maximum in history for PWRGEO (2021 0.2588 against 0.2562), PWRSPVTRN, PWRWNONS, PWRFOI, and the PWRSPVTRN history lower limit above its capacity.
  - b1 R1 FAIL: CR_ENERGY DiscountRate compiled 0.05 in all four scenarios, register value 0.0831 written to `B1_Default_Param.xlsx`, which no runner passes on; ECU_Energy NDC and LTS PROCRU emission factors 2021 to 2024 still at their before values (6 rows).
  - b1 R6 FAIL 42: CR_ENERGY 18, HON_ENERGY 24 (published targets with a maximum). Under rule E these become correct for NDC; R6 changes (step 10).
  - b1 S7 FAIL 4: CR_ENERGY LTSOPT (no compiled folder; activated in the B1 configuration), JAM_TRANSPORT NDP, NDC, LTSOPT (data files written, `B1_Output_Params` folders missing).
  - b1 R4 WARN 464 in the six energy models (equalised later by `scenario_rules.py`; must be 0 at `final`).
  - final R5 FAIL 104: Stage 3 plant limits and the two caps that differ from BAU with no register row (RD_ENERGY 59, CR_ENERGY 32, JAM_ENERGY 8, ECU_Energy 2, GUA_ENERGY 2, HON_ENERGY 1).
  - S2 WARN: JAM_ENERGY TRXTRAIELE takes E4ELE_HEA, which nothing produces.
- Results of #19 (`results_summary.csv`): LTS energy emissions drop in one year, Dominican 36,112 to 23,932 kt and Honduras 12,630 to 10,009 kt (2035 to 2036). #19 GAPS: with every upper limit open, the Dominican LTS moved all fossil generation to biomass in one year (the reason for decision b).
- Four sourced distances, not written by #19 (REPORT, Decisions for Luis 4): Dominican public and tourism buses 44,000 km (GEN-104; model 33,000); Guatemala heavy freight 9,000 km (GEN-104; model 50,400); Honduras tourism buses 44,000 km (GEN-104; model 7,500); Jamaica cars and SUVs 20,000 km (JAM-002; model 12,000). Written, they rescaled transport demand under fixed lower limits and made Guatemala NDC and LTS infeasible (replayed by #20: B8 TRYTKDSL NDC FINAL 2025 lower 12.52 above the 2.29 the heavy trucks can deliver).
- Unsettled history cases: #19 GAPS "History build cases left unsettled" and `work/history_plan.csv` (11 cases, including Dominican PPICEFOI and Jamaica PPHDAM); `history_builds_after.csv` (18 match, 11 do not, 14 without record).
- Blends: Costa Rica `BLEND_GSL` takes 1.0 E1_PURGSL plus 1.0 E1_ETA per unit of E1_GSL and `BLEND_DSL` 1.0 E1_PURDSL plus 1.0 E1_BIODSL (hub 16, compiled NDC inputs). Published blend targets: Costa Rica ethanol 10 percent of gasoline in 2027 and 15 percent in 2030 (CR-T020, CR-T021); Guatemala ethanol 10 percent of gasoline in 2035 (GUA-T014); Honduras biofuel 5 percent of transport final energy in 2030 (HON-T024); all 3 of 3. The Honduras and Guatemala runners scale fossil emission factors by blend shares held in `config/execution/Config_MOMF_T1_AB.yaml` (Honduras ethanol 0, 4.99, 5.00 percent in 2025, 2030, 2035, biodiesel 0 to 5 percent but its technology list is empty; Guatemala ethanol 0, 5, 10 percent in 2024, 2025, 2026), skipping BAU; those numbers carry no source id, and Guatemala's do not match GUA-T014. Neither model has a biofuel supply technology, so the biofuel in them has no cost.
- Storage and distributed solar: Costa Rica 250 and 300 MW distributed renewables (CR-T042, CR-T043) and 15 MW storage in 2035 (CR-T044); Honduras 215 MW storage in 2035 (HON-T093); Jamaica 493 MW storage in 2041 (JAM-T120). #19 GAPS: Costa Rica has no storage or distributed capacity technology for CR-T042 to T044; Honduras and Jamaica have no battery storage technology. The hub saw STOELE in the Ecuador, Honduras and Jamaica models and PP_SPV_DG and PWRSPVDTR in Costa Rica; check what each is before deciding.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses (path in `C:\clw_machine\machine.json`). Run your own scripts with `-I`. Excel closed before any compile that touches workbooks.
- New clone `C:\clw_efix`: `git clone https://github.com/luviga/clewise-lac.git C:\clw_efix`, branch `job/energy-fix` from `origin/main`. Start check: `git rev-parse origin/main^{tree}` equals `eb8cfc6200557b651274a5600b65740e39ff9d96`. If it differs, record the new head, read `git log 13fad74..origin/main`, and continue only if those commits touch nothing under the seven model folders, `config/`, `inputs/`, `gates/` or the stage scripts (a merged sector pull request touching only sector folders does not stop you).
- Baseline: before any edit, compile the seven models in check mode on the unchanged clone and keep the compiled `_0` files and the 18 FINAL files in `C:\clw_efix_base` (the compile-only baseline for step 12).
- Temporary files in `C:\clw_efix_tmp`. Take one UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_efix\_LAC_HUB\energy_fix_<stamp>\`. Copy this brief into it. Copy the scripts of `_LAC_HUB/gates_20261125T055704Z/scripts/` into `energy_fix_<stamp>\scripts\` and `C:\clw_machine\machine.json` beside them (add it to `.git/info/exclude`).
- Write only inside `C:\clw_efix`, `C:\clw_efix_base`, `C:\clw_efix_tmp` and `C:\clw_excel_lock` (the lock below).
- Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief and the leads file), `C:\clw_machine`, `C:\clw_scout`, `C:\clw_scout_ostram`, `C:\clw_scout_venv`, `C:\clw_fix`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, and every `C:\clw_sec_*` folder.
- Excel lock, shared with any parallel sector job: before any workbook save or compile that opens Excel, create the folder `C:\clw_excel_lock` (creating a folder is atomic; if it exists, another job holds the lock: wait 30 seconds and retry). Write your job name and the time into `C:\clw_excel_lock\owner.txt`, do the work, close Excel, delete the folder. A lock older than 30 minutes is stale: record it in GAPS and remove it.
- Disk: check free space on C: before each compile round; below 60 GB, delete your own data files in `Executables/` and `C:\clw_efix_tmp` that are no longer needed. Delete solver stubs and data files as soon as the suite has read them; keep only the final round's.
- At most three background tasks at a time.
- Downloads: normal browser user agent; try the direct link, the publisher's page, a repository mirror and the Wayback Machine before listing a file in `manual_downloads.csv` (URL, what it holds, which values wait for it). The build must rerun unchanged once Luis drops the file into `downloads\manual\`.

## 5. Work

### Step 0. Tests and baseline
Run `test_gates.py`, `test_ao_safe_save.py` and `test_ao_cost_repair_manager.py` (temporary folder set to `C:\clw_efix_tmp`); all pass. Build the baseline of section 4 and run the suite on it at `b1` and `final` (`py -I gates --point b1`, then `--point final`, with `--data-dir` pointing at the baseline); its counts for the seven models must equal those of #20 above. Record them in `gate_counts.csv` (point, check, class, model, baseline count, final count).

### Step 1. Long-term documents for Honduras and the Dominican Republic
Neither country has submitted a long-term strategy to the UNFCCC (Honduras: its October 2025 initial report under the Paris Agreement says so). Search for a document published by a government body with dated targets after 2035 for any lever of the energy models: for Honduras, open the energy secretariat's electromobility outlook (SEN, Prospectiva Energetica, electromovilidad 2019 to 2050, 2024) and any published ENDRCH; for the Dominican Republic, any published long-term strategy, national energy plan or CNE outlook. Record each candidate in `lts_search.csv` (country, title, publisher, year, URL, published by a government body yes or no, holds dated post-2035 targets yes or no, page, quote of at most 15 words, decision). Load a target only if both answers are yes and you have read the value three times on the page (`third_readings.csv`). Otherwise rule E part 4 applies to that country.

### Step 2. Rule E on Tech_Adoption, Costa Rica and Honduras
1. Honduras 2035: give the Honduras Tech_Adoption a 2035 point. Least change preferred: a `v_2035` column read by the runner like Costa Rica's, with the milestone years taken from `config/execution/Config_MOMF_T1_AB.yaml` (a list of four years); the runner's column names and years come from the config, not from literals. Move HON-T027, T028 and T029 from `v_2040` to `v_2035` in NDC and LTS.
2. NDC exact, both countries: every published Tech_Adoption value has `Restriction_Type` Min/Max, sits in the column of its own year, interpolates linearly between published years and is held after the last. Classes without a published value keep their current rows.
3. LTS after 2035, both countries: Costa Rica takes CR-T086 (0.95, light vehicles: cars, SUVs, motorcycles, taxis, as #19 mapped CR-T085) and CR-T083 (0.85, public transport: buses and microbuses) in 2050; CR-T084 and CR-T085 are removed from `v_2050` (rule E part 5). Rail keeps the NDC path (CR-T013) unless a post-2035 rail value exists. Honduras and every Costa Rica class without a long-term value follow rule E part 4 (Honduras electric classes: 0.03 in 2030, 0.075 in 2035, so 0.009 a year to 0.21 in 2050). Write the computed post-2035 values into the sheet's year columns only where the runner reads them as points; if the runner cannot express a straight line after 2035 with its columns, add the needed year columns through the config as in item 1. Every value written carries its value id and, for part 4 values, an ASSUMPTION sentence in `value_register.csv`.
4. Restriction types in LTS: Min/Max for every published or rule E value.
5. Update `published_values_loaded.csv` in your job folder for every row you change, with the column and year actually written.

### Step 3. Rule E on blends
1. Put every blend share in one table `inputs/scenarios/blend_shares.csv` (country, scenario, fuel, year, share, source id, value id, note): BAU from the national blend history where a record exists (with its source), otherwise 0 with an ASSUMPTION; NDC and LTS from the published values under rule E. The runners read their blend shares from this table instead of `Config_MOMF_T1_AB.yaml`; remove the blend numbers from the yaml. Ecuador's blend numbers move to the table with their sources if any; if none is found, they stay as they are, labelled ASSUMPTION, and go to GAPS.
2. Costa Rica: `BLEND_GSL` takes (1 - b) of E1_PURGSL and b of E1_ETA per unit of E1_GSL, `BLEND_DSL` (1 - b) of E1_PURDSL and b of E1_BIODSL, with b per year from the table; the fossil end-use emission factors on gasoline and diesel take the factor of the blended fuel (pure factor x (1 - b)) unless the emissions already sit on the pure fuel upstream; check which by reading where `CO2e_TRN` is accounted and record it. Make the change through the workbooks or the runner rule, never as a value in code.
3. Guatemala and Honduras: shares from the table (Guatemala GUA-T014 ethanol 0.10 in 2035; Honduras HON-T024 5 percent of transport final energy in 2030, split into ethanol and biodiesel shares only if the NDC states the split, otherwise applied as one share to both gasoline and diesel, reading recorded). Add a biofuel supply through the data (structure and parameter workbooks, as Costa Rica's ethanol and biodiesel supply), with a sourced import-parity price on the same basis as the models' other imported fuels, so that the biofuel has a cost. If the structure cannot be added through the data, keep the emission-factor scaling with the table's shares, record the block with its cause in GAPS, and continue.

### Step 4. Storage and distributed solar
1. Find what each existing technology is (STOELE in ECU, HON, JAM; PP_SPV_DG and PWRSPVDTR in CR): its storage parameters (TechnologyToStorage, TechnologyFromStorage, StorageLevelStart, capacity of storage) or its output fuel. Record in `storage_check.csv`.
2. Load the targets under rule E as capacity (minimum capacity equal to maximum capacity in the target year, straight line between, held after): Costa Rica CR-T042 and CR-T043 into its distributed solar technology; CR-T044, HON-T093 and JAM-T120 into a battery storage technology. Where none exists, add one through the data (structure and parameter workbooks), with a sourced cost (NREL ATB or Lazard, already used by #19, preferred) and a sourced round-trip efficiency and duration, using the OSeMOSYS storage sets already declared in the model file.
3. If adding storage fails translation or the checks in a way you cannot fix through the data, keep the target out, record the block and its cause, and continue.

### Step 5. Distances
Write the four sourced distances of section 3 into their workbook cells. Then make the dependent limits consistent: the published shares are shares of class output, so recompute every lower or upper limit that the runners derive from the old distance (Tech_Adoption limits, fleet capacity limits, history limits) through the runners, not by hand. Iterate until B8, P1 and S4 pass for the four countries. If a limit is written as an absolute number in a workbook (not derived), and it conflicts with the new distance, find its source; if it has none, convert it to the share rule the other classes use and record each cell.

### Step 6. History and plant rows
1. Costa Rica B5 and B8 (PWRGEO, PWRSPVTRN, PWRWNONS, PWRFOI, 2021 to 2024): policy maxima and lower limits in history take the BAU history values (history is identical in every scenario).
2. The 11 unsettled history cases of #19: for each, look for the regulator record (sources already in `sources.csv` first). Fix the cases with a record; for the rest, write the reason in GAPS under "Known-limitation candidates" and leave the values.
3. JAM_ENERGY TRXTRAIELE takes E4ELE_HEA, which nothing produces: find the intended fuel in the structure workbook; fix it if the intended fuel is clear from the model's own naming of the other rail and electric technologies, otherwise record it.

### Step 7. Values that did not reach the solver
1. Costa Rica DiscountRate: make the runner pass the sourced 0.0831 from `B1_Default_Param.xlsx` (or wherever the pipeline's default is read) into every scenario's data file; R1 must pass.
2. Ecuador PROCRU emission factors 2021 to 2024 in NDC and LTS: find why the register values did not reach the compiled files and fix the cause.
3. Discount rates: #19 took them from secondary tables (UNA thesis 2024 for Costa Rica, the Dominican Republic, Guatemala, Honduras; CEPAL Review for Ecuador) because the official guides were not retrieved (MEPyD 2022 blocked, MIDEPLAN 2019 not online, DGIP 2015 not found), and gave Jamaica the mean of the other five. Try again for the official documents: the national public investment system guide or methodology of each country (Guatemala SEGEPLAN SNIP; Jamaica Planning Institute of Jamaica or Ministry of Finance public investment manual; Dominican MEPyD; Costa Rica MIDEPLAN; Honduras SEFIN DGIP), and regional compilations by CEPAL or the IDB that tabulate official social discount rates. Where an official rate is found and readable, it replaces the current value (record before and after); where none is found, the current value stays with its ASSUMPTION sentence naming the documents tried.

### Step 8. Scenario folders
Costa Rica LTSOPT and JAM_TRANSPORT NDP and LTSOPT are not among the three scenarios in force (BAU, NDC, LTS; LTS-OPT is built later in LAC_STAGE4): deactivate them in each model's scenario configuration, keep their rows in the workbooks, and remove their stray compiled data. JAM_TRANSPORT NDC: make the runner write its `B1_Output_Params/NDC` folder. S7 must pass.

### Step 9. Emission caps and released plants
1. Honduras: write r = 0.47 back in `scenario_values.csv` with the hub 15 ASSUMPTION sentence. Build the FINAL files (as #20's `stage3_build.py`: `scenario_rules.py`, `stage3_apply.py`, caps through `scenario_rules.set_rows` from the tracked #19 results). Run the suite at `final`. If P2 flags the Honduras LTS cap, lower r in steps of 0.01 until P2 passes, write that value with an ASSUMPTION sentence stating that it is the largest value the checks allow and why, and list it under "Decisions for Luis". Dominican r = 0.56 stays.
2. Released plants after 2035 (decision i): for each of the two countries, find the regulator record of yearly capacity additions by technology group (Dominican: CNE or SIE; Honduras: ENEE, CREE or ODS); write `config/scenarios/rules/build_rate_limits.csv` (country, technology group, technologies, largest single-year addition in MW, year of that addition, years examined, source id). The Stage 3 rule writes `TotalAnnualMaxCapacityInvestment` from 2036 in the capped LTS scenarios from this table. A group with no record gets no limit, with the reason in GAPS.
3. Stage 3 differences (decision k): every Stage 3 plant limit and cap that differs between BAU and a policy scenario gets a row in the scenario difference register, written by the rule each run (rule name, parameter, technologies, years). Write the register for this job as `scenario_difference_register.csv` in the job folder, carrying every row of #19's register that still applies plus the new rows, since R5 reads the latest merged job's register.

### Step 10. Check suite updates
1. R6 changes with rule E: a published target in NDC must be exact (Min/Max, or minimum capacity equal to maximum capacity) and in the column of its own year; in LTS after 2035 it must equal the rule E value. Update `config/gates/checks.csv` and `test_gates.py` (one case that must fail, one that must pass).
2. New check R9 (FAIL): every loaded published value equals the compiled share or capacity in its own year, within the suite's tolerance, in the scenario it belongs to. It would have caught the Honduras 2035 placement; prove it by replaying that case (put the values back in `v_2040` in a copy) and add the replay to `replay_check.csv`.
3. New check R10 (FAIL): in every LTS scenario, no published lever is below the NDC value of the same year (rule E part 6).

### Step 11. Origins of untraced values (time box 90 minutes, after every other step)
For the seven models, name in `config/gates/runner_rules.csv` the runner rule (function and what it computes) behind the largest groups of UNTRACED values in `provenance.csv`, so that R7 traces them. No value changes. Stop at the time box and record what is left.

### Step 12. Gates
1. Compile all seven models in check mode and build the 18 FINAL files. Every data file translates (T0).
2. Suite at `b1` and `final` on your files: zero FAIL for CR_ENERGY, RD_ENERGY, ECU_Energy, GUA_ENERGY, HON_ENERGY, JAM_ENERGY and JAM_TRANSPORT, R4 included at `final`. Record every remaining WARN group in REPORT.
3. Compile-only comparison with the baseline, file by file and key by key (`compile_diff.csv`, `compile_diff_unexplained.csv`). Allowed differences: the rows of steps 2 to 9, each tied to a step in a column of `compile_diff.csv`. BAU changes only for distances (step 5), blends history (step 3), storage and distributed technologies added (step 4), history fixes (step 6), DiscountRate (step 7) and the scenario folders of step 8. Every other difference is a failure: find its cause and fix it; `compile_diff_unexplained.csv` must be empty.
4. History identical: zero keys up to 2024 where NDC or LTS differs from BAU in the FINAL files.
5. LTS equals NDC through 2035 in every Tech_Adoption, blend and storage value.
6. No `OSeMOSYS_Model.txt` in the diff; no sector model folder in the diff; `test_gates.py`, `test_ao_safe_save.py`, `test_ao_cost_repair_manager.py` pass; `git diff --check` clean; no file above 50 MB; no em dash in files you wrote; no attribution line in any commit.
7. Every value you wrote is in `value_register.csv` (model, workbook or table, sheet, cell or key, before, after, source id or ASSUMPTION sentence, step).

### Step 13. Pull request
- Commit 1: inputs (workbooks, `inputs/scenarios/`, `config/scenarios/`, `config/execution/`). Commit 2: code (runners, stage rules, `gates/`, `config/gates/`, tests). Commit 3: regenerated compiled inputs. Commit 4: job folder and docs (`FEASIBILITY_PROTOCOL.md` lines for R9 and R10).
- Push and open one draft pull request titled "LAC_ENERGY_FIX: energy inputs on the rules of 29 November, every input check passing, no solve", body from CHANGES.
- Delete `C:\clw_efix_tmp` contents at the end if the session allows; otherwise say so in GAPS.

## 6. Outputs

All three in `C:\clw_efix\_LAC_HUB\energy_fix_<stamp>\`, plain English, no em dashes, committed in commit 4.

`REPORT_LAC_ENERGY_FIX_<stamp>.md`: pull request number; a table of the more ambitious published or computed values not used under rule E part 6, with the value used beside each; a note on decision (i) saying which part of the 2036 emission step the build limit can affect (new capacity) and which it cannot (dispatch of capacity already built), read from the FINAL limits; what changed and why, step by step; every changed value group with before, after and its source or ASSUMPTION; the rule E table per country and lever (published years and values, post-2035 path, part of rule E used); `gate_counts.csv` summary (baseline and final per check and model); the Honduras r written and how it was reached; tests run; "Decisions for Luis" (each a short paragraph with the values that show it and the option that changes least).

`GAPS_LAC_ENERGY_FIX_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; anything left unchecked; blocks; incidents.

`CHANGES_LAC_ENERGY_FIX_<stamp>.md`: file by file, what changed and why, in two or three lines each.
