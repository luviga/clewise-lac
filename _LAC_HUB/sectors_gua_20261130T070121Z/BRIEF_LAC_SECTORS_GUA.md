# BRIEF LAC_SECTORS_GUA: Guatemala sector scenarios on the published NDC and LTS, history and names fixed, every input check passing

Repository: https://github.com/luviga/clewise-lac, `main` at `f4a2d83` (#21 on #23 on #24 on #22 on #20). No open pull request when this brief was written. Running beside you: LAC_RULES_FIX (clone `C:\clw_rules`, energy models, the Dominican, Ecuador and Jamaica sector models it lists, `gates/` and `config/`) and two other LAC_SECTORS wave 2 jobs (clones `C:\clw_sec_*`, one country each).

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready and never merge. Estimate: 6 to 10 hours. Keep `PROGRESS.md` current after every step so a restart of this brief resumes from the last finished step (a restart can happen if the usage window stops you).

## 1. Goal

Make the Guatemala sector models (GUA_AFOLU, GUA_IPPU, GUA_WASTE) carry three scenarios only, BAU, NDC and LTS, that follow the published documents, with history identical in every scenario, the same cost in every scenario, and no FAIL of the check suite for these models at the `b1` point. Luis decided the content on 23 November 2026 (hubs 16 and 17), the cost and repair rules on 29 November (hub 19), and the rules for unpublished measures and out-of-reach figures on 30 November (hubs 20 and 21). Sector models may be solved: they solve in seconds to minutes and the NDC rule needs their solved emissions. The energy models are never solved or edited by this job.

## 2. The standard

- The models run only on externally sourced values, values a rule computes every run from sourced inputs, and labelled ASSUMPTIONs. Every derived value names its inputs and formula. Nothing is stored from an earlier run.
- Every source is downloaded, readable and listed in `sources.csv` (id, title, publisher, year, URL, retrieval date, local copy, SHA-256, what it supports) before a value from it enters a model. CLG documents and Read the Docs pages are leads, never sources; the sources they cite may be used once downloaded (`_LAC_HUB/report_cited_sources_leads.csv` in `MODELS_LAC_5`, read only).
- No value lives in a script: values live in workbooks (written through `ao_safe_save.py`) and CSV tables. Model files (`OSeMOSYS_Model.txt`, `Long_Model.txt`) stay unchanged.
- Rules in force: names BAU, NDC, LTS only; the NDC is the full commitment, conditional part included; where documents disagree the NDC in force wins through 2035 and the long-term document after 2035; history (years up to 2024) identical in every scenario; LTS equals NDC in every value through 2035; every EmissionsPenalty is 0; hydrogen out of every model.
- Writing: plain English, no em dashes, in every file you write. Commits and the pull request carry no "Co-Authored-By" line and no "Generated with Claude Code" line; check `git log -1 --format=%B` after each commit and amend if one appears. REPORT, GAPS and CHANGES name pull requests by number and quote no commit hashes. Tracked files hold no machine paths and no figures from model results in docs.
- Every ASSUMPTION sentence states the value with its unit and years, the reason in plain words with every constant stated, and a check against a public document where one exists, in one to three sentences. It never names our process or history: job, jobs, agent, hub, brief, pull request, register, review, rule or decision letters, job names starting with LAC_, "kept as used", "retained", "previously", "earlier run", "stay as they are", "not found", "not recovered", workbook, sheet, or file names with .csv, .xlsx, .py or .yaml. Owner rulings are never the reason: state the reason the ruling rested on. A check on these words (R11) arrives with LAC_RULES_FIX and will read your tables after merge.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is.

## 3. Decisions taken and facts checked by values

### Rules for every country

