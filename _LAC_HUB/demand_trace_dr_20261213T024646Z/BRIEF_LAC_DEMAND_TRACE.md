# BRIEF LAC_DEMAND_TRACE: the basis of every demand, grid loss and GDP input of one country's energy model, traced to official sources, with no model value changed

Repository: https://github.com/luviga/clewise-lac, `main` at `e05dc05` (tree `deb9b9ff484a92f274f6ed9eeccea0b2f9389d26`, #34 squash-merged on 12 December 2026). No open pull request.

This brief is run once per country, as parallel jobs. The launch prompt names the country: one of CR (Costa Rica), DR (Dominican Republic), ECU (Ecuador), GUA (Guatemala), HON (Honduras), JAM (Jamaica). Below, `<cc>` is that code in lower case and `<Country>` its name. Do the work for that country only. Other country jobs may run at the same time in their own clones; never touch their folders.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the best-backed option that is easiest to explain and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push. Estimate: 4 to 6 hours on Opus (Ecuador and Jamaica 5 to 7). Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

Demand drives every model, and the constraints of every scenario sit on the demand levels. Luis decided on 12 December 2026 (decision Q, hub 34) that demand is not replaced by a common method. Its basis is traced and explained instead: for every demand row of the country's energy model, where its history comes from, how its projection was made, and from which official source. The same for the grid loss factors and for the GDP path and elasticities that drive the transport demands. A row that cannot be explained becomes a recalculation candidate for Luis to decide, one country at a time. Nothing in the model changes in this job.

Luis's rule for the explanation: it must be easy to explain. No contortions to reproduce a number. If a value can only be matched by a chain of guesses, it is unexplained.

## 2. The standard

Sources, in this order of preference:

1. National official sources: the energy balance and statistics of the energy ministry or secretariat, the system operator and the regulator, the statistics institute, the central bank, and national energy plans or outlooks published by the government. Prefer a document Luis can download and open (PDF, XLSX).
2. International official sources only where no national official source holds the value: OLADE (SIELAC), UN statistics, IEA, IMF World Economic Outlook, World Bank.
3. Anything else (papers, consultancy reports, news) is a lead, never a source.

Never a source, always a lead: any internal file (workbook, sheet, cell, CSV of this repository, handover, job output, local path), CLG's own documentation (endrch-hon.readthedocs.io, jam-lts.readthedocs.io, lts-rd.readthedocs.io) and the CLG GitHub models. Use those to find the external documents they cite; only those documents, once downloaded and read, count.

Every source you cite: open it in this job, read the value on its page, record title, issuer, year, URL, page or table and the value as printed. Download it into your job folder `downloads/` (ignored by Git). If a page cannot be opened or downloaded, record it in `manual_downloads.csv` (URL, title, what it would settle) for Luis to fetch by hand, and treat the value as not yet sourced.

ASSUMPTION sentences, where you propose one: state the value with unit and coverage, the plain reason, and a check against a public document; never mention jobs, hubs, files of this repository, or what was not found ("not found", "kept as used", "retained" are not reasons).

Tracked documents: plain English, no em dashes, no machine paths, no hash values, pull requests by number.

Scope is frozen. Do only what section 5 lists. Anything new you find goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is. Do not fix it. No model file, workbook, input table or config row changes.

## 3. Facts already checked by values (hub 34, at `e05dc05`)

- The demands of each energy model are set in `A1_Outputs/A-O_Demand.xlsx` of the model folder (sheet `Demand_Projection`; variants `A-O_Demand_COMPLETED.xlsx` and `A-O_Demand_<Country>.xlsx` sit beside it). Column `Projection.Mode` says how each row's future is made: `User defined` (the cells hold finished numbers, no rule and no source recorded), `Flat` (held at the last value), `GDP coupling joint with <demand>` (transport, from `_GDP_Ref.xlsx` and its elasticities). In Costa Rica the column sits further right (headers include `Ref.Cap.BY.Unit`); find it by its header. For Guatemala the hub checked that `A-O_Demand.xlsx` equals the compiled `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv` (E5INDCOK 28.343 PJ in 2024); confirm by value for your country which workbook reaches the compiled file.
- Rows by mode (sheet `Demand_Projection` of `A-O_Demand.xlsx`):

| Model | Folder under areas/ | User defined | Flat | GDP coupling |
|---|---|---|---|---|
| CR | CostaRica/CR_ENERGY/t1_confection | 34 | 11 | 4 |
| DR | DominicanRepublic/RD_ENERGY | 34 | 15 | 5 |
| ECU | Ecuador/ECU_Energy | 62 | 1 | 0 |
| GUA | Guatemala/GUA_ENERGY | 25 | 14 | 4 |
| HON | Honduras/HON_ENERGY | 43 | 10 | 4 |
| JAM | Jamaica/JAM_ENERGY | 82 | 10 | 0 |
| JAM transport | Jamaica/JAM_TRANSPORT | 9 | 12 | 7 |

  The Jamaica job covers both JAM_ENERGY and JAM_TRANSPORT.
