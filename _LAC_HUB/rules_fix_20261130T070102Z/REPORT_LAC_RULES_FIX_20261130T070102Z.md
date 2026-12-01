# REPORT LAC_RULES_FIX (stamp 20261130T070102Z)

The scaling results of this report are superseded by `_LAC_HUB/rules_fix2_20261130T212454Z/`: since 30 November 2026 no input is scaled to a published total and no scenario carries an emissions cap.

Pull request #28 (draft), on main after #21. The merged energy and sector inputs now follow the rules of 30 November
(hubs 20 and 21). The check suite reports 0 FAIL at b1 and at final for the eleven models this job may change, and R11
(new) reports 0 FAIL over the tracked input tables. The energy chain was not solved: its data files were only
translated with `glpsol --check`; the four sector models were solved (all 12 runs OPTIMAL).

## Gates

| Gate | Result |
|---|---|
| Suite, b1 (eleven models) | FAIL 412 before, 0 after; WARN 1,590 before, 1,568 after |
| Suite, final (seven energy-chain models) | FAIL 242 before, 0 after; WARN 970 before, 970 after |
| R11 wording, whole repository | 0 FAIL (164 flagged cells on main with the term list of this job) |
| Honduras P2 with r = 0.40 (D9) | no P2 row: the cap stays reachable, r stays 0.40 |
| Every data file translates | 33 compiled and 18 FINAL files, `glpsol --check` |
| Compile diff against the baseline (`compile_diff.csv`) | 13,133 differences, each tied to a step; `compile_diff_unexplained.csv` empty; BAU unchanged |
| History identical (`history_identity.csv`) | 0 keys (FINAL files of the energy chain, compiled files of the others) |
| LTS equals NDC through 2035 (`lts_ndc_check.csv`) | 88 keys, all one kind (below) |
| Sector solves (`solve_status.csv`) | RD_IPPU, RD_WASTE, ECU_WASTE, JAM_WASTE: BAU, NDC, LTS OPTIMAL |
| Sector figures (`sector_targets_check.csv`) | RD_WASTE within 0.02 percent; RD_IPPU and ECU_WASTE in "For the Discussion" (GAPS) |
| Tests | test_gates.py 39 pass (4 new), test_ao_safe_save.py 5 pass, test_ao_cost_repair_manager.py 4 pass |
| `git diff --check` (CR at end of line allowed), files over 50 MB, em dashes, attribution lines | clean, none, none, none |
| `OSeMOSYS_Model.txt` and the folders of the wave 2 jobs | not touched |

Before is the suite on main (scratch worktree, models table regenerated, baseline data). Its FAILs were all R5: R5 read
only the newest register (the Jamaica sector job), so the energy, Dominican and Ecuador rows went unseen. The same
baseline data with R5 reading every register gives 0 R5 FAIL. `gate_counts.csv` holds the counts by point, check,
class and model.

WARN groups after: b1 R4 478 (history of the `_0` files, equalised before Stage 0 and Stage 3; 0 at final), S6 514
(unit and factor notes), S3 444 (dead-end fuels), R8 111 (free unlimited sources), R7 21 (untraced cells of the
sector models, 48 before); final S6 510, S3 387, R8 73.

The 88 LTS-against-NDC keys up to 2035 are the maximum capacity, 2025 to 2035, of eight classes whose restriction
type differs between NDC and LTS. The runners apply one restriction type to every year of a row:
- RD_ENERGY TRAUTELE, TRSUVELE, TRMOTELE, TRBPUELE, TRMBSELE, TRYLFELE (66 keys): the INTRANT values are exact (D2,
  Min/Max), while NDC holds a minimum only; the activity limits equal NDC through 2035.
- CR_ENERGY TRNSUVDSL and TRNTAXDSL (22 keys): with the NDC restriction (Min/Max) the falling LTS path after 2035
  cannot be compiled (the runner stops when a maximum capacity falls), so LTS keeps its own Min; activity limits equal.

Listed under "Decisions for Luis".

## D1. LTS equals NDC through 2035