1. NDC rule, per sector model, in this order (Luis, 23 November; exactness 29 November):
   a. Published sector measures load first, where the model has a lever for them, exact in their year (rule E): straight line from the 2024 value to the published year, between published years, held after the last. A measure that is a condition without a value (for example "no net loss") is a check, not a load. A measure with no lever goes to GAPS.
   b. Published sector figures are then met within 1 percent by scaling the model's own NDC measures, the cells of rule 1a excluded. A cut against BAU is matched as the model's NDC cut against the model's BAU; an emission level as the model's level. The emission compared is the model's single CO2e label of that sector, never a sum of gas labels; where the model has several CO2e category labels and no single one, compare the sum of the category labels that cover what the document covers, and record the reading.
   c. Scaling: for every value in which the NDC differs from BAU in that sector model (rule 1a cells excluded), NDC value = BAU value + f x (current NDC value - BAU value), one factor f per sector model and target year, linear in f between target years, f held after the last target year. Find f by solving and adjusting (secant method, at most 10 solves per target year). Physical bounds hold and limit f: no share below 0 or above 1, no negative activity or demand, no emission factor changing sign, no lower limit above its upper limit or above the demand it supplies (the bounds of the Ecuador wave 1 job, `_LAC_HUB/sectors_ecu_20261129T231046Z/GAPS_LAC_SECTORS_ECU_20261129T231046Z.md` items 9 and 10).
   d. A figure the model cannot reach (Luis, 30 November): the scaling stops where a physical bound stops it; the scenario solves at that factor; record it in `sector_targets_check.csv` as unreachable with the gap, and list it in GAPS under "For the Discussion" (model, figure, published value, solved value, gap, what stops it). Where the document's sector path starts from a different inventory than the model (a different base year or method), the figure is matched as the document's percentage cut against its own reference scenario, applied to the model BAU; record the inputs of that computation.
   e. Measures with no published value (Luis, 30 November): where neither a published figure nor a published measure exists for a sector, the model's existing NDC measures stay as they are, with no new ASSUMPTION label. Where the model has no NDC scenario for that sector, NDC equals BAU.
2. Which published values may load: rows of `_LAC_HUB/ndc_verify_20261121T233937Z/scenario_values.csv` with `check_status` "3 of 3" load directly. A "2 of 3" row gets a third reading from the downloaded document first (page, number, unit in `third_readings.csv`) and loads only if it agrees. A sector figure or measure in the NDC or long-term document that the table lacks gets three independent readings before use. Where two published values for the same lever and year disagree, the conservative one is used and the other is recorded.
3. A document with several pathways for one sector: use the one it names as its mitigation or strategy pathway. Reference or trend projections are never targets; report them beside the model BAU. A cumulative figure (a sum over years) is matched as the model's cumulative cut over the same years the document states.
4. LTS rule: LTS equals NDC in every value through 2035. After 2035, in this order:
   a. Where the model holds its own long-term or higher-ambition scenario (named in section 3 for your country), its values are measures that exist in the model: each LTS value runs on a straight line from the NDC 2035 value to that scenario's 2050 value, held after. That scenario is then removed by name.
   b. Where the model holds none, the NDC sector measures continue after 2035 at their 2030 to 2035 pace (the NDC minus BAU difference grows on the same straight line), with shares rebuilt from their parents where a split must keep its mass balance (Dominican wave 1, GAPS item 11).
   c. A long-term document published by a government body then applies with rule 1 to its figures and measures dated after 2035. Values it dates 2035 or earlier are overruled by the NDC and not used. Without such a document, REPORT gives the gap to the published economy-wide 2050 figure where one exists.
5. History: every value of NDC and LTS for years up to 2024 equals BAU. The B1 runners round policy rows to 4 decimals against unrounded BAU values, so set history in the runner, as wave 1 did: before printing, every policy value of a year up to `history_end_year` (read from `config/scenarios/rules/stage_controller.csv` through `lac_tables.py`) takes the BAU value of the same key, and a key BAU lacks takes the parameter default of `B1_Default_Param.xlsx`. Log every value set in `history_identity.csv`. Where BAU history itself is wrong, fix it in BAU from a source.
6. Costs (Luis, 29 November, decision j): the same cost in every scenario. Where BAU holds a cost of 0 and a policy scenario a value on the same technology, parameter and year, BAU takes the policy value. Where both hold different non-zero values, keep the BAU value in both unless a source says otherwise, and record each case. The scaling never touches cost rows.
7. Registered differences: every input that differs between BAU and NDC or LTS is a policy measure and gets a row in `scenario_difference_register.csv` in your job folder (model, scenario, parameter, technology, years, measure, rule or value id), for your models only. LAC_RULES_FIX makes the suite read every job folder's register. In your clone the suite reads the newest register, which is yours, and you run it only on your models.

