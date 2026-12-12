"""The one command of the repository: from the compile of every model to the paper tables in results/.

    py -I run.py [--from STEP] [--to STEP] [--run-name NAME] [--reference DIR] [--reference-results DIR]
    py -I run.py --steps                     list the steps in order
    py -I run.py test                        run every test file, one count line per file
    py -I run.py check --point <point> ...   the check suite (the arguments of python -I clewise/gates)

The steps run in the order of docs/PIPELINE_WORKFLOW.md: the A2 compiler and B1 runner of the six energy models
(config/preparation/Config_country_codes.yaml), then of the transport and sector models (config/gates/models.csv),
and the script steps of each model of kind scripts (config/execution/model_scripts.csv, in their order);
the checks at b1; the scenario rules and Stage 0; Stages 1 and 2 with their tests; Stage 3 (the base scenario solved
before rule 8 writes the NDC and LTS build limits, the checks at final, then the NDC and LTS solves, the emission
caps and the Stage 3 results); Stage 4 (the base files of the models without Stage 3, OPT, LTSOPT and the stress
cases, the base check, the checks at final --stage4, the solves); the result tables of config/results/paper_tables.csv;
the checks at results; the reproduction table when --reference-results is given; results/run_record.csv.
A step that fails, and a check point with a FAIL, stop the run with exit 1; --from restarts at a step.
A solve counts only when that solve wrote its output and the status is OPTIMAL (clewise/pipeline/solve.py deletes an
earlier output before the solver starts); any other solve of Stage 0, Stage 3, Stage 4 or a B1 runner stops the run,
naming the model, the scenario and the status.

--reference DIR: before each solve, each data file is compared byte for byte with the same file of a solved clone
(DIR/<area folder>/<model path>/..., or DIR/<model path>/... for a clone of the earlier layout). A file whose bytes
differ is read by parameter and key (sets as sets): the run stops at the first file whose values differ, naming the
file, the first differing line and the first differing value; a file with the same values in another order is listed
in results/checks/reference_files.csv with every other file compared. The compilers and runners sort every list
they build from a set, so the order of the compiled rows follows the names and no hash seed is set.
--reference-results DIR: after the results, each table of results/ is compared by value with the table of the same
name in DIR (results/checks/reproduction.csv).

Machine paths: the Python interpreter of the pipeline, glpsol and CPLEX are found on PATH or in the untracked file
config/execution/machine.local.json (keys python, glpsol, cplex; see config/execution/machine.example.json). The
folders come from config/execution/paths.csv. Logs, timings and solver logs go to workspace/<run name>/; the tracked
folders receive the stage outputs and the tables of results/ only.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # run with -I
import lac_tables as LT  # noqa: E402
from clewise.gates import config as GC  # noqa: E402

PIPE = ROOT / "clewise" / "pipeline"
RESULTS = LT.folder("results")
CHECKS = LT.folder("checks")
SOLVER_FILES = ("SelectedResults.csv", "cplex.log")  # what GLPK (model files) and CPLEX write into the working folder
SIDE_FILES = ("A1_Outputs", "A2_Structure_Lists.xlsx", "A2_Extra_Inputs")  # tracked files an A2 compiler rewrites


class Stop(Exception):
    pass


# ------------------------------------------------------------------------------------------------ machine and run
def _machine():
    f = ROOT / "config" / "execution" / "machine.local.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


M = _machine()
PY = M.get("python") or sys.executable
GLPSOL = M.get("glpsol") or shutil.which("glpsol") or "glpsol"


def _settings():
    return {r["key"]: r["value"] for r in _csv(ROOT / "config" / "execution" / "run_settings.csv")}


def _csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class Run:
    def __init__(self, a):
        self.a = a
        self.ws = LT.folder("workspace") / a.run_name
        self.ws.mkdir(parents=True, exist_ok=True)
        (self.ws / "tmp").mkdir(exist_ok=True)
        self.env = dict(os.environ)
        dirs = [str(Path(p).parent) for p in (M.get("glpsol"), M.get("cplex")) if p]
        self.env["PATH"] = os.pathsep.join(dirs + [self.env.get("PATH", "")])
        self.env["PYTHONIOENCODING"] = "utf-8"
        self.env["LAC_SOLVE_LOG"] = str(self.ws / "solve_log_raw.csv")
        self.env["TMP"] = self.env["TEMP"] = str(self.ws / "tmp")
        self.set = _settings()
        self.jobs = int(self.set["solve_jobs"])
        self.steps_run = []
        prev = CHECKS / "reference_files.csv"
        self.ref_rows = _csv(prev) if (a.reference and a.start and prev.exists()) else []

    # -------------------------------------------------------------------------------------------- helpers
    def log(self, **kw):
        with open(self.ws / "steps.jsonl", "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(kw) + "\n")
        print(json.dumps(kw), flush=True)

    def sh(self, name, cmd, cwd=None, env=None, ok=(0,)):
        """Run one command with its log in the workspace; stop the run when its exit code is not in ok."""
        lf = self.ws / "logs" / f"{name}.log"
        lf.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        with open(lf, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("$ " + " ".join(str(c) for c in cmd) + "\n")
            fh.flush()
            r = subprocess.run([str(c) for c in cmd], cwd=str(cwd or ROOT), stdout=fh, stderr=subprocess.STDOUT,
                               env=env or self.env, stdin=subprocess.DEVNULL)
        self.log(command=name, exit=r.returncode, seconds=round(time.time() - t0, 1))
        self.tidy(cwd or ROOT)
        if ok is not None and r.returncode not in ok:
            raise Stop(f"{name} exit {r.returncode} (log {lf.relative_to(ROOT).as_posix()})")
        return r.returncode

    def tidy(self, folder):
        """An untracked file a solver wrote into a working folder goes to the workspace."""
        for d, name in [(d, n) for d in {Path(folder), ROOT} for n in SOLVER_FILES]:
            f = d / name
            if f.exists() and not _tracked(f):
                dst = self.ws / "solver_files" / d.relative_to(ROOT).as_posix().replace("/", "__")
                dst.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(dst / f.name))

    def py(self, name, script, *args, cwd=None, isolated=True, ok=(0,)):
        return self.sh(name, [PY] + (["-I"] if isolated else []) + [script, *args], cwd=cwd, ok=ok)

    # -------------------------------------------------------------------------------------------- reference
    def reference_check(self, files):
        """Each data file equals, byte for byte, the file of the same path in the solved clone of --reference."""
        if not self.a.reference:
            return
        ref = Path(self.a.reference)
        areas = LT.folder("areas")
        n = 0
        for f in files:
            f = Path(f).resolve()
            rel = f.relative_to(areas)
            cand = [ref / LT.folder_rel("areas") / rel, ref / rel]
            r = next((c for c in cand if c.exists()), None)
            if r is None:
                raise Stop(f"reference: no file {rel.as_posix()} in the reference clone")
            result = "equal bytes"
            if f.stat().st_size != r.stat().st_size or f.read_bytes() != r.read_bytes():
                with open(f, "rb") as fa, open(r, "rb") as fb:
                    for i, (la, lb) in enumerate(zip(fa, fb), start=1):
                        if la != lb:
                            break
                    else:
                        i, la, lb = i + 1, b"(end of one file)", b""
                first = f"first differing line {i}: {la[:120]!r} against {lb[:120]!r}"
                diff = _value_difference(f, r)
                if diff:
                    raise Stop(f"reference: {rel.as_posix()} differs from the reference; {first}; {diff}")
                result = "same values, another order"
            n += 1
            self.ref_rows.append(dict(file=rel.as_posix(), result=result))
        self.log(reference_check=n, order_only=sum(1 for x in self.ref_rows[-n:] if x["result"] != "equal bytes")
                 if n else 0)
        out = CHECKS / "reference_files.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, ["file", "result"], lineterminator="\n")
            w.writeheader()
            w.writerows(sorted({x["file"]: x for x in self.ref_rows}.values(), key=lambda x: x["file"]))

    # -------------------------------------------------------------------------------------------- solves
    def solve(self, label, runs):
        """runs: [(label, model file, data file, output file)], solved with solve.py, self.jobs at a time."""
        self.reference_check([ROOT / r[2] for r in runs])

        def one(r):
            lab, model, data, out = r
            safe = lab.replace(" ", "_")
            lf = self.ws / "logs" / "solves" / f"{safe}.log"
            lf.parent.mkdir(parents=True, exist_ok=True)
            with open(lf, "w", encoding="utf-8", newline="\n") as fh:
                p = subprocess.run([PY, "-I", str(PIPE / "solve.py"), "-m", model, "-d", data, "-o", out],
                                   cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT, env=self.env,
                                   stdin=subprocess.DEVNULL)
            return lab, p.returncode
        t0 = time.time()
        with ThreadPoolExecutor(self.jobs) as ex:
            res = list(ex.map(one, runs))
        self.tidy(ROOT)
        outs = {r[0]: r for r in runs}
        bad = [_failed_solve(lab, outs[lab][1], outs[lab][3]) for lab, rc in res if rc]
        self.log(command=label, solves=len(runs), failed=len(bad), seconds=round(time.time() - t0, 1))
        if bad:
            raise Stop(f"{label}: not OPTIMAL: {'; '.join(bad)}")

    def solver_runs(self, tag, scenarios=()):
        return LT.solver_runs(tag, list(scenarios))

    def check(self, point, *extra):
        """The check suite at one point; its tables go to results/checks/<point name>/; a FAIL stops the run."""
        name = point + ("_stage4" if "--stage4" in extra else "")
        out = CHECKS / name
        rc = self.py(f"check_{name}", ROOT / "clewise" / "gates", "--point", point, "--out", out, *extra, ok=None)
        rows = _csv(out / "gate_results.csv") if (out / "gate_results.csv").exists() else []
        nf = sum(1 for r in rows if r["class"] == "FAIL")
        self.log(check=name, fail=nf, warn=sum(1 for r in rows if r["class"] == "WARN"))
        if rc or nf:
            raise Stop(f"check point {name}: {nf} FAIL (exit {rc})")

    def energy_chain(self):
        return [r["model"] for r in _csv(ROOT / "config" / "gates" / "models.csv") if r["kind"] in ("energy", "transport")]

    def prune(self, tag):
        """Solver outputs over the size limit of run_settings.csv of the stage folders <scenario>_<tag>_0, deleted
        when free space is below the limit of run_settings.csv (after the steps that read them)."""
        free = shutil.disk_usage(ROOT.anchor).free / 1e9
        if free >= float(self.set["prune_below_free_gb"]):
            return
        big = float(self.set["prune_output_over_mb"]) * 1e6
        n = 0
        for c in LT.countries():
            for f in LT.area(LT.model_path(c), "Executables").glob(f"*_{tag}_0/*_output.txt"):
                if f.stat().st_size > big:
                    f.unlink()
                    n += 1
        self.log(prune=tag, removed=n, free_gb=round(free, 1))

    # -------------------------------------------------------------------------------------------- compile
    def glpsol_wrap(self):
        """A glpsol.bat in the workspace that records each solve of the B1 runners (clewise/pipeline/glpsol_wrap.py)."""
        d = self.ws / "glpsol_wrap"
        d.mkdir(exist_ok=True)
        (d / "glpsol.bat").write_text(f'@echo off\r\n"{PY}" -I "{PIPE / "glpsol_wrap.py"}" %*\r\nexit /b %ERRORLEVEL%\r\n',
                                      encoding="utf-8")
        env = dict(self.env)
        env["PATH"] = str(d) + os.pathsep + env["PATH"]
        env["GLPSOL_WRAP_REAL"] = GLPSOL
        env["GLPSOL_WRAP_LOG"] = str(self.ws / "b1_solves.jsonl")
        return env

    def restore_side_files(self, folder):
        rel = folder.relative_to(ROOT).as_posix()
        sides = [f"{rel}/{s}" for s in SIDE_FILES if (folder / s).exists()]
        if sides:
            subprocess.run(["git", "checkout", "--", *sides], cwd=ROOT, capture_output=True)
            subprocess.run(["git", "clean", "-f", "-q", "--", *sides], cwd=ROOT, capture_output=True)

    def keep_compiled(self, folder):
        """A copy of the compiled <scenario>_0 data files as B1 wrote them (the checks at final read their
        provenance from it, --b1-data-dir), in workspace/<run>/b1_data/<model path>."""
        rel = folder.relative_to(LT.folder("areas"))
        for s in LT.scenarios():
            f = folder / "Executables" / f"{s}_0" / f"{s}_0.txt"
            if not f.exists():
                continue
            dst = self.ws / "b1_data" / rel / "Executables" / f.parent.name / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)

    def a2(self, name, folder, script, mode, compat):
        base, policy = LT.scenario("base"), LT.scenarios("policy")
        a2 = folder / "A2_Output_Params"
        before = {(s, f.name): f.stat().st_mtime_ns for s in [base] + policy for f in (a2 / s).glob("*.csv")}
        time.sleep(float(self.set["mtime_wait_seconds"]))
        cmd = [PY] + ([str(PIPE / "pandas_compat.py")] if compat else []) + [script]
        self.sh(f"{name}_a2", cmd, cwd=folder)
        if mode == "copy_base":
            written = [f for f in (a2 / base).glob("*.csv") if before.get((base, f.name)) != f.stat().st_mtime_ns]
            for s in policy:
                for f in written:
                    shutil.copy2(f, a2 / s / f.name)
        self.restore_side_files(folder)

    def b1(self, m, folder, script, env):
        (folder / "Executables").mkdir(exist_ok=True)
        log = Path(env["GLPSOL_WRAP_LOG"])
        start = log.stat().st_size if log.exists() else 0
        self.sh(f"{m['model']}_b1", [PY, script], cwd=folder, env=env)
        self.keep_compiled(folder)
        self.b1_solves(m, log, start)

    def scripts(self, m, env):
        """The script steps of a model of kind scripts (config/execution/model_scripts.csv, in their order), run from
        its folder with the glpsol wrapper of the B1 runners; then its solves are checked as a B1 runner's."""
        folder = LT.area(m["path"])
        log = Path(env["GLPSOL_WRAP_LOG"])
        start = log.stat().st_size if log.exists() else 0
        steps = sorted((r for r in GC.script_steps(ROOT) if r["model"] == m["model"]), key=lambda r: int(r["order"]))
        for r in steps:
            self.sh(f"{m['model']}_{r['order']}_{Path(r['script']).stem}", [PY, r["script"]] + r["arguments"].split(),
                    cwd=folder, env=env)
        self.b1_solves(m, log, start)

    def b1_solves(self, m, log, start):
        """The solves of a model's compile (the lines glpsol_wrap.py appended to the log after byte start): every
        scenario of the model needs a solve of its data file (clewise/gates/config.py data_file) with exit 0 and
        status OPTIMAL, else the run stops."""
        name = m["model"]
        with open(log, "rb") as fh:
            fh.seek(start)
            recs = [json.loads(x) for x in fh.read().decode("utf-8").splitlines() if x.strip()]
        last = {}
        for r in recs:
            if r.get("output") and r.get("data"):
                last[Path(r["data"]).resolve()] = r
        bad = []
        for s in m["scenarios"].split("|"):
            r = last.get(GC.data_file(ROOT, m, s).resolve())
            if r is None:
                bad.append(f"model {name}, scenario {s}, status no solve")
            elif r["returncode"] != 0 or r["status"] != "OPTIMAL":
                bad.append(f"model {name}, scenario {s}, status {r['status'] or 'no output'} (glpsol exit "
                           f"{r['returncode']})")
        self.log(b1_solves=name, solves=len(last), not_optimal=len(bad))
        if bad:
            raise Stop(f"{name}_b1: not OPTIMAL: {'; '.join(bad)}")

    def step_compile_energy(self):
        env = self.glpsol_wrap()
        models = {r["path"]: r for r in _csv(ROOT / "config" / "gates" / "models.csv")}
        for c in LT.countries():
            folder = LT.area(LT.model_path(c))
            rec = LT.country(c)
            self.a2(c, folder, rec["a2_script"], rec["a2_mode"], str(rec.get("a2_pandas_compat", "")) == "yes")
            self.b1(dict(models[LT.model_path(c)], model=c), folder, rec["b1_script"], env)

    def step_compile_models(self):
        """The transport and sector models of config/gates/models.csv: A2 compiler, then B1 runner (which solves);
        a model of kind scripts: its script steps."""
        env = self.glpsol_wrap()
        for m in _csv(ROOT / "config" / "gates" / "models.csv"):
            if m["kind"] == "energy":
                continue
            if m["kind"] == "scripts":
                self.scripts(m, env)
                continue
            folder = LT.area(m["path"])
            self.a2(m["model"], folder, m["a2_compiler"], "direct", False)
            self.b1(m, folder, m["b1_runner"], env)

    def step_check_b1(self):
        self.register()
        self.check("b1", "--models", *self.energy_chain(), "--jobs", self.set["check_jobs"])

    # -------------------------------------------------------------------------------------------- Stages 0 to 2
    def step_stage0(self):
        self.py("stage0_clean", str(PIPE / "stage0_clean.py"), "--confirm", isolated=False)
        self.py("scenario_rules", str(PIPE / "scenario_rules.py"), "--root", ".", isolated=False)
        self.reference_check([f for c in LT.countries() for s in LT.scenarios()
                              for f in [LT.area(LT.model_path(c), "Executables", f"{s}_0", f"{s}_0.txt")] if f.exists()])
        self.py("stage0_run", str(PIPE / "stage0_run.py"), isolated=False)
        self.solve("stage0_solves", self.solver_runs("S0"))
        for s in ("stage0_collect_outputs", "stage0_capacity_check", "stage0_recommend_shares"):
            self.py(s, str(PIPE / f"{s}.py"), isolated=False)
        self.py("stage0_test", str(ROOT / "tests" / "stage0_test.py"), isolated=False)
        self.prune("S0")

    def step_stage1(self):
        self.py("stage1_share_analyzer", str(PIPE / "stage1_share_analyzer_v16.py"), isolated=False)
        self.py("stage1_test", str(ROOT / "tests" / "stage1_test_v16.py"), "--skip-run", isolated=False)

    def step_stage2(self):
        den = Path(LT.folder_rel("stage0_output")) / "STAGE0_DENOMINATORS.xlsx"
        self.py("stage2_apply", str(PIPE / "stage2_apply_v2.py"), "--root", ".", "--stage0-denom", den, isolated=False)
        self.py("stage2_test", str(ROOT / "tests" / "stage2_test_v2.py"), "--stage0-denom", den, isolated=False)

    # -------------------------------------------------------------------------------------------- Stage 3
    def step_stage3_apply(self):
        self.py("stage3_apply", str(PIPE / "stage3_apply.py"), "--root", ".", "--clean", "--uncap-pp-maxcap",
                isolated=False)
        self.py("stage3_test", str(ROOT / "tests" / "stage3_test.py"), "--root", ".", isolated=False)
        self.py("rule_k_rule_a_tables", str(PIPE / "normal_hydrology.py"), "tables", RESULTS)

    def step_stage3_base(self):
        self.solve("stage3_base_solves", self.solver_runs("FINAL", [LT.scenario("base")]))

    def step_stage3_hold(self):
        self.py("stage3_hold_base_builds", str(PIPE / "stage3_apply.py"), "--root", ".", "--hold-base-builds",
                isolated=False)
        self.register()

    def register(self):
        cl = [self.ws / "stage4" / "opt_classes.csv", self.ws / "stage4" / "ltsopt_classes.csv"]
        self.py("difference_register", str(PIPE / "stage4_apply.py"), "register", "--out",
                RESULTS / "scenario_difference_register.csv", "--classes", *cl)

    def step_check_final(self):
        self.check("final", "--models", *self.energy_chain(), "--jobs", self.set["check_jobs"],
                   "--b1-data-dir", self.ws / "b1_data")

    def step_stage3_policy(self):
        self.solve("stage3_policy_solves", self.solver_runs("FINAL", [s for s in LT.scenarios()
                                                                       if s != LT.scenario("base")]))
        self.py("stage3_emission_cap", str(PIPE / "stage3_emission_cap.py"), "--root", ".", "--glpsol", GLPSOL,
                isolated=False)
        self.py("stage3_results", str(PIPE / "stage3_results.py"), "--root", ".", isolated=False)

    # -------------------------------------------------------------------------------------------- Stage 4
    def stage4_files(self, steps):
        sys.path.insert(0, str(PIPE))
        import clewise  # noqa: F401
        import stage4_run as R4
        return [str(d) for _, _, _, _, d in R4.plan(ROOT, steps, [])]

    def stage4_solve(self, name, steps):
        files = self.stage4_files(steps)
        self.reference_check(files)
        if files:
            self.py(name, str(PIPE / "stage4_run.py"), "--files", *files, "--jobs", self.jobs, "--log",
                    self.ws / "stage4_solves.csv")

    def step_stage4_base(self):
        self.stage4_solve("stage4_base_solves", ["base"])

    def step_stage4_apply(self):
        t = self.ws / "stage4"
        t.mkdir(exist_ok=True)
        log = t / "stage4_apply_log.csv"
        s4 = str(PIPE / "stage4_apply.py")
        for cmd in ("opt", "ltsopt"):
            self.py(f"stage4_{cmd}", s4, cmd, "--log", log, "--classes-out", t / f"{cmd}_classes.csv",
                    "--sets-out", t / f"{cmd}_sets.csv", "--limits-out", t / f"{cmd}_limits.csv")
        scen = LT.scenarios() + [r["scenario"] for r in _csv(ROOT / "config" / "scenarios" / "scenario_catalogue.csv")
                                 if r["role"] == "opt"]
        cases = list(dict.fromkeys(r["case"] for r in _csv(ROOT / "config" / "scenarios" / "stage4_cases.csv")))
        for case in cases:
            self.py(f"stage4_case_{case}", s4, "case", case, "--scenarios", *scen, "--log", log)
        self.py("stage4_tables", s4, "tables", "--out", RESULTS, "--limits", t / "opt_limits.csv",
                t / "ltsopt_limits.csv")
        self.register()
        self.py("stage4_base_check", s4, "base-check", "--out", t / "base_feasibility_check.csv", "--log", log)

    def step_check_final_stage4(self):
        self.check("final", "--stage4", "--models", *self.energy_chain(), "--jobs", self.set["check_jobs"],
                   "--b1-data-dir", self.ws / "b1_data")

    def step_stage4_solves(self):
        self.stage4_solve("stage4_solves", ["opt", "ltsopt", "cases"])

    # -------------------------------------------------------------------------------------------- results
    def step_results(self):
        self.py("results_tables", str(ROOT / "clewise" / "results" / "results_tables.py"), RESULTS, "--jobs",
                self.jobs, "--pace", RESULTS / "pace_limits_by_group.csv")
        self.py("sector_tables", str(ROOT / "clewise" / "results" / "sector_tables.py"), RESULTS, "--solves",
                self.ws / "b1_solves.jsonl")
        self.prune("FINAL")

    def step_check_results(self):
        self.check("results")

    def step_reproduction(self):
        if not self.a.reference_results:
            self.log(reproduction="no --reference-results: not compared")
            return
        self.py("reproduction", str(ROOT / "clewise" / "results" / "reproduction.py"), RESULTS,
                self.a.reference_results, "--out", CHECKS / "reproduction.csv", ok=(0, 1))

    def step_record(self):
        self.py("run_record", str(ROOT / "clewise" / "results" / "run_record.py"), RESULTS / "run_record.csv",
                "--solves", self.ws / "solve_log_raw.csv", "--b1-solves", self.ws / "b1_solves.jsonl",
                "--stage4-solves", self.ws / "stage4_solves.csv", "--steps", self.ws / "steps.jsonl")
        missing = [r["table"] for r in _csv(ROOT / "config" / "results" / "paper_tables.csv")
                   if r["written_by"] != "input" and not (RESULTS / r["table"]).exists()]
        if missing:
            raise Stop(f"paper tables missing from {LT.folder_rel('results')}: {', '.join(missing)}")