The compiled check of the five models (step 3.1) found differences beyond the 637 class-year rows of #22: the
Mode_Shift logistic rows of CR, GUA and HON (passenger demands), the Guatemala hybrid block rows, the LTS road
transport demands of ECU_Energy and JAM_ENERGY (Efficiency sheet, 2026 to 2035) and, in the FINAL files of all six
energy models, the power plant limits that Stage 3 writes from the controller (whose LTS and NDC rows rest on separate
Stage 0 solves). Changes: 245 Tech_Adoption cells (CR 37, RD 84, GUA 32, HON 39, JAM_TRANSPORT 53), 142 Efficiency
cells (ECU 48, JAM_ENERGY 94), 14 Electrical cells (GUA), 13 Mode_Shift cells, a 2035 milestone column read from the
configuration in the RD, GUA and JAM_TRANSPORT runners, and one Stage 3 rule (the LTS controller values up to 2035 are
the NDC values). Every changed cell is in `lts_ndc_cells.csv`. The class groups were checked after the write
(`group_check.csv`): only the Costa Rica sedan and SUV groups exceed 1, in 2049 and 2050, as on main.

Compiled LTS class shares (class activity lower limit over the group's), before and after, with NDC:

| Model | Class | LTS before 2030 / 2035 / 2040 / 2050 | LTS after 2030 / 2035 / 2040 / 2050 | NDC 2030 / 2035 / 2040 / 2050 |
|---|---|---|---|---|
| CR_ENERGY | TRNFREHEAHYBDSL | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFREHEALPG | 0.1 / 0.1 / 0.1 / 0.1 | 0.0 / 0.0 / 0.0333 / 0.1 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFREHEANGV | 0.02 / 0.02 / 0.02 / 0.02 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFRELIGHYBDSL | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFRELIGHYBGSL | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFRELIGLPG | 0.1 / 0.1 / 0.1 / 0.1 | 0.0056 / 0.0 / 0.0333 / 0.1 | 0.0056 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFRERAIELE | 0.99 / 0.99 / 0.99 / 0.99 | 0.0 / 0.0 / 0.33 / 0.99 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNFRERAIHYBDSL | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| CR_ENERGY | TRNSEDDSL | 0.0342 / 0.0356 / 0.0371 / 0.04 | 0.0342 / 0.0356 / 0.0371 / 0.04 | 0.0342 / 0.0356 / 0.0371 / 0.04 |
| CR_ENERGY | TRNSEDLPG | 0.0192 / 0.0194 / 0.0196 / 0.02 | 0.0192 / 0.0194 / 0.0196 / 0.02 | 0.0192 / 0.0194 / 0.0196 / 0.02 |
| CR_ENERGY | TRNSUVDSL | 0.295 / 0.2 / 0.1567 / 0.07 | 0.3725 / 0.3744 / 0.2729 / 0.07 | 0.3725 / 0.3744 / 0.3762 / 0.38 |
| CR_ENERGY | TRNSUVLPG | 0.028 / 0.028 / 0.028 / 0.028 | 0.028 / 0.028 / 0.028 / 0.028 | 0.028 / 0.028 / 0.028 / 0.028 |
| CR_ENERGY | TRNTAXDSL | 0.42 / 0.2 / 0.1433 / 0.0299 | 0.42 / 0.42 / 0.29 / 0.0299 | 0.42 / 0.42 / 0.4201 / 0.4199 |
| RD_ENERGY | TRAUTDSL | 0.0455 / 0.0354 / 0.0253 / 0.0051 | 0.0455 / 0.0404 / 0.0287 / 0.0051 | 0.0455 / 0.0404 / 0.0354 / 0.0354 |
| RD_ENERGY | TRAUTELE | 0.109 / 0.3067 / 0.5047 / 0.9 | 0.109 / 0.2067 / 0.3713 / 0.7 | 0.109 / 0.2067 / 0.3047 / 0.3 |
| RD_ENERGY | TRAUTGSL | 0.6542 / 0.5088 / 0.3634 / 0.0727 | 0.6542 / 0.5815 / 0.4119 / 0.0727 | 0.6542 / 0.5815 / 0.5088 / 0.5088 |
| RD_ENERGY | TRAUTLPG | 0.2003 / 0.1558 / 0.1113 / 0.0223 | 0.2003 / 0.178 / 0.1261 / 0.0223 | 0.2003 / 0.178 / 0.1558 / 0.1558 |
| RD_ENERGY | TRBPUDSL | 0.3593 / 0.2794 / 0.1997 / 0.0398 | 0.3593 / 0.3193 / 0.2129 / 0.0 | 0.3593 / 0.3193 / 0.2795 / 0.2794 |
| RD_ENERGY | TRBPUELE | 0.1001 / 0.3001 / 0.5001 / 0.8999 | 0.1001 / 0.1999 / 0.4668 / 1.0001 | 0.1001 / 0.1999 / 0.2999 / 0.2999 |
| RD_ENERGY | TRBPUGSL | 0.424 / 0.3298 / 0.2356 / 0.0471 | 0.424 / 0.3768 / 0.2513 / 0.0 | 0.424 / 0.3768 / 0.3299 / 0.3297 |
| RD_ENERGY | TRBPULPG | 0.1166 / 0.0909 / 0.0648 / 0.013 | 0.1166 / 0.1036 / 0.0692 / 0.0 | 0.1166 / 0.1036 / 0.0907 / 0.0909 |
| RD_ENERGY | TRBTURDSL | 0.3601 / 0.2807 / 0.2007 / 0.04 | 0.3601 / 0.3204 / 0.2267 / 0.04 | 0.3601 / 0.3204 / 0.28 / 0.2807 |
| RD_ENERGY | TRBTURELE | 0.1001 / 0.3005 / 0.4999 / 0.9001 | 0.1001 / 0.2 / 0.433 / 0.9001 | 0.1001 / 0.2 / 0.3004 / 0.2997 |
| RD_ENERGY | TRBTURGSL | 0.424 / 0.3291 / 0.2347 / 0.047 | 0.424 / 0.3763 / 0.2664 / 0.047 | 0.424 / 0.3763 / 0.3288 / 0.3297 |
| RD_ENERGY | TRBTURLPG | 0.1168 / 0.0907 / 0.0646 / 0.013 | 0.1168 / 0.1031 / 0.0737 / 0.013 | 0.1168 / 0.1031 / 0.0907 / 0.0899 |
| RD_ENERGY | TRMBSDSL | 0.3593 / 0.2794 / 0.1996 / 0.0399 | 0.3593 / 0.3194 / 0.2129 / 0.0 | 0.3593 / 0.3194 / 0.2795 / 0.2795 |
| RD_ENERGY | TRMBSELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4667 / 1.0 | 0.1 / 0.2 / 0.3 / 0.3 |
| RD_ENERGY | TRMBSGSL | 0.424 / 0.3298 / 0.2356 / 0.0471 | 0.424 / 0.3769 / 0.2513 / 0.0 | 0.424 / 0.3769 / 0.3298 / 0.3298 |
| RD_ENERGY | TRMBSLPG | 0.1167 / 0.0908 / 0.0648 / 0.013 | 0.1167 / 0.1037 / 0.0692 / 0.0 | 0.1167 / 0.1037 / 0.0908 / 0.0908 |
| RD_ENERGY | TRMOTELE | 0.1043 / 0.3028 / 0.5016 / 0.9001 | 0.1043 / 0.2027 / 0.3016 / 0.3501 | 0.1043 / 0.2027 / 0.3016 / 0.3001 |
| RD_ENERGY | TRMOTGSL | 0.9 / 0.7 / 0.5 / 0.1 | 0.9 / 0.8 / 0.5667 / 0.1 | 0.9 / 0.8 / 0.7 / 0.7 |
| RD_ENERGY | TRSUVDSL | 0.2155 / 0.1676 / 0.1197 / 0.0239 | 0.2155 / 0.1915 / 0.1357 / 0.0239 | 0.2155 / 0.1915 / 0.1676 / 0.1676 |
| RD_ENERGY | TRSUVELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.3667 / 0.7 | 0.1 / 0.2 / 0.3 / 0.3 |
| RD_ENERGY | TRSUVGSL | 0.2612 / 0.2032 / 0.1451 / 0.029 | 0.2612 / 0.2322 / 0.1644 / 0.029 | 0.2612 / 0.2322 / 0.2031 / 0.2031 |
| RD_ENERGY | TRSUVLPG | 0.3414 / 0.2655 / 0.1896 / 0.0379 | 0.3414 / 0.3035 / 0.2149 / 0.0379 | 0.3414 / 0.3035 / 0.2655 / 0.2655 |
| RD_ENERGY | TRSUVNGS | 0.082 / 0.0638 / 0.0456 / 0.0091 | 0.082 / 0.0729 / 0.0516 / 0.0091 | 0.082 / 0.0729 / 0.0638 / 0.0638 |
| RD_ENERGY | TRTAXELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| RD_ENERGY | TRTAXGSL | 0.0179 / 0.0139 / 0.0099 / 0.002 | 0.0179 / 0.0159 / 0.0113 / 0.002 | 0.0179 / 0.0159 / 0.0139 / 0.0139 |
| RD_ENERGY | TRTAXLPG | 0.8821 / 0.6861 / 0.4901 / 0.098 | 0.8821 / 0.7841 / 0.5554 / 0.098 | 0.8821 / 0.7841 / 0.6861 / 0.6861 |
| RD_ENERGY | TRYLFDSL | 0.7184 / 0.5588 / 0.3991 / 0.0798 | 0.7184 / 0.6385 / 0.4523 / 0.0798 | 0.7184 / 0.6385 / 0.5587 / 0.5587 |
| RD_ENERGY | TRYLFELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.3 / 0.5 | 0.1 / 0.2 / 0.3 / 0.3 |
| RD_ENERGY | TRYLFGSL | 0.0379 / 0.0294 / 0.021 / 0.0042 | 0.0379 / 0.0337 / 0.0239 / 0.0042 | 0.0379 / 0.0337 / 0.0295 / 0.0295 |
| RD_ENERGY | TRYLFLPG | 0.1437 / 0.1118 / 0.0798 / 0.016 | 0.1437 / 0.1278 / 0.0905 / 0.016 | 0.1437 / 0.1278 / 0.1118 / 0.1118 |
| RD_ENERGY | TRYTKDSL | 0.8752 / 0.6808 / 0.4861 / 0.0971 | 0.8752 / 0.778 / 0.5511 / 0.0971 | 0.8752 / 0.778 / 0.6806 / 0.6807 |
| RD_ENERGY | TRYTKELE | 0.1001 / 0.2999 / 0.5 / 0.9001 | 0.1001 / 0.2 / 0.4333 / 0.9001 | 0.1001 / 0.2 / 0.3 / 0.2999 |
| RD_ENERGY | TRYTKGSL | 0.0247 / 0.0194 / 0.0139 / 0.0029 | 0.0247 / 0.0221 / 0.0155 / 0.0029 | 0.0247 / 0.0221 / 0.0193 / 0.0192 |
| GUA_ENERGY | TRAUTDSL | 0.04 / 0.03 / 0.02 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| GUA_ENERGY | TRAUTELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| GUA_ENERGY | TRAUTFlex_Fuel | 0.01 / 0.02 / 0.03 / 0.05 | 0.0 / 0.0 / 0.0167 / 0.05 | 0.0 / 0.0 / 0.0 / 0.0 |
| GUA_ENERGY | TRAUTGSL | 0.7016 / 0.5262 / 0.3508 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 / 0.0 |
| GUA_ENERGY | TRBPRELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| GUA_ENERGY | TRBPUELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| GUA_ENERGY | TRMBSDSL | 0.3377 / 0.2658 / 0.1938 / 0.05 | 0.3857 / 0.3618 / 0.2578 / 0.05 | 0.3857 / 0.3618 / 0.3378 / 0.29 |
| GUA_ENERGY | TRMBSELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| GUA_ENERGY | TRMOTELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| GUA_ENERGY | TRMOTFlex_Fuel | 0.01 / 0.02 / 0.03 / 0.05 | 0.01 / 0.0325 / 0.0383 / 0.05 | 0.01 / 0.0325 / 0.055 / 0.1 |
| GUA_ENERGY | TRYLFDSL | 0.2098 / 0.1698 / 0.1299 / 0.05 | 0.2478 / 0.2459 / 0.1806 / 0.05 | 0.2478 / 0.2459 / 0.2439 / 0.24 |
| GUA_ENERGY | TRYLFELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| GUA_ENERGY | TRYTKELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| HON_ENERGY | TRAUTDSL | 0.0833 / 0.1667 / 0.25 / 0.05 | 0.1167 / 0.2333 / 0.1722 / 0.05 | 0.1167 / 0.2333 / 0.35 / 0.35 |
| HON_ENERGY | TRAUTGSL | 0.7194 / 0.4497 / 0.18 / 0.0 | 0.7527 / 0.5163 / 0.3442 / 0.0 | 0.7527 / 0.5163 / 0.28 / 0.3 |
| HON_ENERGY | TRBPUDSL | 0.776 / 0.563 / 0.35 / 0.05 | 0.826 / 0.663 / 0.4586 / 0.05 | 0.826 / 0.663 / 0.5 / 0.55 |
| HON_ENERGY | TRBPUGSL | 0.0267 / 0.0533 / 0.08 / 0.0 | 0.0333 / 0.0667 / 0.0445 / 0.0 | 0.0333 / 0.0667 / 0.1 / 0.1 |
| HON_ENERGY | TRBTURDSL | 0.1168 / 0.2332 / 0.3501 / 0.0498 | 0.1667 / 0.3331 / 0.2389 / 0.0502 | 0.1667 / 0.3331 / 0.5002 / 0.55 |
| HON_ENERGY | TRBTURGSL | 0.6859 / 0.383 / 0.0799 / 0.0 | 0.6928 / 0.3967 / 0.264 / 0.0 | 0.6928 / 0.3967 / 0.1002 / 0.1 |
| HON_ENERGY | TRMBSDSL | 0.493 / 0.3864 / 0.28 / 0.05 | 0.5329 / 0.4665 / 0.3276 / 0.0501 | 0.5329 / 0.4665 / 0.4 / 0.45 |
| HON_ENERGY | TRMBSGSL | 0.3096 / 0.2298 / 0.1499 / 0.0 | 0.3262 / 0.2633 / 0.1754 / 0.0 | 0.3262 / 0.2633 / 0.2001 / 0.2 |
| HON_ENERGY | TRMOTGSL | 0.7927 / 0.5963 / 0.4 / 0.05 | 0.8593 / 0.7297 / 0.5031 / 0.05 | 0.8593 / 0.7297 / 0.6 / 0.65 |
| HON_ENERGY | TRSUVDSL | 0.2998 / 0.2899 / 0.28 / 0.05 | 0.3331 / 0.3566 / 0.2544 / 0.05 | 0.3331 / 0.3566 / 0.38 / 0.4 |
| HON_ENERGY | TRSUVGSL | 0.5029 / 0.3264 / 0.15 / 0.0 | 0.5362 / 0.3931 / 0.2621 / 0.0 | 0.5362 / 0.3931 / 0.25 / 0.25 |
| HON_ENERGY | TRTAXGSL | 0.6061 / 0.4531 / 0.3 / 0.0 | 0.6562 / 0.5531 / 0.3687 / 0.0 | 0.6562 / 0.5531 / 0.45 / 0.5 |
| HON_ENERGY | TRTAXLPG | 0.1932 / 0.1566 / 0.12 / 0.05 | 0.2132 / 0.1966 / 0.1477 / 0.05 | 0.2132 / 0.1966 / 0.18 / 0.15 |
| HON_ENERGY | TRYLFDSL | 0.716 / 0.483 / 0.2501 / 0.05 | 0.7494 / 0.5497 / 0.3831 / 0.05 | 0.7494 / 0.5497 / 0.35 / 0.4 |
| HON_ENERGY | TRYLFGSL | 0.07 / 0.1 / 0.13 / 0.0 | 0.0933 / 0.1467 / 0.0978 / 0.0 | 0.0933 / 0.1467 / 0.2 / 0.2 |
| HON_ENERGY | TRYTKDSL | 0.786 / 0.583 / 0.38 / 0.05 | 0.8259 / 0.663 / 0.4587 / 0.05 | 0.8259 / 0.663 / 0.5 / 0.55 |
| JAM_TRANSPORT | TRAUTDSL |  /  /  /  |  /  /  /  |  /  /  /  |
| JAM_TRANSPORT | TRAUTELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| JAM_TRANSPORT | TRAUTGSL | 0.7193 / 0.4497 / 0.18 / 0.0 | 0.7593 / 0.5297 / 0.3531 / 0.0 | 0.7593 / 0.5297 / 0.3 / 0.3 |
| JAM_TRANSPORT | TRAUTHG |  /  /  /  |  /  /  /  |  /  /  /  |
| JAM_TRANSPORT | TRBPUDSL | 0.7376 / 0.4946 / 0.2449 / 0.0518 | 0.7771 / 0.5653 / 0.394 / 0.0518 | 0.7771 / 0.5653 / 0.3514 / 0.3538 |
| JAM_TRANSPORT | TRBPUELE | 0.1054 / 0.2944 / 0.5005 / 0.8974 | 0.1054 / 0.2002 / 0.4366 / 0.8974 | 0.1054 / 0.2002 / 0.2982 / 0.302 |
| JAM_TRANSPORT | TRBPUGSL |  /  /  /  |  /  /  /  |  /  /  /  |
| JAM_TRANSPORT | TRMBSDSL | 0.4928 / 0.3865 / 0.2799 / 0.05 | 0.5159 / 0.4331 / 0.3053 / 0.05 | 0.5159 / 0.4331 / 0.3502 / 0.3502 |
| JAM_TRANSPORT | TRMBSELE | 0.0997 / 0.3002 / 0.4999 / 0.9002 | 0.0997 / 0.1999 / 0.4331 / 0.9002 | 0.0997 / 0.1999 / 0.3001 / 0.3002 |
| JAM_TRANSPORT | TRMBSGSL | 0.3166 / 0.2434 / 0.1699 / 0.0 | 0.3594 / 0.3296 / 0.22 / 0.0 | 0.3594 / 0.3296 / 0.3001 / 0.3002 |
| JAM_TRANSPORT | TRMOTELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2001 / 0.4334 / 0.9 | 0.1 / 0.2001 / 0.3 / 0.3 |
| JAM_TRANSPORT | TRMOTGSL | 0.8094 / 0.6296 / 0.4499 / 0.05 | 0.876 / 0.763 / 0.5253 / 0.05 | 0.876 / 0.763 / 0.6501 / 0.65 |
| JAM_TRANSPORT | TRSUVDSL | 0.2998 / 0.2899 / 0.28 / 0.05 | 0.3232 / 0.3366 / 0.2411 / 0.05 | 0.3232 / 0.3366 / 0.35 / 0.35 |
| JAM_TRANSPORT | TRSUVELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4333 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| JAM_TRANSPORT | TRSUVGSL | 0.5096 / 0.3398 / 0.17 / 0.0 | 0.5529 / 0.4264 / 0.2843 / 0.0 | 0.5529 / 0.4264 / 0.3 / 0.3 |
| JAM_TRANSPORT | TRTAXELE | 0.1 / 0.3 / 0.5 / 0.9 | 0.1 / 0.2 / 0.4334 / 0.9 | 0.1 / 0.2 / 0.3 / 0.3 |
| JAM_TRANSPORT | TRTAXGSL | 0.8094 / 0.6297 / 0.45 / 0.05 | 0.8761 / 0.763 / 0.5253 / 0.05 | 0.8761 / 0.763 / 0.65 / 0.65 |
| JAM_TRANSPORT | TRYLFDSL | 0.4597 / 0.3698 / 0.28 / 0.05 | 0.483 / 0.4165 / 0.2943 / 0.05 | 0.483 / 0.4165 / 0.35 / 0.35 |
| JAM_TRANSPORT | TRYLFELE | 0.0999 / 0.3 / 0.5 / 0.9 | 0.0999 / 0.2 / 0.4333 / 0.9 | 0.0999 / 0.2 / 0.2999 / 0.3 |
| JAM_TRANSPORT | TRYLFGSL | 0.343 / 0.2466 / 0.15 / 0.0 | 0.3764 / 0.3132 / 0.2088 / 0.0 | 0.3764 / 0.3132 / 0.2501 / 0.25 |
| JAM_TRANSPORT | TRYTKDSL | 0.8093 / 0.6297 / 0.45 / 0.2 | 0.8593 / 0.7297 / 0.5531 / 0.2 | 0.8593 / 0.7297 / 0.6 / 0.55 |
| JAM_TRANSPORT | TRYTKELE | 0.05 / 0.15 / 0.25 / 0.5 | 0.05 / 0.1 / 0.2333 / 0.5 | 0.05 / 0.1 / 0.15 / 0.2 |
| JAM_TRANSPORT | TRYTKFOI | 0.0067 / 0.0133 / 0.02 / 0.0 | 0.0167 / 0.0334 / 0.0222 / 0.0 | 0.0167 / 0.0334 / 0.05 / 0.0 |

Classes written as maxima only show no share (blank).

## D2. INTRANT plan in the Dominican LTS

The plan (GEN-104, archived copy, SHA-256 confirmed) was read three times on PDF p.27 and Tabla 10 p.100
(`third_readings.csv`). Mapping (`intrant_mapping.csv`): private cars (automobiles and jeeps, p.26, p.73) to TRAUTELE
and TRSUVELE; motorcycles to TRMOTELE; buses of public transport (buses, minibuses and microbuses, p.59, p.73) to
TRBPUELE and TRMBSELE; light freight of private companies to TRYLFELE.

| Class | NDC 2035 | LTS 2040 | LTS 2050 (plan) |
|---|---|---|---|
| TRAUTELE, TRSUVELE | 0.20 | 0.37 | 0.70 |
| TRMOTELE | 0.20 | 0.30 (the NDC share, so LTS is never below NDC) | 0.35 |
| TRBPUELE, TRMBSELE | 0.20 | 0.47 | 1.00 |
| TRYLFELE | 0.20 | 0.30 | 0.50 |

The fossil bus and minibus classes fall to 0 in 2050 (a fully electric fleet). R10: no published lever of LTS is below
NDC in any year.

## D3. Blend shares as energy shares

Heating values (AFDC fuel properties p.1, `fuel_heating_values.csv`): ethanol 76,330, biodiesel 119,550, gasoline
116,090 and diesel 128,488 Btu per US gallon, converted with 1,055.06 J per Btu and 3.78541 litres per US gallon to
21.27, 33.32, 32.36 and 35.81 MJ per litre. The rule converts each year's volume share v to e = v x Hb / (v x Hb +
(1 - v) x Hf); `blend_energy_shares.csv` lists every year.