- Growth of the typed rows from 2024 to 2050 (rows above 0.5 PJ in 2024): largest Guatemala 7.5 percent a year, Dominican Republic 3.4, Ecuador 2.5, Honduras 4.1, Jamaica 2.4. Guatemala: E5INDCOK grows exactly 7.5 percent every year from 2024 (28.34 PJ in 2024, 62.81 in 2035, 185.86 in 2050) after +134 percent in 2019, +10, -8, +69 (2022) and -5 percent; E5RESLPG, E5INDLPG, E5COMLPG, E5INDGSL and E5COMGSL grow exactly 6.9 percent a year from 2024. The model's GDP table (`_GDP_Ref.xlsx`, sheet GDP) grows 3.8 percent a year.
- A `_GDP_Ref.xlsx` exists in every energy model folder and in JAM_TRANSPORT (sheets GDP, Elasticities, Intensities); its source is not recorded.
- Grid loss ratios (input per unit of output, BAU compiled InputActivityRatio, 2021 / 2030 / 2050): CR ELE_TRN 1.04 and ELE_DTR 1.06; DR ELE_TRANS 1.0165 and ELE_DIST 1.1189; ECU ELE_TRANS 1.0484 / 1.0398 / 1.0398 and ELE_DIST 1.1393; GUA ELE_TRANS 1.033 / 1.033 / 1.0314 and ELE_DIST 1.0 (about 3 percent losses in all); HON ELE_TRANS and ELE_TRANS2 1.394 / 1.4446 / 1.4446 and ELE_DIST 1.0; JAM ELE_TRANS 1.0 and ELE_DIST 1.27. Electricity demand rows are final consumption (fuel E3 level); losses sit in these two steps.
- Ecuador hydrocarbon chain (BAU compiled files, 2021): REF_DSL, REF_GSL, REF_LPG, REF_FOI, REF_JET have lower limits 80.31, 59.13, 4.40, 143.12, 13.74 PJ (upper 84.32, 60.31, 4.49, 145.99, 13.87); REF_FOI makes fuel E1FOI, which no technology uses (a one-character fuel name defect, to be fixed in the next input job); every fuel oil user, the export T5FOIEXP included (demand 88.96 PJ in 2021, 60.51 in 2024), takes E1FO1 from the import DIST_FOI. Crude export T5CRUEXP 678.69 PJ (2021), 729.92 (2024). The national energy balance (Balance Energetico Nacional 2023, chapter 8, recursosyenergia.gob.ec) gives 2021 energy emissions of 38,731 kt CO2 eq by activity, including autoproducers 3,161, own use 1,664 and the gas centre 734 kt; the model counted where fuel is burned gives about 33,330 kt.
- Jamaica (JAM_ENERGY, 2021): REF_DSL 6.0, REF_FOI 26.3, REF_GSL 5.1, REF_JET 1.4, REF_LPG 0.2 PJ lower limits; exports T5FOIEXP 20.25 PJ and T5JETEXP 4.61 PJ demand. Dominican Republic: REF_DSL 12.6, REF_FOI 14.4, REF_GSL 10.6, REF_LPG 1.6 PJ lower limits.
- Earlier downloads are archived read-only in `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\` (folders per job, for example `ndc_scout_20261121T204620Z\downloads\<CC>\`, `ndc_verify_20261121T233937Z\downloads\`, `energy_fix_20261129T224602Z\downloads\`). Look there first for a document already downloaded; cite its original URL, not the local path.

## 4. Setup

- Environment, machine file and PATH as in section 4 of the LAC_RUN brief (copy in `_LAC_HUB/lac_run_20261206T022530Z/`). Run Python with `-I` for your own scripts. No solver is needed.
- New clone: `git clone https://github.com/luviga/clewise-lac C:\clw_dt_<cc>`. Branch `job/demand-<cc>` from `origin/main`. Start check: `git rev-parse HEAD^{tree}` gives `deb9b9ff484a92f274f6ed9eeccea0b2f9389d26`. If `main` has moved, record the new head in REPORT and GAPS, read `git log e05dc05..origin/main`, and continue from it.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_dt_<cc>\_LAC_HUB\demand_trace_<cc>_<stamp>\`; copy this brief into it.
- Write only inside `C:\clw_dt_<cc>`. Read-only, never write: `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, every other `C:\clw_*` folder (the other country jobs run there), anything under Dropbox and OneDrive.

## 5. Work

### Step 1. Inventory

For every row of `Demand_Projection` in the country's demand workbook (both Jamaica models for JAM): demand code, name, unit, mode, the yearly values as compiled (from `B1_Output_Params/BAU/SpecifiedAnnualDemand.csv`; confirm equal to the workbook), the last year that looks observed, and the implied growth: the yearly growth of each projection year, whether it is one constant rate, and the average rate from the last observed year to 2035 and to 2050. Add the row's 2024, 2035 and 2050 fuel use and its emissions at the model's own emission factor of that fuel (kt CO2 eq), so the hub can size each row. Also inventory the loss steps (the ratios of section 3, every year) and `_GDP_Ref.xlsx` (GDP path, elasticities, intensities).

### Step 2. History

For each row, the years up to the last observed year against the national energy balance (or the operator's statistics for electricity) of each year: document, table, page, value as printed, converted to PJ with the conversion stated and sourced, and the difference. A row matches when it is within 2 percent or within 0.05 PJ, whichever is larger (ASSUMPTION: rounding and unit conversion differences of a published balance); list every row that does not, with the size of the difference. Where the model's category does not map one to one onto the balance, say how it maps and check the sum.

### Step 3. Projection basis

For each row with a projection: find the method and source. Start from the leads (the reference lists of the CLG documentation of the country where it exists, the CLG GitHub model, the national energy plan or outlook, the national expansion plan of the operator, any national demand study) and find the official document that holds the projected values or the growth rate. Class each row:

- `sourced`: an official document holds the values or the rate; cite it.
- `method recoverable`: one rule in one sentence, with every input sourced, reproduces the values within the tolerance of step 2 (for example, the observed value grown with the sourced GDP path times a sourced elasticity). Write the rule and its sources.
- `unexplained`: neither. Say what is known (the implied rate, whether it is constant, what it is close to) without guessing a source.

Flat rows: the base value is checked in step 2; the rule is the mode itself. GDP-coupled rows: trace the GDP path, the elasticities and the intensities of `_GDP_Ref.xlsx` the same way (central bank or statistics institute first, IMF World Economic Outlook as the international fallback).

### Step 4. Grid losses

Trace the transmission and the distribution loss of the model (section 3) against the operator's or regulator's published losses for 2018 to 2024 (percent of energy injected, transmission and distribution separately where published). Report the published values, the model's implied percentages, the difference, and whether the ratio held after the last observed year has a source.

### Step 5. Country notes

- ECU only: the hydrocarbon chain from the national energy balance for 2018 to 2024 (chapter on the hydrocarbon chain): crude produced, refined, exported; refinery output by product; imports and exports by product; own use. Set it beside the model's REF_*, DIST_*, EXTT_* limits and the export demands (section 3). Say, product by product, whether the model's refinery output, imports and exports agree with the balance, and whether any forced refinery output exceeds domestic use plus exports (fuel the model would have to discard). Describe in plain words what the model would need so that national production is consumed before imports, without writing it. Then set the model's 2021 to 2023 energy demand by activity beside the balance's emissions by activity (section 3) and say where the difference of about 5,400 kt sits (for example, oil-field autoproducers and own use that the model may not hold).
- JAM and DR only: the refinery output and the exports of the balance against the model's REF_* limits and export demands, as for Ecuador, briefly.
- GUA only: the history jumps of E5INDCOK (section 3) against the national energy balance, and the source, if any, of the constant 7.5 and 6.9 percent rates.

### Step 6. Recalculation candidates

From the `unexplained` rows and the loss steps without a source, list the candidates ranked by their 2050 emissions at the model's factor. For each: the current path in a few values, what is known, and the plain method the country's own official sources would support, if any, with the value it would give in 2035 and 2050. This is a proposal for the hub; no value changes.

### Step 7. Gates

1. `git status --short` shows only your job folder; no file outside it changed.
2. Every row of the inventory appears in the basis table with exactly one class; counts by class add up to the inventory.
3. Every source_id in the tables is in `sources.csv` with a URL and a page or table; every cited document is in `downloads/` or in `manual_downloads.csv`.
4. No internal file, CLG documentation page or CLG repository is a source in any row (search `sources.csv` for those hosts).
5. `git diff --check` clean on your commits.

### Step 8. Pull request

- One commit: the job folder (tables, scripts, the three outputs, PROGRESS.md; `downloads/` stays ignored). Author luviga as the clone is configured; no attribution line, no generated-with line (check `git log -1 --format=%B`), no em dash.
- Push the branch and open one draft pull request titled "LAC_DEMAND_TRACE <Country>: basis of demand, grid losses and GDP inputs, no model change", body taken from CHANGES with the counts by class at the top.

## 6. Outputs

In the job folder, plain English, no em dashes.

Tables: `demand_basis.csv` (one row per demand row: model, code, name, unit, mode, last observed year, implied rates, history check result and source_ids, projection class, rule or method, source_ids, 2024 / 2035 / 2050 PJ and kt CO2 eq, note); `loss_basis.csv`; `gdp_basis.csv`; `sources.csv` (source_id, title, issuer, national or international official, year, URL, archive or download file name, pages or tables used); `manual_downloads.csv`; `recalculation_candidates.csv`; for ECU, JAM and DR `hydrocarbon_chain.csv`.

`REPORT_LAC_DEMAND_TRACE_<CC>_<stamp>.md`: pull request number; counts by class and mode; the history check result with every non-matching row; the loss comparison; the GDP basis; the country notes of step 5; the recalculation candidates in order; gates with counts.

`GAPS_LAC_DEMAND_TRACE_<CC>_<stamp>.md`: every judgement call and its reason; documents that could not be opened; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_DEMAND_TRACE_<CC>_<stamp>.md`: the files of the job folder, one line each.
