# GAPS LAC_SECTORS_HON_FIX 20261130T212507Z

Judgement calls, known-limitation candidates, items left unchecked and incidents of the fix of #27. Tables named here
are in this folder unless a path is given.

## 1. Judgement calls and their reasons

1. **Where the model's own values come from.** The original job kept a copy of the compiled NDC tables of each model
   before its scaling (in its temporary folder). The head NDC differs from that copy in exactly the keys its scaling
   wrote (HON_AFOLU 1,061, HON_IPPU 525, HON_WASTE 251; no other key), so the copy is the model before any factor with
   every other step of the original job applied. The temporary folder was emptied except for that copy. Step 1
   recomputed every cell of `scaling_cells_head.csv` with the scaling formula at factor 1 on that copy (`scripts/
   unscale.py`) and compared it with the `old_ndc_value` column (the brief's "before" column).
2. **Eleven HON_WASTE cells keep the model value.** The LANDFILL and NO_CONTR_OD lower limits of eleven NDC and LTS
   cells (2025, 2029, 2032, 2038, 2041, 2044, 2047, 2049) came out 0.0001 away from the model value: the share of mixed
   collected waste times its total, recomputed and rounded again to 4 decimals. The value the model held is written
   (`unscaled_cells.csv`, check column), so the two limits still add up to the collected mixed waste in every year
   (`sector_targets_check.csv`).
3. **HON_WASTE collection chains.** At factor 1 the split of mixed collected waste between landfill and open dumps is
   the model's own NDC split, the one the original measure step wrote; the chains balance in every year 2025 to 2050
   in NDC and LTS and both published waste measures stay exact.
4. **Formula cells stay numbers.** The original job wrote formula cells after 2024 of the scaled rows as their stored
   results before scaling (its GAPS item 14). Those numbers are the formulas' results at the model's own level, so
   the compiled values equal the model's; restoring the formulas would change more cells for no change in any value.
   The four rounding-edge cells of its GAPS item 18 (AG_CAF 2046, AG_MAI 2050, NDC and LTS) keep 0.4797; they were not
   scaling cells. The 4-decimal search of its GAPS item 17 is no longer needed.
5. **LTS after 2035 without factors.** `scripts/step6_lts_fix.py` reruns rules 4a and 4b on the unscaled NDC and
   writes every LTS key after 2035 that the rules move, or that the original LTS line moved, where the value differs
   from the compiled LTS. In HON_AFOLU 314 cells return to the NDC value: keys whose NDC 2050 value now equals the NDP
   2050 value, which rule 4a keeps at the NDC path (the original line ran there only because the scaled NDC differed
   from the NDP).
6. **Tolerance of rule N2.** A label-year exceeds when LTS - NDC > rel_tol x |NDC| + abs_tol (1e-6 and 1e-7 of
   `config/gates/thresholds.csv`), the form of the suite's bound checks; abs_tol only matters for labels near 0 and
   changes no result here (the smallest excess found was 0.0036 Mt).
7. **Labels of rule N2.** Every solved emission whose name starts with CO2e. HON_AFOLU: CO2e_LULUCF without its rice
   term is the land part, the rice term goes with the nine agricultural category labels (original GAPS item 5), and
   CO2e, CO2e_DE, CO2e_PP and CO2e_sources are read as its energy and transport part. Gas labels (CH4_, N2O_, HFC)
   are not CO2e labels.
8. **Balancing groups of step 3.3** (`work/n2_groups.csv`): each refrigerant demand with the two activity limits of
   the technology that supplies it; the cement inputs with the cap of traditional clinker; the solid waste generation
   with its collection, separation and disposal chain; each wastewater demand with its treatment limits; the two
   landfill gas factors. Only the refrigerant groups of HON_IPPU were hit; the 8 HON_AFOLU enteric fermentation
   factors belong to no group (the methane factors of GA_LEC and GA_CAR are equal in every scenario).
9. **The 336 unchecked HON_WASTE register rows (step 5.4).** They come from `_LAC_HUB/align_20261124T021708Z/
   value_register.csv`, a merged folder: 330 EmissionsPenalty rows (BAU 2023 to 2050 values set to 0, five labels
   RM, FERT_ORG, contam_agua, salud_residuos, turismo_residuos, 33 years each) name the scenario NDCcond or NDCincond
   in their tech field. The suite's register reader drops a row that names something that is not a scenario or set
   member of the model (`gates/standard.py`, `_register_items`), and since #27 the model holds no NDCcond or NDCincond,
   so each such row counts as unchecked (5 x 33 x 2 = 330). The other 6 were unchecked at the original baseline. No
   change was made in the merged folder.
10. **Search for readers of the scaling table (step 5.1).** The clone is sparse and partial, so a search of every
    tracked file would download the whole repository. The checked-out cone (`config/`, `inputs/`, `gates/`, the root
    scripts and the three model folders) was searched with grep, and the rest of `main` with GitHub code search (16
    hits for `sector_scaling`, all under `_LAC_HUB/`). No reader outside `_LAC_HUB/`.
11. **Compile comparison base.** The head copy holds the `B1_Output_Params` folders of the three models; the brief's
    mention of GUA_AFOLU `1_Parameters` and `2_Model` folders does not apply to the Honduras models.
12. **Side files restored.** The compile rewrote `HON_AFOLU/B1_Output_Params/BAU/TotalTechnologyAnnualActivityLower
    Limit.csv` in a new row order (0 keys differ) and `Blend_Shares_0.pickle`; both are restored to the tracked
    version.
13. **Register.** `_LAC_HUB/sectors_hon_20261130T070115Z/scenario_difference_register.csv` is rebuilt from the
    compiled differences (448 rows; `scripts/step7_register_fix.py`): the model's measures are described at their own
    level and no row names a factor or the scaling table; LTS rows touched by step 3 name rule N2.
14. **Comparison table quantities.** HON-T043 is compared as a share of the model's UTCUTS BAU (its absolute value,
    the model BAU being a net removal). HON-T036 is compared as the cumulative cut 2021-2035 of the livestock labels
    (FERMEN, GESTI, GESTI_N2O), the years the original job used; the document prints no start year (p.29). The NDC's
    own sector BAU values are those the original job read from Tabla 2 (`work/targets_model.csv` of that job), checked
    again on the text of p.24 by counting back from the 2035 row of each column.