| Country, row | Basis | Published | Compiled before | Compiled after |
|---|---|---|---|---|
| Costa Rica CR-T020 (2027) | volume | 0.10 | 0.10 | 0.0681 |
| Costa Rica CR-T021 (2030, held) | volume | 0.15 | 0.15 | 0.1040 |
| Costa Rica LTS 2050 (NDC pace) | volume | 0.40 | 0.40 | 0.3048 |
| Guatemala GUA-T014 (2026 to 2035, held) | volume | 0.10 | 0.10 | 0.0681 |
| Honduras HON-T024 (2030, held) | energy | 0.05 | 0.05 | 0.05 |
| Ecuador ethanol (Decree 675, from 2026) | volume | 0.10 | no technology | 0.0681 |
| Ecuador biodiesel (Decree 1303, 2030) | volume | 0.05 | no technology | 0.0467 |

## D4. Ecuador waste

W_trend, the 2050 waste emission of the PLANMICC trend scenario, is plotted (Figura 35, PDF p.142) without a printed
value; three readings of the vector line give 5,858.2, 5,825.7 and 5,823.0 Gg CO2e (median 5,825.7 used). W_cc =
2,785 Gg CO2e (Figura 36, p.143). Model BAU 2050 = 14.533 Mt CO2e, so the 2050 target is 14.533 x 2,785 / 5,825.7 =
6.948 Mt CO2e. The LTS factor already sits at the physical bound (8.4892, domestic wastewater demand at 0); the solved
LTS is 11.830 Mt CO2e, 70.3 percent above the target ("For the Discussion"). The computation is in
`inputs/scenarios/sector_scaling_ecu.csv`.

