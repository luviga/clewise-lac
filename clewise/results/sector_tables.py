"""Result tables of the sector and transport models and the comparison with published totals.

    py -I sector_tables.py <results folder> --solves <solve log of the B1 runners>

Writes in <results folder>:
  sector_emissions.csv          country, model, scenario, emission label, year, value, unit: every label with the
                                carbon dioxide token (group co2_token of config/scenarios/emission_labels.csv) of the
                                transport and sector models of config/gates/models.csv, every scenario of the model,
                                read from the solved outputs of the run: the glpsol output of the compiled file where it
                                is kept, else the output table the B1 runner writes beside it (<scenario>_0_Output.csv,
                                column AnnualEmissions); unit from config/results/model_emission_units.csv
  results_runs.csv              gains one row per solve of a sector model (model, scenario, empty case, output, status,
                                objective), from the solve log of the B1 runners that run.py keeps
                                (clewise/pipeline/glpsol_wrap.py); the rows of the energy-chain models stay as
                                results_tables.py wrote them
  published_totals_comparison.csv  one row per published emission total: the energy totals of the newest published
                                values table of the check suite (config/gates/registers, unit kt CO2 eq, the levels it
                                does not load but reports after the solve) beside the energy emissions of the labels of group energy_report of the
                                country (paper_indicators.csv of the same folder); the sector totals of
                                inputs/scenarios/published_sector_totals.csv beside sector_emissions.csv (a level is
                                compared with the scenario, a cut against BAU with BAU minus the scenario); model value
                                empty where the model has no such year, label or unit in kt; signed difference in kt and
                                in percent of the published value. No pass or fail column: the comparison is data.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT  # noqa: E402

ROOT = LT.ROOT
# the reason the published values table gives an energy emission level that is not loaded but reported after the solve
ENERGY_LEVEL_REASON = "not imposed: an emission level"
KT_UNITS = {"kt CO2e": 1.0, "kt CO2 eq": 1.0, "Mt CO2e": 1000.0, "Mt CO2 eq": 1000.0}  # published units read as kt


def _csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _write(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(Path(path).name, len(rows), flush=True)


def models(root=ROOT):
    return [m for m in _csv(Path(root) / "config" / "gates" / "models.csv") if m["kind"] != "energy"]


def country_of(m):
    top = m["path"].split("/")[0]
    return next((c for c in LT.countries() if LT.country_value(c, "country_folder") == top), top)


def emissions_of(folder, scen):
    """{(label, year): value} of one solved scenario of a model folder."""
    out_txt = folder / "Executables" / f"{scen}_0" / f"{scen}_0_output.txt"
    out = {}
    if out_txt.exists():
        from stage3_results import parse_glpk_output
        res = parse_glpk_output(str(out_txt), {"AnnualEmissions"})
        for idx, v in res.get("AnnualEmissions", []):
            out[(idx[1], int(idx[2]))] = out.get((idx[1], int(idx[2])), 0.0) + float(v)
        return out
    tab = folder / "Executables" / f"{scen}_0" / f"{scen}_0_Output.csv"
    if tab.exists():
        with open(tab, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                v = r.get("AnnualEmissions", "")
                if v not in ("", None) and r.get("Emission"):
                    out.setdefault((r["Emission"], int(float(r["Year"]))), float(v))
    return out


def sector_emissions(root=ROOT):
    token = LT.emission("co2_token").upper()
    units = {r["model"]: r for r in _csv(Path(root) / "config" / "results" / "model_emission_units.csv")}
    rows = []
    for m in models(root):
        folder = Path(root) / LT.folder_rel("areas") / m["path"]
        for s in m["scenarios"].split("|"):
            em = emissions_of(folder, s)
            for (lab, y), v in sorted(em.items()):
                if token in lab.upper():
                    rows.append(dict(country=country_of(m), model=m["model"], scenario=s, emission=lab, year=y,
                                     value=v, unit=units.get(m["model"], {}).get("unit", "")))
    return rows


def sector_runs(root, solves):
    """[results_runs rows] of the sector models from the solve log of the B1 runners (the last solve of each file)."""
    if not Path(solves).exists():
        return []
    areas = (Path(root) / LT.folder_rel("areas")).resolve()
    last = {}
    for ln in Path(solves).read_text(encoding="utf-8").splitlines():
        if ln.strip():
            d = json.loads(ln)
            if d.get("output"):
                last[Path(d["output"]).resolve()] = d
    by_path = {m["path"]: m for m in models(root) if m["kind"] == "sector"}
    rows = []
    for out, d in sorted(last.items(), key=lambda kv: str(kv[0])):
        try:
            rel = out.relative_to(areas).as_posix()
        except ValueError:
            continue
        mp = rel.split("/Executables/")[0]
        if mp not in by_path:
            continue
        mo = re.search(r"=\s*([-0-9.eE+]+)", d.get("objective") or "")
        st = (d.get("status") or "").strip()
        rows.append(dict(model=by_path[mp]["model"], scenario=out.parent.name[:-2], case="", output=rel,
                         status="OPTIMAL" if st.upper().startswith("OPTIMAL") else st,
                         objective=mo.group(1) if mo else ""))
    return rows


def published_totals(root, results_dir, sector_rows):
    """Rows of published_totals_comparison.csv (see the module text)."""
    from clewise.gates import config as GC
    thr = GC.thresholds(root)
    pub = GC.latest_job_file(root, thr["register_published"])
    energy_model = {LT.model_path(c): c for c in LT.countries()}
    model_of_country = {}
    for m in _csv(Path(root) / "config" / "gates" / "models.csv"):
        if m["path"] in energy_model:
            model_of_country[energy_model[m["path"]]] = m["model"]
    display = {LT.country_value(c, "display_name"): c for c in LT.countries()}
    ind = defaultdict(float)
    have = set()
    f = Path(results_dir) / "paper_indicators.csv"
    if f.exists():
        with open(f, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["case"] == "" and r["indicator"].startswith("energy_emissions:"):
                    k = (r["model"], r["scenario"], int(r["year"]), r["indicator"].split(":", 1)[1])
                    ind[k] += float(r["value"])
                    have.add(k)
    rows = []
    for r in (_csv(pub) if pub else []):
        if r.get("unit_standard") not in KT_UNITS or not r.get("reason", "").startswith(ENERGY_LEVEL_REASON):
            continue
        c = display.get(r["country"], r["country"])
        mo = model_of_country.get(c, "")
        labs = LT.emissions("energy_report", c) if c in LT.countries() else []
        keys = [(mo, r["scenario"], int(r["year"]), lab) for lab in labs] if r["year"].isdigit() else []
        mv = sum(ind[k] for k in keys) if keys and all(k in have for k in keys) else None
        rows.append(_comparison(r["value_id"], r["country"], "energy", mo, "|".join(labs), "level", r["scenario"],
                                r["year"], float(r["value_standard"]), r["unit_standard"], mv))
    em = defaultdict(float)
    labels_of = defaultdict(set)
    units = {u["model"]: float(u["kt_per_unit"]) for u in _csv(Path(root) / "config" / "results" /
                                                             "model_emission_units.csv")}
    for s in sector_rows:
        em[(s["model"], s["scenario"], s["emission"], int(s["year"]))] = float(s["value"]) * units.get(s["model"], 1.0)
        labels_of[s["model"]].add(s["emission"])
    base = LT.scenario("base")
    for r in _csv(Path(root) / "inputs" / "scenarios" / "published_sector_totals.csv"):
        mo, labs = r["model"], [x for x in r["labels"].split("|") if x] or sorted(labels_of.get(r["model"], []))
        mv = None
        if mo and labs and r["year"].isdigit() and r["unit"] in KT_UNITS:
            y = int(r["year"])
            ks = [(mo, r["scenario"], lab, y) for lab in labs]
            kb = [(mo, base, lab, y) for lab in labs]
            if all(k in em for k in ks) and (r["comparison"] != "cut against BAU" or all(k in em for k in kb)):
                mv = sum(em[k] for k in ks)
                if r["comparison"] == "cut against BAU":
                    mv = sum(em[k] for k in kb) - mv
        try:
            pv = float(r["published_value"])
        except ValueError:
            pv = None
        rows.append(_comparison(r["value_id"], r["country"], r["sector"], mo, "|".join(labs) if mo else "",
                                r["comparison"], r["scenario"], r["year"], pv, r["unit"], mv))
    return rows


def _comparison(vid, country, sector, model, labels, comparison, scen, year, pv, unit, mv):
    k = KT_UNITS.get(unit)
    pkt = pv * k if (pv is not None and k) else None
    d = (mv - pkt) if (mv is not None and pkt is not None) else None
    return dict(value_id=vid, country=country, sector=sector, model=model, labels=labels, comparison=comparison,
                scenario=scen, year=year, published_value=pv if pv is not None else "", unit=unit,
                published_kt="" if pkt is None else pkt, model_kt="" if mv is None else mv,
                difference_kt="" if d is None else d,
                difference_percent="" if (d is None or not pkt) else 100.0 * d / pkt)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--solves", default="")
    a = ap.parse_args(argv)
    root, out = Path(a.root).resolve(), Path(a.out)
    se = sector_emissions(root)
    _write(out / "sector_emissions.csv", se, ["country", "model", "scenario", "emission", "year", "value", "unit"])
    runs = out / "results_runs.csv"
    if runs.exists() and a.solves:
        old = _csv(runs)
        keep = [r for r in old if r["model"] not in {m["model"] for m in models(root) if m["kind"] == "sector"}]
        _write(runs, keep + sector_runs(root, a.solves), ["model", "scenario", "case", "output", "status", "objective"])
    pt = published_totals(root, out, se)
    _write(out / "published_totals_comparison.csv", pt,
           ["value_id", "country", "sector", "model", "labels", "comparison", "scenario", "year", "published_value",
            "unit", "published_kt", "model_kt", "difference_kt", "difference_percent"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
