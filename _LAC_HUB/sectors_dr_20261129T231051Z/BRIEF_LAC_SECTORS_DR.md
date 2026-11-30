# BRIEF LAC_SECTORS_DR: Dominican Republic sector scenarios on the published NDC and LTS, history and names fixed, every input check passing

Repository: https://github.com/luviga/clewise-lac, `main` at `13fad74` (#20 on #19). No open pull request. Running beside you: LAC_ENERGY_FIX (clone `C:\clw_efix`, energy models only) and possibly two other LAC_SECTORS jobs (clones `C:\clw_sec_*`, one country each).

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready and never merge. Estimate: 6 to 10 hours. Keep `PROGRESS.md` current after every step so a restart of this brief resumes from the last finished step (a restart can happen if the usage window stops you).

## 1. Goal

Make the Dominican Republic sector models (RD_AFOLU, RD_IPPU, RD_WASTE) carry three scenarios only, BAU, NDC and LTS, that follow the published documents, with history identical in every scenario, the same cost in every scenario, and no FAIL of the #20 check suite for these models at the `b1` point. Luis decided the content on 23 November 2026 (hubs 16 and 17) and the cost and repair rules on 29 November (hub 19). Sector models may be solved: they solve in seconds to minutes and the NDC rule needs their solved emissions. The energy models are never solved or edited by this job.

## 2. The standard

- The models run only on externally sourced values, values a rule computes every run from sourced inputs, and labelled ASSUMPTIONs. Every derived value names its inputs and formula. Nothing is stored from an earlier run.
- Every source is downloaded, readable and listed in `sources.csv` (id, title, publisher, year, URL, retrieval date, local copy, SHA-256, what it supports) before a value from it enters a model. CLG documents and Read the Docs pages are leads, never sources; the sources they cite may be used once downloaded (`_LAC_HUB/report_cited_sources_leads.csv` in `MODELS_LAC_5`, read only).
- No value lives in a script: values live in workbooks (written through `ao_safe_save.py`) and CSV tables. Model files (`OSeMOSYS_Model.txt`) stay unchanged.
- Rules in force: names BAU, NDC, LTS only; the NDC is the full commitment, conditional part included; where documents disagree the NDC in force wins through 2035 and the long-term document after 2035; history (years up to 2024) identical in every scenario; LTS equals NDC through 2035; every EmissionsPenalty is 0; hydrogen out of every model.
- Writing: plain English, no em dashes, in every file you write. Commits and the pull request carry no "Co-Authored-By" line and no "Generated with Claude Code" line; check `git log -1 --format=%B` after each commit and amend if one appears. REPORT, GAPS and CHANGES name pull requests by number and quote no commit hashes. Tracked files hold no machine paths and no figures from model results in docs.
- Every ASSUMPTION sentence states the value with its unit and years, the reason in plain words, and a check against a public document where one exists. It never mentions jobs, agents, pull requests, earlier runs, or what could not be found.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is.

## 3. Decisions taken and facts checked by values

### Rules for every country

1. NDC rule, per sector model, in this order (Luis, 23 November):
   a. Published sector measures load first, where the model has a lever for them. A measure with no lever goes to GAPS.
   b. Published sector figures are then met within 1 percent by scaling the model's own NDC measures. A cut against BAU is matched as the model's NDC cut against the model's BAU; an emission level as the model's level. The emission compared is the model's single CO2e label of that sector, never a sum of gas labels.
   c. Scaling: for every value in which the NDC differs from BAU in that sector model, NDC value = BAU value + f x (current NDC value - BAU value), one factor f per sector model and target year, linear in f between target years, f held after the last target year. Find f by solving and adjusting (secant method, at most 10 solves per target year). Physical bounds hold: no share below 0 or above 1, no negative activity.
   d. A figure the model cannot reach: the scenario solves at the factor closest to the figure that is still OPTIMAL; record it in `sector_targets_check.csv` as unreachable with the gap, and list it under "Decisions for Luis".
   e. Where neither a published figure nor a published measure exists for a sector, the model's existing NDC measures stay, each labelled ASSUMPTION. Where the model has no NDC scenario for that sector, NDC equals BAU, labelled ASSUMPTION.
