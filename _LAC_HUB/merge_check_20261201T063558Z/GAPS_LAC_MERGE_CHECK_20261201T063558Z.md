# GAPS LAC_MERGE_CHECK 20261201T063558Z

## Judgement calls

1. Baseline columns. The #28 `gate_counts.csv` has columns `head` and `final`; `final` holds the counts at the #28
   head (its totals are the brief's 4,349 and 970 WARN), so it is the baseline. The #26 file is read from `count_now`;
   the #25 and #27 files have no point column and were read as `b1`, the only point their REPORTs ran.
2. Changed-path check of step 1. With git's default rename detection the counts match the brief (899 + 663 + 684 =
   2,246) but the listed paths differ in 136 pairs, because each diff pairs deleted and added files on its own. The
   exact comparison was made with `--no-renames` (1,107 + 805 + 818 = 2,730, identical lists). Both are in REPORT.
3. `test_ao_cost_repair_manager.py` stops at import under `py -I` (the flag leaves the repository root off the
   import path). It was run once more without `-I`, where its 4 tests pass. Neither file was changed.
4. `gate_counts.csv` has one column after the seven the brief names: `pull_request`, the pull request each model
   belongs to, used for the per pull request totals.
5. The D2 share needs the reason why R1 leaves each item unchecked, which the suite does not print. A job script
   repeated the R1 loop of `gates/standard.py` with a reason per item; its totals equal the suite's `r1_unchecked`
   for all 24 models. A row counts as D2 when it is unchecked because its `tech` field names a scenario the model no
   longer has (NDCcond, NDCincond, NDP, NDPhigh, NDPlow, DCC, NDCNEW, LTSNEW, LTSOPT, NDCINC).
6. D1 was counted over every parameter of the CR_IPPU BAU and NDC `b1` files, reading an absent key as 0 as R4 and R5
   do, with the suite's own tolerance for "differ".
7. The cause of the three moved R7 counts was tested in a temporary worktree of the #27 head inside
   the job's temporary folder (checking code of the wave 2 base, rebuilt models table, Honduras data files copied
   from the #27 job clone),
   once as checked out and once with the three `A2_Output_Params` folders moved aside and moved back. That worktree
   was removed at cleanup.
8. Order of step 5. Commit 1 was pushed and the draft pull request opened before commit 2, so that the REPORT in
   commit 2 names the pull request number; commit 2 was then pushed to the same branch. No force push.
9. The pull request body is CHANGES with the first line the brief asks for and no attribution line, as in the earlier
   pull requests of the repository.
10. The job's scripts (`copy_data.py`, `analyse.py`, `d2_rows.py`) lived in the job's temporary folder and are not
    committed: the brief lists the job folder files and says no other file. They remain in that folder, which was not deleted
    (see Incidents).
11. The brief copy is kept verbatim, with the folder names and commit hashes it holds, as every earlier brief copy in
    `_LAC_HUB` is. The files this job wrote name clones by their pull request ("the #26 job clone") and commits by
    their role, so they hold no machine path and no commit hash; `source_files.csv` names the source clone the same
    way and records SHA-256 file hashes, which the brief asks for.

## Known-limitation candidates

- R7 depends on files outside the data file: a suite run from a partial copy of a model folder (no
  `A2_Output_Params`) reports more UNTRACED values and gives no sign that a table is missing. The #27 baseline was
  264 WARN too high for this reason. A suite note or a check that the folder exists would stop this.
- D2 is larger than its rows in R1: 1,065 of the 5,209 R1 unchecked items at `b1` (ECU_WASTE 240, GUA_WASTE 495,
  HON_WASTE 330). The align register also names old scenarios in 36 GUA_ENERGY rows and 291 JAM_TRANSPORT rows that R1
  never counts because they name no model parameter.
- D1 stands at 132 CR_IPPU keys on the merged tree.
- `r1_unchecked` mixes units: most reasons count one per register row, but a parseable row whose compiled value is
  neither before nor after counts once per scenario and year (1,626 of the 5,209).
- `test_ao_cost_repair_manager.py` does not run under the `py -I` form the briefs use for tests.
- Pull request file counts made with `git diff --name-only` depend on rename pairing; `--no-renames` gives lists that
  can be compared path by path.

## Left unchecked

- The compiled data files were taken from the job clones as they are; this job did not compile them again. Their
  SHA-256 equals the source, and S0 (data file against the tracked `B1_Output_Params` of the merged tree) reports
  nothing, but the `final` files of the six energy models are not compared with any tracked table by S0.
- The `results` point of the suite was not run (no solve in this job).
- The cause of the HON_AFOLU 446 to 445 move inside #27 itself (named in its GAPS) was not looked at.

## Incidents

- The background shell that ran both suite points reported exit 1, while the suite's own lines in its logs read
  "b1 exit 0" and "final exit 0" and both result files are complete. The exit code of the wrapper came from the shell,
  not from the suite.
- Step 6: the session's safety check refused the removal of the job's temporary folder (8.4 MB: the job's scripts,
  logs, the models table copy, the file lists and the two experiment outputs). It is left for Luis to delete. The
  temporary worktree inside it was removed with `git worktree remove`. This note was added in a commit after the
  job folder commit.
- None of the read-only clones was written; the only git commands run in them were `rev-parse`, `remote get-url`,
  `status` and `sparse-checkout list`, all of which only read.