## D5. Jamaica waste

14 LTS limit rows of JAM_WASTE (composting, sanitary landfill, open dumping and their chains, aerobic treatment,
sewers) run on a straight line from the NDC 2035 value to the LTS 2050 value of the model instead of jumping in 2036
(196 cells, `jam_waste_cells.csv`, 4 decimals). BAU, NDC and LTS solve OPTIMAL.

## D6. Wording

`config/gates/process_words.csv` (48 terms) and check R11; 140 cells rewritten (`wording_cells.csv`: blend_shares 76,
biofuel_prices 34, scenario_values 9, thresholds 9, stage_controller 6, sector_scaling_ecu 2, scenario_catalogue 2,
technology_types 1, build_rate_limits 1) and the 24 descriptions of the generated `config/gates/models.csv`. The 120
cells of the brief are among them.

## D7. Dominican measures exact

| Model | Measure | Before (solved) | After | Factor before | Factor after | Published figure 2030 | Solved cut 2030 |
|---|---|---|---|---|---|---|---|
| RD_IPPU | DR-SM-01 HFC 5 percent below BAU in 2030 | 6.41 percent | exact 5 percent (demand and equipment activity) | 1 | 1 | 191.71 kt | 149.50 kt |
| RD_WASTE | DR-SM-02 7 percent of MSW valorised in 2035 | 14.49 percent | exact 7 percent | 0.9458 | 1.0020 | 289.2 kt | 289.14 kt |