2. Which published values may load: rows of `_LAC_HUB/ndc_verify_20261121T233937Z/scenario_values.csv` with `check_status` "3 of 3" load directly. A "2 of 3" row gets a third reading from the downloaded document first (page, number, unit in `third_readings.csv`) and loads only if it agrees. A sector figure or measure in the NDC or long-term document that the table lacks gets three independent readings before use.
3. A document with several pathways for one sector: use the one it names as its mitigation or strategy pathway. Reference or trend projections are never targets; report them beside the model BAU.
4. LTS rule: LTS equals NDC through 2035 in every value. After 2035, the long-term document's sector figures and measures apply with rule 1. A long-term document counts when a government body has published it. Without one, the NDC sector measures continue after 2035 at their 2030 to 2035 pace (the NDC minus BAU difference grows on the same straight line), labelled ASSUMPTION, and REPORT gives the gap to the published economy-wide 2050 figure where one exists. A long-term value dated 2035 or earlier is overruled by the NDC and not used.
5. History: every value of NDC and LTS for years up to 2024 equals BAU. Where BAU history itself is wrong, fix it in BAU from a source.
6. Costs (Luis, 29 November, decision j): the same cost in every scenario. Where BAU holds a cost of 0 and a policy scenario a value on the same technology, parameter and year, BAU takes the policy value (a technology used only in the policy scenario has the same price in BAU). Where both hold different non-zero values, keep the BAU value in both unless a source says otherwise, and record each case.
7. Registered differences: every input that differs between BAU and NDC or LTS is a policy measure and gets a row in the scenario difference register (check R5). Write `scenario_difference_register.csv` in your job folder carrying every row of `_LAC_HUB/align_20261124T021708Z/scenario_difference_register.csv` unchanged plus one row per policy measure of your models (model, scenario, parameter, technology, years, measure, rule or value id). The suite reads the register of the latest job folder by stamp, which in your clone is yours.

### Facts checked by values at `13fad74` (hub 19, from the #20 run on main)