## 2. Known-limitation candidates

1. `inputs/scenarios/sector_scaling_dr.csv`, `sector_scaling_ecu.csv`, `sector_scaling_jam.csv`: merged scaling tables
   of other countries that still hold factors other than 1; rule N1 would return them to 1.
2. `_LAC_HUB/align_20261124T021708Z/value_register.csv`: 330 HON_WASTE EmissionsPenalty rows name the removed
   scenarios NDCcond and NDCincond, so the suite cannot check them.
3. `config/gates/models.csv`: still lists BAU|NDP|NDC and BAU|NDCincond|NDCcond for the three models (outside the write
   scope of both jobs).
4. `Honduras/HON_IPPU/B1_Scenario_Config.xlsx`: after rule N2, the LTS refrigerant rows after 2035 hold the NDC values;
   the LTS of this model has no HFC measure of its own beyond the NDC.

## 3. Left unchecked

1. The tracked result tables (`*Output.csv`, `*Input.csv`) of the three models are not regenerated (the B2 creators
   need a script that is not in the repository, original known-limitation candidate 2); they describe the old
   scenarios.
2. The R7 count of HON_AFOLU fell from 446 to 445 WARN; the one limit the suite now traces was not identified.

## 4. Incidents

- Excel lock: every workbook save held the shared Excel lock folder for one save; the folder was seen held by the Guatemala
  fix job once, right after a save of this job; no stale lock met.
- Disk: free space on C: stayed above 135 GB; solver outputs were deleted after reading.
- A search of every tracked file with `git grep` started downloading the blobs of the partial clone; it was stopped
  and replaced by the search of item 10.
- No restart.
- The temporary files of this job (the head copy, the kept unscaled tables, solve and suite outputs) were not
  deleted at the end: the session refused the removal of the temporary folder. They hold no tracked content
  and can be removed by hand.