### Lessons from wave 1 (Dominican Republic, Ecuador, Jamaica)

- Never edit `config/gates/models.csv`, `gates/` or `config/gates/`. Run the suite from a scratch copy of the root whose `config/gates/models.csv` you regenerate with `_LAC_HUB/gates_20261125T055704Z/scripts/build_models_table.py` after your renames, so it lists BAU, NDC and LTS for your models.
- The A2 compilers write fixed folder names: make each write one folder per activated scenario of `B1_Scenario_Config.xlsx`, and copy into a new policy folder the header-only templates of `A2_Output_Params/Default` (or of the BAU folder) that it lacks. The B1 runners print only into an existing `B1_Output_Params/<scenario>` folder and skip silently otherwise: create the folder.
- Formula cells: scaling only the constants of a row that mixes constants and formulas leaves derived demands at the old values and can make a scenario infeasible. Write each scaled formula cell after 2024 as a number (its scaled value from its stored result); keep formulas up to 2024.
- Workbook cells you write are rounded to the 4 decimals the runners use, so the suite traces them (R7); Excel stores 15 significant digits.
- The B2 results creators need `Executables/local_dataset_creator_0.py`, which is not in the repository: read solved emissions from the runners' per-scenario output tables or the solver output, and leave the tracked `*Output.csv` and `*Input.csv` result tables as they are (known-limitation candidate).
- `sector_run.py` reads status from the B1 log, which interleaves with parallel solves: take status and objective from `sector_solve.py`.
- Run side files that a compile rewrites without a content change (`*.pickle`, `SelectedResults.csv`, tables differing only in row order) are restored to the tracked version.
- `git diff --check` runs with `-c core.whitespace=cr-at-eol` (the pipeline writes CRLF CSV files).

### Facts checked by values at `f4a2d83` (hub 21)

- `main` tree is `fe96f6a18be53df5af1f2eb693b26987d6e702c2`.
- Compiled inputs of each B1-layout sector scenario sit in `<model path>/B1_Output_Params/<scenario>/*.csv`, one row per key with a `Scenario` column. Compare scenarios with that column dropped.
- The suite runs with `py -I gates --point b1 --models <names>` from the repository root. The compile wrapper in check mode and the sector solve scripts are in `_LAC_HUB/gates_20261125T055704Z/scripts/` (`compile_check.py`, `glpsol_wrap.py`, `sector_run.py`, `sector_solve.py`, `build_models_table.py`). The wave 1 job folders hold scripts for every step above (`_LAC_HUB/sectors_dr_20261129T231051Z/scripts/`, `_LAC_HUB/sectors_ecu_20261129T231046Z/scripts/`, `_LAC_HUB/sectors_jam_20261129T231102Z/scripts/`): reuse them.

### Guatemala facts