STEPS = ["compile_energy", "compile_models", "check_b1", "stage0", "stage1", "stage2", "stage3_apply",
         "stage3_base", "stage3_hold", "check_final", "stage3_policy", "stage4_base", "stage4_apply",
         "check_final_stage4", "stage4_solves", "results", "check_results", "reproduction", "record"]


def _value_difference(f, r):
    """'' when two data files hold the same sets (as sets) and the same parameter values by key; else the first
    difference found. The model file of the folder that holds Executables gives the parameter dimensions."""
    from clewise.gates import gmpl
    model = Path(f).resolve().parents[2] / "OSeMOSYS_Model.txt"
    dims = gmpl.model_dims(str(model))
    a, b = gmpl.read_data(str(f), dims), gmpl.read_data(str(r), dims)
    for name in sorted(set(a.sets) | set(b.sets)):
        sa, sb = set(a.sets.get(name, [])), set(b.sets.get(name, []))
        if sa != sb:
            return f"set {name}: {sorted(sa ^ sb)[:5]} in one file only"
    for name in sorted(set(a.params) | set(b.params)):
        pa, pb = a.params.get(name), b.params.get(name)
        da, db = (pa.default if pa else None), (pb.default if pb else None)
        if da != db:
            return f"{name}: default {da} against {db}"
        va, vb = (pa.values if pa else {}), (pb.values if pb else {})
        if va != vb:
            k = next(k for k in sorted(set(va) | set(vb)) if va.get(k) != vb.get(k))
            return f"{name} {k}: {va.get(k)} against {vb.get(k)}"
    return ""


