"""Result tables of the sector and transport models and the comparison with published totals.

    py -I sector_tables.py <results folder> --solves <solve log of the B1 runners>

Writes in <results folder>:
  sector_emissions.csv          country, model, scenario, emission label, year, value, unit: every label with the
                                carbon dioxide token (group co2_token of config/scenarios/emission_labels.csv) of the
                                transport, sector and scripts models of config/gates/models.csv, every scenario of the
                                model, read from the solved outputs of the run: the glpsol output of the compiled data
                                file (clewise/gates/config.py data_file) where it is kept, else the output table the B1
                                runner writes beside it (<data file stem>_Output.csv, column AnnualEmissions); unit from
                                config/results/model_emission_units.csv
  results_runs.csv              gains one row per solve of a model outside the energy chain (kind sector or scripts;
                                model, scenario, empty case, output, status, objective), from the solve log of the B1
                                runners and model scripts that run.py keeps (clewise/pipeline/glpsol_wrap.py); the rows
                                of the energy-chain models stay as results_tables.py wrote them
  published_totals_comparison.csv  one row per published emission total: the energy totals of
                                inputs/scenarios/published_energy_totals.csv beside the energy emissions of the labels
                                of the row, or of group energy_report of the country when the row names none
                                (paper_indicators.csv of the same folder); the sector totals of
                                inputs/scenarios/published_sector_totals.csv beside sector_emissions.csv. Each total is
                                compared with the model quantity of its kind (column comparison): a level with the
                                scenario in the year, a cut against BAU with BAU minus the scenario in the year, a
                                cumulative cut against BAU with the sum of BAU minus the scenario from from_year to the
                                year. Model value empty where the model has no such year, label or unit in kt; signed
                                difference in kt and in percent of the published value. No pass or fail column: the
                                comparison is data.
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
from clewise.gates import config as GC  # noqa: E402

ROOT = LT.ROOT
ENERGY_CHAIN = ("energy", "transport")  # the kinds of config/gates/models.csv that Stages 0 to 4 solve
LEVEL, CUT, CUMULATIVE = "level", "cut against BAU", "cumulative cut against BAU"  # the kinds of a published total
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


def emissions_of(root, m, scen):
    """{(label, year): value} of one solved scenario of model row m."""
    data = GC.data_file(root, m, scen)
    out_txt = GC.output_file(data)
    out = {}
    if out_txt.exists():
        from stage3_results import parse_glpk_output
        res = parse_glpk_output(out_txt, {"AnnualEmissions"})
        for idx, v in res.get("AnnualEmissions", []):
            out[(idx[1], int(idx[2]))] = out.get((idx[1], int(idx[2])), 0.0) + float(v)
        return out
    tab = data.with_name(data.stem + "_Output.csv")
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
        for s in m["scenarios"].split("|"):
            em = emissions_of(root, m, s)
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
    by_out = {GC.output_file(GC.data_file(root, m, s)).resolve(): (m, s) for m in models(root)
              if m["kind"] not in ENERGY_CHAIN for s in m["scenarios"].split("|")}
    rows = []
    for out, d in sorted(last.items(), key=lambda kv: str(kv[0])):
        if out not in by_out:
            continue
        rel = out.relative_to(areas).as_posix()
        m, s = by_out[out]
        mo = re.search(r"=\s*([-0-9.eE+]+)", d.get("objective") or "")
        st = (d.get("status") or "").strip()
        rows.append(dict(model=m["model"], scenario=s, case="", output=rel,
                         status="OPTIMAL" if st.upper().startswith("OPTIMAL") else st,
                         objective=mo.group(1) if mo else ""))
    return rows


def published_totals(root, results_dir, sector_rows):
    """Rows of published_totals_comparison.csv (see the module text)."""
    base = LT.scenario("base")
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
    def level(mo, scen, y, labs):
        keys = [(mo, scen, y, lab) for lab in labs]
        return sum(ind[k] for k in keys) if keys and all(k in have for k in keys) else None

    rows = []
    for r in _csv(Path(root) / "inputs" / "scenarios" / "published_energy_totals.csv"):
        c = display.get(r["country"], r["country"])
        mo = r["model"]
        labs = [x for x in r["labels"].split("|") if x] or (LT.emissions("energy_report", c) if c in LT.countries()
                                                           else [])
        mv = None
        if r["year"].isdigit() and r["unit"] in KT_UNITS:
            y = int(r["year"])
            if r["comparison"] == LEVEL:
                mv = level(mo, r["scenario"], y, labs)
            elif r["comparison"] in (CUT, CUMULATIVE):
                years = range(int(r["from_year"]) if r["comparison"] == CUMULATIVE else y, y + 1)
                pairs = [(level(mo, base, yy, labs), level(mo, r["scenario"], yy, labs)) for yy in years]
                if pairs and all(b is not None and s is not None for b, s in pairs):
                    mv = sum(b - s for b, s in pairs)
            else:
                raise SystemExit(f"published_energy_totals.csv {r['value_id']}: unknown comparison {r['comparison']!r}")
        rows.append(_comparison(r["value_id"], r["country"], r["sector"], mo, "|".join(labs), r["comparison"],
                                r["scenario"], r["year"], float(r["published_value"]), r["unit"], mv))
    em = defaultdict(float)
    labels_of = defaultdict(set)
    units = {u["model"]: float(u["kt_per_unit"]) for u in _csv(Path(root) / "config" / "results" /
                                                             "model_emission_units.csv")}
    for s in sector_rows:
        em[(s["model"], s["scenario"], s["emission"], int(s["year"]))] = float(s["value"]) * units.get(s["model"], 1.0)
        labels_of[s["model"]].add(s["emission"])
    for r in _csv(Path(root) / "inputs" / "scenarios" / "published_sector_totals.csv"):
        mo, labs = r["model"], [x for x in r["labels"].split("|") if x] or sorted(labels_of.get(r["model"], []))
        mv = None
        if mo and labs and r["year"].isdigit() and r["unit"] in KT_UNITS:
            y = int(r["year"])
            ks = [(mo, r["scenario"], lab, y) for lab in labs]
            kb = [(mo, base, lab, y) for lab in labs]
            if all(k in em for k in ks) and (r["comparison"] != CUT or all(k in em for k in kb)):
                mv = sum(em[k] for k in ks)
                if r["comparison"] == CUT:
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
        keep = [r for r in old if r["model"] not in {m["model"] for m in models(root) if m["kind"] not in ENERGY_CHAIN}]
        _write(runs, keep + sector_runs(root, a.solves), ["model", "scenario", "case", "output", "status", "objective"])
    pt = published_totals(root, out, se)
    _write(out / "published_totals_comparison.csv", pt,
           ["value_id", "country", "sector", "model", "labels", "comparison", "scenario", "year", "published_value",
            "unit", "published_kt", "model_kt", "difference_kt", "difference_percent"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