- Models: GUA_IPPU at `Guatemala/GUA_IPPU` (`A2_Compiler_IPPU.py`, `B1_Base_Scenarios_Adj_Parallel_IPPU.py`) and GUA_WASTE at `Guatemala/GUA_WASTE` (`A2_Compiler_Waste.py`, `B1_Base_Scenarios_Adj_Parallel_Waste.py`), each with scenarios BAU, NDP, NDPhigh, NDPlow, all activated. GUA_AFOLU at `Guatemala/GUA_AFOLU` uses its own layout: parameter tables in `1_Parameters/<scenario>/` (31 files each, BAU, NDC, LTS), scripts `1_csv_generation.py`, `3_append.py`, `7_run_model_mathprog.py`, model file `Long_Model.txt`, data files and results in `2_Model/<scenario>/`. GUA_AFOLU has no `OSeMOSYS_Model.txt`, so it is not in `config/gates/models.csv` and the suite does not read it: step 8 gives it its own checks.
- Scenario mapping, GUA_IPPU and GUA_WASTE: NDP becomes NDC; NDPhigh and NDPlow are removed (record what they held). NDP is the central case, checked by values in the compiled demands (sum of SpecifiedAnnualDemand, model units): GUA_IPPU 2035 NDPhigh 14.388, NDP 14.482, NDPlow 14.576; GUA_WASTE 2035 NDPhigh 185.230, NDP 190.274, NDPlow 195.456; the same order in 2030 and 2050. NDP differs from BAU in 100 keys of each of these parameters from 2026, none in history. Neither model holds a long-term scenario of its own (rule 4b).
- GUA_AFOLU on main: BAU, NDC and LTS present; LTS equals NDC through 2035 in TotalTechnologyAnnualActivityLowerLimit (0 keys), and LTS differs from NDC after 2035 in 165 keys (Deforestacion, Restauracion, AG2 to AG4, GAN1 to GAN3 and others), which stay as the model's own LTS measures. Defects: NDC differs from BAU in 29 lower-limit keys up to 2024 (years from 2016); every scenario carries a non-zero EmissionsPenalty on the emission `servicios_ecosistemicos` (525 rows, BAU 2016 -2,627.66), against the rule that every EmissionsPenalty is 0.
- Suite results on main (`_LAC_HUB/gates_20261125T055704Z/gate_results.csv`, point b1, FAIL): GUA_IPPU R5 48; GUA_WASTE R5 78.
- Cost cells with BAU 0 and a policy value (rule 6): GUA_IPPU 100, 52 and 100 by policy scenario (hub 18 review, for example 2030 REFR_AC_HFC134a CapitalCost 0 against 46.59); count GUA_WASTE and GUA_AFOLU in step 4.
- Published NDC values (GUA-01, NDC 3.0): GUA-T026 IPPU cut 894.4 kt CO2e against BAU in 2035 (3 of 3); GUA-T030 LULUCF cut 0.49 against BAU and GUA-T031 15,895 kt cut in 2035 (both 3 of 3; check they agree on the page and use the conservative one if not); agriculture and waste have projected values only (GUA-P032, GUA-P036), which are never targets: rule 1e for those sectors unless the NDC holds a measure. Record the measures of the NDC's sector tables that have a lever.
- Long-term document GUA-04 (read who published it and whether it is the country's long-term strategy; rule 4c applies only if a government body published it): cumulative cuts to 2050, IPPU 103,000 kt (GUA-T063, 3 of 3), agriculture 753,000 kt (GUA-T064, 2 of 3), LULUCF 1,236,000 kt (GUA-T065, 2 of 3), waste 186,000 kt (GUA-T066, 3 of 3). Read the period each cumulative figure covers and its reference scenario; match each as rule 3 and rule 1d say (the document's cumulative percentage cut against its own reference, applied to the model's cumulative BAU over the same years, the years up to 2035 fixed by the NDC). Economy-wide GUA-T056 (59 percent in 2050) is report only.


## 4. Setup

- Environment: the Anaconda Python the pipeline uses (path in `C:\clw_machine\machine.json`). Run your own scripts with `-I`.
- New sparse clone `C:\clw_sec_gua`: `git clone --filter=blob:none --sparse https://github.com/luviga/clewise-lac.git C:\clw_sec_gua`, then `git sparse-checkout set Guatemala/GUA_AFOLU Guatemala/GUA_IPPU Guatemala/GUA_WASTE config inputs gates _LAC_HUB/ndc_verify_20261121T233937Z _LAC_HUB/ndc_scout_20261121T204620Z _LAC_HUB/align_20261124T021708Z _LAC_HUB/gates_20261125T055704Z _LAC_HUB/sectors_dr_20261129T231051Z _LAC_HUB/sectors_ecu_20261129T231046Z _LAC_HUB/sectors_jam_20261129T231102Z` (root files such as `test_gates.py`, `ao_safe_save.py` and `lac_tables.py` come with the cone), then branch `job/sectors-gua` from `origin/main`. Start check: `git rev-parse origin/main^{tree}` equals `fe96f6a18be53df5af1f2eb693b26987d6e702c2`. If it differs, record the new head, read `git log f4a2d83..origin/main`, and continue only if those commits touch none of your sector model folders.
- Baseline snapshot: copy your sector model folders to `C:\clw_sec_gua_base` before any edit. Temporary files in `C:\clw_sec_gua_tmp`.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_sec_gua\_LAC_HUB\sectors_gua_<stamp>\`. Copy this brief into it; copy `_LAC_HUB/gates_20261125T055704Z/scripts/` into its `scripts\gates\` and `C:\clw_machine\machine.json` beside them (add it to `.git/info/exclude`).
- Long-term and NDC documents: downloaded copies under `C:\clw_scout\_LAC_HUB\ndc_scout_20261121T204620Z\downloads\`, `C:\clw_scout\_LAC_HUB\ndc_verify_20261121T233937Z\downloads\` and `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\` (read only). Copy what you use into your job folder's `downloads\` (gitignored) and record the SHA-256.
- Write only inside `C:\clw_sec_gua`, `C:\clw_sec_gua_base`, `C:\clw_sec_gua_tmp` and `C:\clw_excel_lock`. Inside the clone write only under `Guatemala/GUA_AFOLU/`, `Guatemala/GUA_IPPU/`, `Guatemala/GUA_WASTE/`, `inputs/scenarios/sector_scaling_gua.csv` and your job folder. Never edit `gates/`, `config/gates/`, `config/scenarios/`, the energy models, or another country's folders.
- Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief and the leads file), `C:\clw_rules`, `C:\clw_rules_base`, `C:\clw_rules_tmp`, every other `C:\clw_sec_*` folder, `C:\clw_machine`, `C:\clw_scout`, `C:\clw_scout_ostram`, `C:\clw_scout_venv`, `C:\clw_fix`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- Excel lock, shared with the parallel jobs: before any workbook save or compile that opens Excel, create the folder `C:\clw_excel_lock` (creating a folder is atomic; if it exists, another job holds the lock: wait 30 seconds and retry). Write your job name and the time into `C:\clw_excel_lock\owner.txt`, do the work, close Excel, delete the folder. Hold the lock for one workbook operation at a time, never across a solve. A lock older than 30 minutes is stale: record it in GAPS and remove it.
- Disk: before every solve, check free space on C:. Below 40 GB, delete your own solver output files larger than 100 MB after their results are extracted; still below 40 GB, wait 10 minutes and check again; after two hours record a block and finish every step that needs no solve. Delete solver outputs as soon as results are extracted, whatever the free space.
- At most three background tasks at a time.
- Downloads: normal browser user agent; try the direct link, the publisher's page, a repository mirror and the Wayback Machine before listing a file in `manual_downloads.csv` (URL, what it holds, which values wait for it). The build must rerun unchanged once Luis drops the file into `downloads\manual\`.

## 5. Work

### Step 0. Baseline
Run `test_gates.py`, `test_ao_safe_save.py` and `test_ao_cost_repair_manager.py` (temporary folder set to your tmp folder). Compile and solve every sector model of Guatemala in the base snapshot with its own runner. Record status and objective per scenario in `sector_baseline.csv` and compare with LAC_ALIGN's (`_LAC_HUB/align_20261124T021708Z/sector_baseline.csv`). Extract solved emissions per sector, scenario and year (the labels of rule 1b) into `emissions_baseline.csv`. Run the suite at `b1` on your B1-layout models and record the counts per check in `gate_counts.csv` (they must equal the #20 counts in section 3).

### Step 1. Published values for this country
List every sector row of Guatemala in the #13 table and every sector figure or measure in the NDC and long-term documents that the table lacks. Apply rule 2. Write `sector_targets.csv`: value id, sector, scenario, year, quantity (cut, level or cumulative cut), value, unit in kt CO2e, source id, page, reading status, model and emission label it maps to. Convert units to the model's emission unit with the factor and its source (state the model's unit and how you know it). Map each published measure to a model lever, or record that none exists.

### Step 2. Scenario names and history
Map old scenario names as in section 3. Rename in each model's scenario configuration, recompile, remove folders of removed scenarios with `git rm` (or `git mv` for renames), and record in GAPS what each removed scenario held (its differences from BAU, summarised). A scenario that rule 4a uses keeps its values in the workbook until step 6 has read them; remove it after. Then apply rule 5.

### Step 3. Repairs
1. GUA_AFOLU history: set the 29 NDC keys up to 2024 (and any LTS key) to BAU at their origin in the parameter workbooks or tables `1_csv_generation.py` reads, never as a value in the script. Log them in `history_identity.csv`.
2. GUA_AFOLU penalties: set every EmissionsPenalty of every scenario to 0 at its origin. Record what the credit represented and its values in GAPS (the externality is reported after the solve only from a sourced factor; none is loaded here).
3. GUA_IPPU and GUA_WASTE: check every EmissionsPenalty is 0 in every scenario; set any non-zero value to 0 at its workbook origin.
4. Hydrogen: list any hydrogen technology with open limits in the three models in GAPS as a known-limitation candidate (no change).

### Step 4. Costs
Apply rule 6 to every sector model of Guatemala. Record each cell in `cost_cells.csv` (model, workbook, sheet, cell, technology, parameter, year, BAU before, policy value, BAU after).

### Step 5. NDC scenario
Apply rule 1 sector by sector. Record every factor in `inputs/scenarios/sector_scaling_gua.csv` (country, model, sector, scenario, target year, factor, value id matched, solved value, published value, gap in percent, assumption sentence where the factor is not set by a published figure), and every changed cell in `scaling_cells.csv` (workbook, sheet, cell, BAU value, old NDC value, factor, new value). Published measures loaded under rule 1a go to `measure_cells.csv`.

### Step 6. LTS scenario
Apply rule 4. Through 2035 LTS equals NDC in every value (check by keys). After 2035 apply 4a or 4b, then 4c.

### Step 7. Register
Write the register of rule 7.

### Step 8. Gates
1. Compile-only comparison with the baseline, file by file and key by key (`compile_diff.csv`, `compile_diff_unexplained.csv`). Allowed differences: history rows of NDC and LTS (step 2), repair rows (step 3), cost rows (step 4), measure and scaled rows (steps 5 and 6), renamed or removed scenarios. BAU changes only for repairs, costs and sourced history fixes. Every other difference is a failure: find its cause and fix it; `compile_diff_unexplained.csv` must be empty.
2. `history_identity_check.csv`: zero keys up to 2024 where NDC or LTS differs from BAU.
3. LTS equals NDC through 2035: zero differing keys (`lts_ndc_check.csv`).
4. Every sector model solves OPTIMAL in BAU, NDC and LTS (`solve_status.csv`).
5. `sector_targets_check.csv`: every published figure met within 1 percent, or flagged unreachable with its gap and listed "For the Discussion"; every loaded measure equal to its published value in its year.
6. Scenario names: only BAU, NDC and LTS in the configuration and compiled outputs of these models (`names_left.csv`, scenario fields only).
7. The suite at `b1` on your B1-layout models, from the scratch root of section 3: zero FAIL. Record the counts in `gate_counts.csv`, and every remaining WARN group in REPORT.
   GUA_AFOLU, outside the suite, gets the same checks by your own script (`gua_afolu_checks.csv`): every data file translates with `glpsol --check -m Long_Model.txt -d <data file>`; history identical (gate 2); LTS equals NDC through 2035 (gate 3); every EmissionsPenalty 0; rule 6 holds; every policy difference from BAU in your register; solves OPTIMAL. List under "Known-limitation candidates" that the suite cannot read this model's layout.
8. Every ASSUMPTION sentence and note you wrote passes the word list of section 2 (a scan of your tables; record the scan in `wording_scan.csv`).
9. No model file in the diff; nothing outside the folders of section 4 in the diff; the three test files pass; `git diff --check` clean as in section 3; no file above 50 MB; no em dash in files you wrote; no attribution line in any commit.

### Step 9. Pull request
- Commit 1: workbooks, configuration, runners and compilers, compiled inputs and solved outputs of your sector models. Commit 2: `inputs/scenarios/sector_scaling_gua.csv` and the job folder.
- Push and open one draft pull request titled "LAC_SECTORS_GUA: Guatemala sector scenarios on the published NDC and LTS", body from CHANGES.

## 6. Outputs

All three in the job folder, plain English, no em dashes, the same stamp, committed in commit 2.

`REPORT_LAC_SECTORS_GUA_<stamp>.md`: pull request number; per sector model, the scenarios before and after, the published figures and the solved values for NDC and LTS (table), the factors, the measures loaded, gate results with counts, solve status and objectives; "Decisions for Luis" (anything section 3 sends there, and any reading that moves a headline result).

`GAPS_LAC_SECTORS_GUA_<stamp>.md`: every judgement call and its reason; "For the Discussion"; "Known-limitation candidates"; anything left unchecked; manual downloads; incidents (locks, disk, restarts).

`CHANGES_LAC_SECTORS_GUA_<stamp>.md`: file by file, what changed and why, two or three lines each.