def _failed_solve(label, model, output):
    """'model <folder>, scenario <scenario>, status <status>' of a solve that does not count (the output, if any,
    was written by this solve: solve.py deletes an earlier one before the solver starts)."""
    out = ROOT / output
    status = "no output"
    if out.exists():
        with open(out, encoding="utf-8", errors="replace") as fh:
            status = next((ln.split(":", 1)[1].strip() for ln in fh if ln.startswith("Status:")), "no status")
    return f"model {Path(model).parent.relative_to(LT.folder_rel('areas')).as_posix()}, scenario " \
           f"{label.split(' ', 1)[-1]}, status {status}"


def _tracked(f):
    r = subprocess.run(["git", "ls-files", "--error-unmatch", str(f)], cwd=ROOT, capture_output=True)
    return r.returncode == 0


def run_tests(machine_py):
    """Every test file of tests/, one count line per file (PASS and FAIL lines read from its output)."""
    den = Path(LT.folder_rel("stage0_output")) / "STAGE0_DENOMINATORS.xlsx"
    files = [("test_gates.py",), ("test_stage4.py",), ("test_solve.py",), ("test_layout.py",), ("test_ao_safe_save.py",),
             ("test_ao_cost_repair_manager.py",), ("stage0_test.py",), ("stage1_test_v16.py", "--skip-run"),
             ("stage2_test_v2.py", "--stage0-denom", str(den)), ("stage3_test.py", "--root", ".")]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    dirs = [str(Path(p).parent) for p in (M.get("glpsol"), M.get("cplex")) if p]
    env["PATH"] = os.pathsep.join(dirs + [env.get("PATH", "")])
    bad = 0
    import re
    for f, *args in files:
        r = subprocess.run([machine_py, str(ROOT / "tests" / f), *args], cwd=str(ROOT), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=env, stdin=subprocess.DEVNULL)
        txt = r.stdout + r.stderr
        p = len(re.findall(r"^\s*\[?PASS|^\s+T\d+\s+\S+\s+PASS\b", txt, re.M))
        n = len(re.findall(r"^\s*\[?FAIL|^\s+T\d+\s+\S+\s+FAIL\b", txt, re.M))
        ran = re.search(r"^Ran (\d+) tests?", txt, re.M)
        extra = f", unittest ran {ran.group(1)}" if ran else ""
        print(f"{f}: exit {r.returncode}, PASS lines {p}, FAIL lines {n}{extra}", flush=True)
        bad += r.returncode != 0
    return 1 if bad else 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["test"]:
        return run_tests(PY)
    if argv[:1] == ["check"]:
        return subprocess.run([PY, "-I", str(ROOT / "clewise" / "gates"), *argv[1:]], cwd=str(ROOT)).returncode
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--steps", action="store_true", help="list the steps and stop")
    ap.add_argument("--from", dest="start", choices=STEPS)
    ap.add_argument("--to", dest="end", choices=STEPS)
    ap.add_argument("--run-name", default="run")
    ap.add_argument("--reference", default="")
    ap.add_argument("--reference-results", default="")
    a = ap.parse_args(argv)
    if a.steps:
        print("\n".join(STEPS))
        return 0
    r = Run(a)
    i0 = STEPS.index(a.start) if a.start else 0
    i1 = STEPS.index(a.end) if a.end else len(STEPS) - 1
    r.log(run=a.run_name, steps=STEPS[i0:i1 + 1])
    for name in STEPS[i0:i1 + 1]:
        t0 = time.time()
        try:
            getattr(r, f"step_{name}")()
        except Stop as e:
            r.log(step=name, stopped=str(e), seconds=round(time.time() - t0, 1))
            print(f"STOPPED at {name}: {e}", flush=True)
            return 1
        r.steps_run.append(name)
        r.log(step=name, done=True, seconds=round(time.time() - t0, 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