The RD_IPPU cut is the same at factors 1.0 and 1.2: no other NDC measure of the model moves CO2e_IPPU. No other
published measure of the RD, ECU or JAM sector models was found loaded as a minimum or maximum.

## D8. Checks table and registers

`gates/models_table.py` builds `config/gates/models.csv` (folder markers in `thresholds.csv`); a test fails when the
tracked table is stale. R5 reads the registers of every dated folder; a test covers a row of an older folder. The
`scenario_difference_register.csv` of this job holds the 676 groups its changes touch; `published_values_loaded.csv`
holds the 635 rows of #22 (6 blend rows now carry the energy share) plus 12 INTRANT rows and the two Dominican
measures.

## D9. Honduras r

P2 finds no row at final with r = 0.40 after the changes: r stays 0.40.

## Decisions for Luis

1. Eight classes keep a restriction type in LTS that differs from NDC, so their maximum capacity before 2036 differs
   (88 keys): the six INTRANT classes are exact as D2 asks; the Costa Rica diesel SUV and taxi rows cannot carry a
   falling Min/Max path in the runner. Accept, or make the INTRANT values minimums only (R6 would then fail), or give
   the runners a restriction by period.
2. RD_IPPU cannot meet the published 191.71 kt cut in 2030 once HFC imports are exactly 5 percent below BAU (149.50 kt,
   22 percent short): the HFC measure is the only NDC measure of the model that moves CO2e_IPPU.
3. ECU_WASTE LTS stays 70 percent above the D4 target at the physical bound of the scaling rule.
4. The LTS Mode_Shift logistic rows of CR, GUA and HON take the NDC parameters in every year; a line after 2035 would
   need a logistic-then-linear rule in the runners.
5. The Stage 3 rule (LTS controller values equal NDC through 2035) and the blend conversion live in `stage3_apply.py`
   and `lac_tables.py`, outside the write scope the brief lists; they are the single places Stage 3 and the runners
   read these values.

GAPS lists every judgement call, "For the Discussion", the known-limitation candidates, what was left unchecked and
the incidents. CHANGES lists the changes file by file.