- `main` tree is `eb8cfc6200557b651274a5600b65740e39ff9d96`.
- Compiled inputs of each sector scenario sit in `<model>/B1_Output_Params/<scenario>/*.csv`, one row per key with a `Scenario` column. Compare scenarios with that column dropped.
- `config/gates/models.csv` lists each model's runner, compiler and activated scenarios. The suite runs with `py -I gates --point b1 --models <names>` from the repository root; the compile wrapper in check mode and the sector solve scripts are in `_LAC_HUB/gates_20261125T055704Z/scripts/` (`compile_check.py`, `glpsol_wrap.py`) and `_LAC_HUB/align_20261124T021708Z/scripts/` (`sector_run.py`, `sector_solve.py`). LAC_ALIGN's `sector_baseline.csv` holds status and objective per sector scenario after #19.
- Suite results on main for your models (`_LAC_HUB/gates_20261125T055704Z/gate_results.csv`, point b1):
  - RD_AFOLU: B5 FAIL 6 (TRAUTELE 2018 to 2027 residual capacity 0.1322 above maximum capacity 0, TRMOTELE 2018 to 2025 residual 0.2518 above 0, in BAU, NDCcond and NDCincond); R1 FAIL 6 (NDCcond and NDCincond 2018 VariableCost of AG_RIC, AG_COC, AG_CAF still at the values LAC_ALIGN's register replaced: 660.17 to 984.13, 872.07 to 328.48, 1,139.06 to 273.79); R4 FAIL 348 (history differs); R5 FAIL 552.
  - RD_IPPU: R5 FAIL 32. RD_WASTE: R4 FAIL 2, R5 FAIL 46.
  - Cost cells with BAU 0 and a policy value (rule 6): RD_AFOLU 75 per policy scenario (3 technologies), RD_IPPU 100 (4 technologies).

### Dominican Republic facts

- Scenario mapping. RD_AFOLU: activated scenarios BAU, NDCcond, NDCincond; BAU stays, NDCcond becomes NDC, NDCincond removed; LTS built by rule 4. Its tracked `B1_Output_Params/LTS` and `LTSNZ` folders belong to deactivated scenarios, keep old costs and non-zero penalties, and no compile writes them: remove them. RD_IPPU and RD_WASTE: BAU stays, NDCcond becomes NDC, NDCincond removed, LTS built.
- #20 fixed RD_AFOLU's compiler so BAU is regenerated (BAU now holds the costs #19 wrote and no penalty).
- Published sector rows in the #13 table: NDC DR-T037, DR-T038, DR-T040 (2 of 3), DR-T042 (2 of 3): land use cut 2,010 kt CO2e in 2030; waste cuts 138.5 kt CO2e per year and 150.65 kt CO2e in 2030. Check the whole table for any row this list misses.
- No published Dominican long-term strategy was found (the government announced its preparation in 2022). Search once for a long-term strategy or a published government plan with dated sector targets after 2035; record the search in `lts_search.csv`; without one, LTS after 2035 uses the continuation default of rule 4.
- RD_IPPU has no published sector figure or measure in the #13 table: rule 1e applies unless the NDC document holds one.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses (path in `C:\clw_machine\machine.json`). Run your own scripts with `-I`.
- New sparse clone `C:\clw_sec_dr`: `git clone --filter=blob:none --sparse https://github.com/luviga/clewise-lac.git C:\clw_sec_dr`, then `git sparse-checkout set DominicanRepublic config inputs gates _LAC_HUB/ndc_verify_20261121T233937Z _LAC_HUB/ndc_scout_20261121T204620Z _LAC_HUB/align_20261124T021708Z _LAC_HUB/gates_20261125T055704Z` (root files such as `test_gates.py` and `ao_safe_save.py` come with the cone), then branch `job/sectors-dr` from `origin/main`. Start check: `git rev-parse origin/main^{tree}` equals `eb8cfc6200557b651274a5600b65740e39ff9d96`. If it differs, record the new head, read `git log 13fad74..origin/main`, and continue only if those commits touch none of your sector model folders.
- Baseline snapshot: copy your sector model folders to `C:\clw_sec_dr_base` before any edit. Temporary files in `C:\clw_sec_dr_tmp`.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_sec_dr\_LAC_HUB\sectors_dr_<stamp>\`. Copy this brief into it; copy the two script folders above into its `scripts\` and `C:\clw_machine\machine.json` beside them (add it to `.git/info/exclude`).
- Long-term and NDC documents: downloaded copies under `C:\clw_scout\_LAC_HUB\ndc_scout_20261121T204620Z\downloads\`, `C:\clw_scout\_LAC_HUB\ndc_verify_20261121T233937Z\downloads\` and `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\` (read only). Copy what you use into your job folder's `downloads\` (gitignored) and record the SHA-256.
- Write only inside `C:\clw_sec_dr`, `C:\clw_sec_dr_base`, `C:\clw_sec_dr_tmp` and `C:\clw_excel_lock`. Inside the clone write only under `DominicanRepublic/RD_AFOLU/`, `DominicanRepublic/RD_IPPU/`, `DominicanRepublic/RD_WASTE/`, `inputs/scenarios/sector_scaling_dr.csv` and your job folder. Never edit `gates/`, `config/gates/`, `config/scenarios/`, the energy models, or another country's folders.
- Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief and the leads file), `C:\clw_efix`, `C:\clw_efix_base`, `C:\clw_efix_tmp`, every other `C:\clw_sec_*` folder, `C:\clw_machine`, `C:\clw_scout`, `C:\clw_scout_ostram`, `C:\clw_scout_venv`, `C:\clw_fix`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- Excel lock, shared with the parallel jobs: before any workbook save or compile that opens Excel, create the folder `C:\clw_excel_lock` (creating a folder is atomic; if it exists, another job holds the lock: wait 30 seconds and retry). Write your job name and the time into `C:\clw_excel_lock\owner.txt`, do the work, close Excel, delete the folder. Hold the lock for one workbook operation at a time, never across a solve. A lock older than 30 minutes is stale: record it in GAPS and remove it.
- Disk: before every solve, check free space on C:. Below 40 GB, delete your own solver output files larger than 100 MB after their results are extracted; still below 40 GB, wait 10 minutes and check again; after two hours record a block and finish every step that needs no solve. Delete solver outputs as soon as results are extracted, whatever the free space.
- At most three background tasks at a time.
- Downloads: normal browser user agent; try the direct link, the publisher's page, a repository mirror and the Wayback Machine before listing a file in `manual_downloads.csv` (URL, what it holds, which values wait for it). The build must rerun unchanged once Luis drops the file into `downloads\manual\`.

## 5. Work

### Step 0. Baseline
Run `test_gates.py`, `test_ao_safe_save.py` and `test_ao_cost_repair_manager.py` (temporary folder set to your tmp folder). Compile and solve every sector model of Dominican Republic in the base snapshot with its own runner. Record status and objective per scenario in `sector_baseline.csv` and compare with LAC_ALIGN's. Extract solved emissions per sector, scenario and year (single CO2e label) into `emissions_baseline.csv`. Run the suite at `b1` on your models and record the counts per check in `gate_counts.csv` (they must equal the #20 counts above).

### Step 1. Published values for this country
List every sector row of Dominican Republic in the #13 table and every sector figure or measure in the NDC and long-term documents that the table lacks. Apply rule 2. Write `sector_targets.csv`: value id, sector, scenario, year, quantity (cut or level), value, unit in kt CO2e, source id, page, reading status, model and emission label it maps to. Convert units to the model's emission unit with the factor and its source. Map each published measure to a model lever, or record that none exists.

### Step 2. Scenario names and history
Map old scenario names as in section 3. Rename in each model's scenario configuration, recompile, remove folders of removed scenarios from `B1_Output_Params` and `A2_Output_Params` with `git rm` (or `git mv` for renames), and record in GAPS what each removed scenario held (its differences from BAU, summarised). Then set every value of NDC and LTS for years up to 2024 to the BAU value; record each changed key in `history_identity.csv` (model, parameter, key, year, before, after).

### Step 3. Repairs
1. RD_AFOLU B5 (decision h, Luis 29 November): raise the maximum capacity of TRAUTELE and TRMOTELE in every scenario to at least their residual capacity (the existing fleet) in every year the residual capacity is above 0, through the workbook row that writes it; label the rule ASSUMPTION (a maximum below the existing fleet cannot hold). Then compile and solve RD_AFOLU BAU, NDC and LTS. If a solve is still infeasible, find the binding group by values (relax one group of limits at a time on a scratch copy until it solves), fix the wrong data in the workbook from a source or with a labelled ASSUMPTION, and record the trail in `afolu_repair.csv`. Least change.
2. RD_AFOLU R1: find why the 2018 VariableCost of AG_RIC, AG_COC and AG_CAF in NDCcond and NDCincond did not take the register values, fix the cause, and confirm the compiled NDC holds the register values.

### Step 4. Costs
Apply rule 6 to every sector model of Dominican Republic. Record each cell in `cost_cells.csv` (model, workbook, sheet, cell, technology, parameter, year, BAU before, policy value, BAU after).

### Step 5. NDC scenario
Apply rule 1 sector by sector. Record every factor in `inputs/scenarios/sector_scaling_dr.csv` (country, model, sector, scenario, target year, factor, value id matched, solved value, published value, gap in percent, ASSUMPTION sentence), and every changed cell in `scaling_cells.csv` (workbook, sheet, cell, BAU value, old NDC value, factor, new value).

### Step 6. LTS scenario
Apply rule 4. Through 2035 LTS equals NDC in every value (check by keys). After 2035 apply rule 1 to the long-term figures, or the continuation default.

### Step 7. Register
Write the register of rule 7.

### Step 8. Gates
1. Compile-only comparison with the baseline, file by file and key by key (`compile_diff.csv`, `compile_diff_unexplained.csv`). Allowed differences: history rows of NDC and LTS (step 2), repair rows (step 3), cost rows (step 4), scaled rows (steps 5 and 6), renamed or removed scenarios. BAU changes only for repairs, costs and sourced history fixes. Every other difference is a failure: find its cause and fix it; `compile_diff_unexplained.csv` must be empty.
2. `history_identity.csv`: zero keys up to 2024 where NDC or LTS differs from BAU.
3. LTS equals NDC through 2035: zero differing keys.
4. Every sector model solves OPTIMAL in BAU, NDC and LTS (`solve_status.csv`).
5. `sector_targets_check.csv`: every published figure met within 1 percent, or flagged unreachable with its gap.
6. Scenario names: only BAU, NDC and LTS in the configuration and compiled outputs of these models (`names_left.csv`, scenario fields only).
7. The suite at `b1` on your models: zero FAIL. Record the counts in `gate_counts.csv`, and every remaining WARN group in REPORT.
8. No `OSeMOSYS_Model.txt` in the diff; nothing outside the folders of section 4 in the diff; the three test files pass; `git diff --check` clean; no file above 50 MB; no em dash in files you wrote; no attribution line in any commit.

### Step 9. Pull request
- Commit 1: workbooks, configuration and compiled inputs and solved outputs of your sector models. Commit 2: `inputs/scenarios/sector_scaling_dr.csv` and the job folder.
- Push and open one draft pull request titled "LAC_SECTORS_DR: Dominican Republic sector scenarios on the published NDC and LTS", body from CHANGES.

## 6. Outputs

All three in the job folder, plain English, no em dashes, the same stamp, committed in commit 2.

`REPORT_LAC_SECTORS_DR_<stamp>.md`: pull request number; per sector model, the scenarios before and after, the published figures and the solved values for NDC and LTS (table), the factors, gate results with counts, solve status and objectives; "Decisions for Luis" (unreachable figures with numbers, and anything section 3 sends there).

`GAPS_LAC_SECTORS_DR_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; anything left unchecked; manual downloads; incidents (locks, disk, restarts).

`CHANGES_LAC_SECTORS_DR_<stamp>.md`: file by file, what changed and why, two or three lines each.
