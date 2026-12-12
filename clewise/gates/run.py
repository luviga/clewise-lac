"""Command line of the check suite.

    py -I -m gates --point <b1|final|results> [--models ...] [--scenarios ...] [--out DIR]
                   [--data-dir DIR] [--b1-data-dir DIR] [--results-file FILE] [--jobs N] [--stage4]

b1       every Executables/<scenario>_0/<scenario>_0.txt the A2 and B1 compile wrote (the scenarios each model's
         configuration lists); the parsed values are also compared with B1_Output_Params/<scenario>.
final    every Executables/<stage3 folder>/<stage3 folder>.txt that stage3_apply.py and the emission cap wrote
         (models that Stage 3 patches, scenarios with a Stage 3 folder in the scenario catalogue).
results  the extracted results of a solved run (results_summary.csv format).
--data-dir reads the data files from a folder that holds a copy of the country folders (the model paths of
         config/gates/models.csv below it, such as the area folder of another clone) instead of this repository;
--b1-data-dir names where the compiled _0 files are, for the provenance of FINAL values (default: the data dir).
--stage4 (final point) adds the Stage 4 files of the energy-chain models found on disk: OPT and LTSOPT (scenario
         catalogue group stage4) and <scenario>_<case> of config/scenarios/stage4_cases.csv. R5 and R14 compare each
         with the file it starts from (OPT with BAU, LTSOPT with LTS, a case with its scenario); R4 compares its history with
         BAU; R7 reads the A2 tables of the Stage 0 to 3 scenario it starts from. A model without Stage 3
         (JAM_TRANSPORT) is read from its compiled files.
R13 (final point with --stage4) reads OPT and LTSOPT against the base scenario: no technology with a released limit
         and a placeholder or absent capital cost stays usable.
R14 (b1 and final) reads every scenario and case that is not the base against the file it starts from: equal in every
         year up to scenario_start_year, except the start year exceptions table and the OPT and LTSOPT build limits.
R1 prints two unchecked counts per model (r1_unchecked_register_rows, r1_unchecked_scenario_years) and the rows of
retired scenarios (r1_retired_register_rows, config/gates/scenario_renames.csv); gate_summary.csv lists them.
Writes gate_results.csv, gate_summary.csv and provenance.csv in --out and exits with 1 when any FAIL is found.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import config as C
from . import gmpl
from .findings import row, write
from .layers import layer_b, layer_p, layer_s
from .results import join_rule_inputs, layer_x
from .standard import (bau_differences, history_identity, layer_r_scenario, load_difference_register,
                       load_value_registers, lts_equals_ndc, opt_placeholder_cost_open, provenance, start_year_identity,
                       renewable_rule_outputs, value_register_check)
from .targets import lts_not_below_ndc, published_targets_exact, published_values_compiled
from .view import View
from .wording import process_word_findings

ROOT = Path(__file__).resolve().parents[2]


def data_file(base: Path, m, scen, point, finals):
    d = base / m["path"] / "Executables"
    if point == "b1":
        return d / f"{scen}_0" / f"{scen}_0.txt"
    f = finals.get(scen, f"{scen}_FINAL_0")
    p = d / f / f"{f}.txt"
    if m["stage3"] != "yes" and not p.exists():
        return d / f"{scen}_0" / f"{scen}_0.txt"  # a model without Stage 3: its compiled file is its final file
    return p


def stage4_scenarios(root, m, data_dir, finals):
    """{name: source} of the Stage 4 files of an energy-chain model found on disk (LAC_STAGE4_INPUTS): the scenarios
    of group stage4 of the scenario catalogue (OPT from the base scenario, LTSOPT from LTS) and the cases of
    config/scenarios/stage4_cases.csv on any scenario (<scenario>_<case>, from that scenario)."""
    if m["kind"] not in ("energy", "transport"):
        return {}
    cat = C.catalogue(root)
    roles = {r["role"]: r["scenario"] for r in cat}
    src = {}
    for r in cat:
        if "stage4" in r.get("groups", "").split("|"):
            src[r["scenario"]] = roles.get("base", "BAU") if r["role"] == "opt" else roles.get("lts", "LTS")
    f = root / "config" / "scenarios" / "stage4_cases.csv"
    cases = list(dict.fromkeys(r["case"] for r in C.read_csv(f))) if f.exists() else []  # a case may have several rows
    names = [s for s in m["scenarios"].split("|") if s] + list(src)
    for s in names:
        for c in cases:
            src[f"{s}_{c}"] = s
    return {k: v for k, v in src.items() if data_file(data_dir, m, k, "final", finals).exists()}


def b1_consistency(m, scen, data, ctx, root, thr):
    """S0: the parsed data file holds the values of B1_Output_Params/<scenario> (the runner's own tables)."""
    folder = C.area(root) / m["path"] / "B1_Output_Params" / scen
    if not folder.exists():
        return
    tol = thr["b1_compare_tol"]
    for f in sorted(folder.glob("*.csv")):
        name = f.stem
        if name not in data.dims:
            continue
        p = data.params.get(name)
        dims = data.dims[name]
        bad, first, n = 0, None, 0
        seen = set()
        for r in C.read_csv(f):
            key = tuple(str(r.get(s, "")).strip() for s in dims)
            key = tuple(k[:-2] if k.endswith(".0") and k[:-2].isdigit() else k for k in key)
            try:
                want = float(r["Value"])
            except (KeyError, ValueError):
                continue
            n += 1
            seen.add(key)
            got = p.get(key) if p is not None else None
            if got is None or abs(got - want) > tol * max(abs(want), abs(got)) + thr["abs_tol"]:
                bad += 1
                first = first or (key, want, got)
        extra = 0
        if p is not None:
            for k, val in p.values.items():
                if k not in seen and (p.default is None or val != p.default):
                    extra += 1
                    first = first or (k, None, val)
        if bad or extra:
            k, want, got = first
            yield row(ctx, "S0", "FAIL", parameter=name, values=f"B1_Output_Params {want} vs data file {got} at {k}",
                      message=f"data file differs from B1_Output_Params/{scen}/{name}.csv: {bad} of {n} table rows "
                              f"differ, {extra} data values not in the table")


def check_model(args):
    m, point, scen_filter, data_dir, b1_dir, root, with_stage4 = (tuple(args) + (False,))[:7]
    thr = C.thresholds(root)
    finals = C.final_folder(root)
    base = m.get("base_scenario") or "BAU"
    out, prov, info = [], [], {}
    ctx0 = dict(model=m["model"], point=point, thr=thr, root=root, base=base)
    scen = [s for s in m["scenarios"].split("|") if s]
    s4 = stage4_scenarios(root, m, data_dir, finals) if (point == "final" and with_stage4) else {}
    if point == "final":
        if m["stage3"] != "yes" and not s4:
            return out, prov, info
        scen = [s for s in scen if s in finals] + list(s4)
    if scen_filter:
        scen = [s for s in scen if s in scen_filter]

    def origin(s):  # the Stage 0 to 3 scenario a Stage 4 file starts from (its A2 tables and compiled file)
        while s in s4:
            s = s4[s]
        return s
    dims = gmpl.model_dims(str(C.area(root) / m["path"] / "OSeMOSYS_Model.txt"))
    datas, views = {}, {}
    t0 = time.time()
    for s in scen:
        ctx = dict(ctx0, scenario=s)
        f = data_file(data_dir, m, s, point, finals)
        if point == "b1" and not (C.area(root) / m["path"] / "B1_Output_Params" / s).exists():
            out.append(row(ctx, "S7", "FAIL", message=f"scenario listed by the model configuration has no compiled "
                                                      f"folder B1_Output_Params/{s}"))
        if not f.exists():
            out.append(row(ctx, "S7", "FAIL", message=f"scenario listed by the model configuration has no data file "
                                                      f"{f.parent.name}/{f.name}"))
            continue
        try:
            d = gmpl.read_data(str(f), dims)
        except Exception as exc:  # a file the parser cannot read is a structural failure
            out.append(row(ctx, "S5", "FAIL", message=f"data file cannot be parsed: {exc}"))
            continue
        datas[s] = d
        for r in d.sets.get("REGION", []) or [""]:
            v = View(d, r, thr)
            views.setdefault(s, v)
            for layer in (layer_s, layer_b, layer_p, layer_r_scenario):
                out.extend(layer(v, ctx))
        if point == "b1":
            out.extend(b1_consistency(m, s, d, ctx, root, thr))
    info["parse_and_scenario_seconds"] = round(time.time() - t0, 1)
    if views:
        regs = load_value_registers(root, thr)
        diffreg, _ = load_difference_register(root, thr)
        cr = dict(ctx0)  # R4, R12 and R5 record here the parameters that no file or table gives a default
        main_views = {s: v for s, v in views.items() if s not in s4}
        roles_ = {r["scenario"]: r["role"] for r in C.catalogue(root)}
        # rule 8 (stage4_apply.hold_base) writes the build limits up to the start year: OPT and LTSOPT, and since
        # LAC_RUN_FIX2 (F1 of 7 December 2026) the NDC and LTS FINAL files and every case
        cr["_rule8"] = set(s4) | ({s for s in main_views if s != base} if point == "final" else set())
        cr["_emission_limit"] = {s for s in s4 if roles_.get(s) in ("opt", "lts_optimal")
                                 or roles_.get(s4.get(s)) in ("opt", "lts_optimal")}  # LTS-OPT limit (solved LTS)
        out.extend(history_identity(m, views, cr, m["stage3"] == "yes"))
        out.extend(lts_equals_ndc(m, main_views, cr, m["stage3"] == "yes"))
        out.extend(start_year_identity(m, views, cr, dict({s: base for s in main_views}, **s4)))
        out.extend(bau_differences(m["path"], main_views, cr, diffreg))
        for s, src in s4.items():  # a Stage 4 file differs from the file it starts from only by its rule
            if s in views and src in views:
                out.extend(bau_differences(m["path"], {src: views[src], s: views[s]}, dict(cr, base=src), diffreg))
        if s4:  # R13: OPT and LTSOPT leave no technology with a placeholder cost open
            roles = {r["scenario"]: r["role"] for r in C.catalogue(root)}
            out.extend(opt_placeholder_cost_open(views, cr, roles))
        views_for_targets = main_views
        if cr.get("_no_default"):
            info["no_default_read_as_0"] = "|".join(sorted(cr["_no_default"]))
        if point == "b1":
            c = dict(ctx0)
            out.extend(value_register_check(m, views, c, regs, diffreg))
            u = c.get("_r1_unchecked", {}).get(m["path"], {})
            info["r1_unchecked_register_rows"] = u.get("register_rows", 0)
            info["r1_unchecked_scenario_years"] = u.get("scenario_years", 0)
            info["r1_retired_register_rows"] = u.get("retired_rows", 0)
            out.extend(published_targets_exact(m, views, dict(ctx0), root))
        out.extend(published_values_compiled(m, views_for_targets, dict(ctx0), root))
        out.extend(lts_not_below_ndc(m, views_for_targets, dict(ctx0), root))
        b1_views = None
        if point == "final":
            b1_views = {}
            for s in views:
                f = data_file(b1_dir, m, origin(s), "b1", finals)
                if f.exists():
                    b1_views[s] = View(gmpl.read_data(str(f), dims), views[s].r, thr)
        c = dict(ctx0, a2_scenario={s: origin(s) for s in s4})
        out.extend(provenance(m, views, c, regs, b1_views, root))
        prov = c.get("_prov", [])
    info["seconds"] = round(time.time() - t0, 1)
    return out, prov, info


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gates")
    ap.add_argument("--point", required=True, choices=["b1", "final", "results"])
    ap.add_argument("--models", nargs="*", default=[])
    ap.add_argument("--scenarios", nargs="*", default=[])
    ap.add_argument("--out", default=".")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--b1-data-dir", default="")
    ap.add_argument("--results-file", default="")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--stage4", action="store_true",
                    help="at the final point, also read the Stage 4 files of the energy-chain models (OPT, LTSOPT and "
                         "the stress cases written by stage4_apply.py); each is compared with the file it starts from")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    thr = C.thresholds(root)
    t0 = time.time()
    rows, prov = [], []
    if a.point == "results":
        f = Path(a.results_file) if a.results_file else C.results_path(root, thr["results_file"])
        ctx = dict(point="results", thr=thr, root=root)
        rows = list(layer_x(root, f, ctx, a.models, a.scenarios))
        print(f"results point: {f}")
    else:
        data_dir = Path(a.data_dir) if a.data_dir else C.area(root)
        b1_dir = Path(a.b1_data_dir) if a.b1_data_dir else data_dir
        ms = [m for m in C.models(root) if (not a.models or m["model"] in a.models) and not m.get("checks")]
        jobs = [(m, a.point, a.scenarios, data_dir, b1_dir, root, a.stage4) for m in ms]
        if a.jobs > 1:
            with ProcessPoolExecutor(max_workers=a.jobs) as ex:
                results = list(ex.map(check_model, jobs))
        else:
            results = [check_model(j) for j in jobs]
        for m, (r, p, info) in zip(ms, results):
            rows.extend(r)
            prov.extend(p)
            if info:
                print(f"{m['model']}: {info}", flush=True)
        if a.point == "final":
            rows.extend(renewable_rule_outputs(root, dict(point="final", thr=thr, root=root)))
            rows.extend(join_rule_inputs(root, dict(point="final", thr=thr, root=root)))  # X12, input form
        # R11 reads the tracked input tables once for the whole repository (no model or scenario)
        rows.extend(process_word_findings(root, dict(point=a.point, thr=thr, root=root)))
    counts = []
    if a.point != "results":
        for m, (r, p, info) in zip(ms, results):
            for k in ("r1_unchecked_register_rows", "r1_unchecked_scenario_years", "r1_retired_register_rows"):
                if k in info:
                    counts.append(("R1", k, m["model"], a.point, info[k]))
    write(rows, out / "gate_results.csv", out / "gate_summary.csv", counts)
    if prov:
        import csv
        with open(out / "provenance.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(prov[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(prov)
    nf = sum(1 for r in rows if r["class"] == "FAIL")
    nw = sum(1 for r in rows if r["class"] == "WARN")
    print(f"point {a.point}: {nf} FAIL, {nw} WARN in {time.time() - t0:.1f}s -> {out / 'gate_results.csv'}")
    return 1 if nf else 0


if __name__ == "__main__":
    sys.exit(main())
