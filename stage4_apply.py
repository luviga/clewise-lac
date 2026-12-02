"""Stage 4 inputs (LAC_STAGE4_INPUTS): the OPT and LTSOPT scenarios and the stress cases of the energy-chain models,
written as data files from the FINAL data files of Stage 3. This script holds rules only; every value comes from a
table:

  config/scenarios/scenario_catalogue.csv   OPT (role opt) and LTSOPT (role lts_optimal) and their folders
  config/scenarios/stage4_cases.csv         the stress cases: what each changes and its value table
  config/scenarios/opt_limit_classes.csv    the class (pin or physical) of every limit key of the BAU FINAL file
  config/gates/no_limit_values.csv          the declared default ("no limit") of each limit parameter
  inputs/scenarios/fuel_prices_cases.csv    fuel prices of the cases fuel_high and fuel_low
  inputs/scenarios/dry_hydro_factors.csv    the dry hydro year factor of each country
  _STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx sheet FLOOR_LOWER: frozen output and committed builds of power plants

Commands (from the repository root; nothing is solved):
  py stage4_apply.py opt                      OPT_FINAL_0 of every energy-chain model from the BAU FINAL file
  py stage4_apply.py ltsopt                   LTSOPT_FINAL_0 from the OPT file plus AnnualEmissionLimit rows on the
                                              labels of group energy_cap after history_end_year, holding placeholder
                                              values (the no-limit default) until the run writes them
  py stage4_apply.py ltsopt-limits --lts-output <glpsol -o file of the solved LTS> --country <Country>
                                              writes the LTSOPT limits of one country from the solved LTS energy
                                              emissions of the same run (used by LAC_RUN)
  py stage4_apply.py case <fuel_high|fuel_low|dry_hydro> --scenarios BAU NDC LTS ...
                                              <scenario>_<case>_FINAL_0 from the FINAL file of each named scenario
Options: --countries ..., --root DIR, --log FILE (append one line per file written), --classes-out FILE (opt: the
class of every limit key).

A model without Stage 3 (JAM_TRANSPORT) has no FINAL file; its compiled <scenario>_0 file is the base.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with -I: the repository root holds lac_tables.py
import lac_tables as LT  # noqa: E402

ROOT = Path(__file__).resolve().parent
UPPER_WORDS = ("Max", "Upper", "EmissionLimit")


# ------------------------------------------------------------------------------------------------ tables
def _csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def models(root):
    """Energy-chain models (kind energy or transport of config/gates/models.csv) with their country."""
    countries = {LT.model_path(c): c for c in LT.countries()}
    out = []
    for m in _csv(root / "config" / "gates" / "models.csv"):
        if m["kind"] not in ("energy", "transport"):
            continue
        c = countries.get(m["path"]) or next(k for p, k in countries.items() if m["path"].startswith(p.split("/")[0]))
        out.append(dict(m, country=c))
    return out


def thresholds(root):
    return {r["key"]: r["value"] for r in _csv(root / "config" / "gates" / "thresholds.csv")}


def limit_parameters(root):
    return [p for p in thresholds(root)["limit_parameters"].split("|") if p]


def catalogue(root):
    return {r["role"]: r for r in _csv(root / "config" / "scenarios" / "scenario_catalogue.csv")}


def folder_of(root, scenario):
    for r in _csv(root / "config" / "scenarios" / "scenario_catalogue.csv"):
        if r["scenario"] == scenario and r.get("stage3_folder"):
            return r["stage3_folder"]
    return f"{scenario}_FINAL_0"


def data_path(root, m, scenario):
    """The FINAL data file of a scenario of a model; a model without Stage 3 (JAM_TRANSPORT) has none for the
    scenarios of Stages 0 to 3, so its compiled <scenario>_0 file is the base."""
    ex = root / m["path"] / "Executables"
    f = folder_of(root, scenario)
    p = ex / f / f"{f}.txt"
    if m.get("stage3") == "yes" or p.exists():
        return p
    return ex / f"{scenario}_0" / f"{scenario}_0.txt"


def out_path(root, m, name):
    f = folder_of(root, name)
    return root / m["path"] / "Executables" / f / f"{f}.txt"


# ------------------------------------------------------------------------------------------------ data file
class DataFile:
    """A GMPL data file of the B1 runners and Stage 3, edited in place: blocks 'param NAME default D :=' with slices
    '[R,a,*,*]:', a header of column labels ending ':=' and rows 'label v1 v2 ...'. Keys are full index tuples."""

    def __init__(self, path):
        raw = Path(path).read_bytes().decode("utf-8", errors="replace")
        self.crlf = "\r\n" in raw
        self.lines = raw.replace("\r\n", "\n").split("\n")
        self._index()

    def _index(self):
        self.blocks = {}
        i = 0
        while i < len(self.lines):
            m = re.match(r"param\s+(\w+)\s+default\s+(\S+)\s*:=?", self.lines[i])
            if m:
                j = i + 1
                while j < len(self.lines) and self.lines[j].strip() != ";":
                    j += 1
                self.blocks[m.group(1)] = (i, j, float(m.group(2)))
                i = j
            i += 1
        ys = re.search(r"set YEAR\s*:=\s*([^;]+);", "\n".join(self.lines))
        self.years = [y for y in ys.group(1).split()] if ys else []
        rg = re.search(r"set REGION\s*:=\s*(\S+)\s*;", "\n".join(self.lines))
        self.region = rg.group(1) if rg else ""

    def default(self, param):
        return self.blocks[param][2] if param in self.blocks else None

    def cells(self, param):
        """{key: (line, column, value)} of the explicit values of a block."""
        out = {}
        if param not in self.blocks:
            return out
        a, b, _ = self.blocks[param]
        sl, cols = None, None
        for i in range(a + 1, b):
            s = self.lines[i].strip()
            if not s:
                continue
            if s.startswith("[") and s.endswith(":"):
                sl, cols = s[1:-2].split(","), None
                continue
            if s.endswith(":="):
                cols = s[:-2].split()
                continue
            if cols is None or sl is None:
                continue
            parts = s.split()
            if len(parts) != len(cols) + 1:
                continue
            for k, c in enumerate(cols):
                key, fill = [], [parts[0], c]
                for t in sl:
                    key.append(fill.pop(0) if t == "*" else t)
                out[tuple(key)] = (i, k + 1, float(parts[k + 1]))
        return out

    def set(self, param, key, value, cells=None):
        """Set one cell; a missing row or slice is added (other columns take the block default)."""
        cells = cells if cells is not None else self.cells(param)
        if key in cells:
            i, k, _ = cells[key]
            parts = self.lines[i].split()
            parts[k] = fmt(value)
            self.lines[i] = " ".join(parts) + " "
            return
        a, b, d = self.blocks[param]
        nstar = 2
        fixed = list(key[:-nstar])
        label, col = key[-2], key[-1]
        want = "[" + ",".join(fixed + ["*", "*"]) + "]:"
        for i in range(a + 1, b):
            if self.lines[i].strip() == want:
                cols = self.lines[i + 1].strip()[:-2].split()
                if col not in cols:
                    raise ValueError(f"{param}: column {col} not in slice {want}")
                row = [fmt(value) if c == col else fmt(d) for c in cols]
                self.lines.insert(i + 2, label + " " + " ".join(row) + " ")
                self._index()
                return
        cols = self.years
        row = [fmt(value) if c == col else fmt(d) for c in cols]
        self.lines[b:b] = [want, " ".join(cols) + " :=", label + " " + " ".join(row) + " "]
        self._index()

    def write(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        text = "\n".join(self.lines)
        if self.crlf:
            text = text.replace("\n", "\r\n")
        path.write_bytes(text.encode("utf-8"))


def fmt(v):
    v = float(v)
    if v == int(v) and abs(v) < 1e12:
        return str(int(v))
    return f"{v:.6f}".rstrip("0").rstrip(".")


def history_end():
    return int(LT.controller("history_end_year"))


def is_upper(param):
    return any(w in param for w in UPPER_WORDS)


# ------------------------------------------------------------------------------------------------ OPT
def no_limit_default(root, model, param, df):
    """The declared default of a limit parameter (data file first, then config/gates/no_limit_values.csv)."""
    d = df.default(param)
    if d is not None:
        return d
    for r in _csv(root / "config" / "gates" / "no_limit_values.csv"):
        if r["model"] in (model, "all") and r["parameter"] == param and r["is_default"] == "yes":
            return float(r["value"])
    return 0.0


def load_classes(root):
    rows = _csv(root / "config" / "scenarios" / "opt_limit_classes.csv")
    for r in rows:
        r["_rx"] = re.compile(r["technology_pattern"])
    return rows


def classify(classes, model, param, tech):
    """First row of opt_limit_classes.csv whose model (or all), parameter (or all) and technology pattern match."""
    for r in classes:
        if r["model"] not in (model, "all") or r["parameter"] not in (param, "all"):
            continue
        if r["_rx"].fullmatch(tech or ""):
            return r
    return None


def floor_lower(root, country, scenario):
    """{tech: {year: PJ}} of the Stage 2 sheet FLOOR_LOWER (frozen output and committed builds of power plants)."""
    import pandas as pd
    p = root / "_STAGE2_OUTPUT" / "CONTROLLER_NEW_SCENARIOS.xlsx"
    df = pd.read_excel(p, sheet_name="FLOOR_LOWER")
    df = df[(df["Country"] == country) & (df["Scenario"] == scenario)]
    out = {}
    for _, r in df.iterrows():
        out[str(r["Tech"])] = {int(c): float(r[c]) for c in df.columns if str(c).isdigit() and r[c] == r[c]}
    return out


def limit_keys(df, params, last):
    """[(param, key, tech, year, value)] of every explicit limit value after the last history year (model period
    limits, which have no year, are included)."""
    out = []
    for p in params:
        if p not in df.blocks:
            continue
        for key, (_, _, v) in df.cells(p).items():
            year = key[-1] if re.fullmatch(r"\d{4}", key[-1]) else ""
            if year and int(year) <= last:
                continue
            tech = key[1] if len(key) > 1 else ""
            out.append((p, key, tech, year, v))
    return out


def opt_release(root, m, df, classes, digits):
    """Release every pin key of the BAU FINAL data of model m; return the classification rows."""
    last = history_end()
    base = LT.scenario("base")
    params = limit_parameters(root)
    floors = floor_lower(root, m["country"], base) if m.get("stage3") == "yes" else {}
    rows = []
    for p, key, tech, year, v in limit_keys(df, params, last):
        cls = classify(classes, m["model"], p, tech)
        c = cls["class"] if cls else "physical"
        basis = cls["basis"] if cls else "no traceable origin: kept as physical"
        new = v
        if c == "pin":
            rel = cls.get("release_to", "default")
            if rel == "floor_lower":
                new = round(floors.get(tech, {}).get(int(year), 0.0), digits) if year else 0.0
            elif is_upper(p):
                new = no_limit_default(root, m["model"], p, df)
            else:
                new = 0.0
        rows.append(dict(model=m["model"], parameter=p, technology=tech, year=year, key="|".join(key), value=v,
                         cls=c, basis=basis, rule=cls.get("rule_id", "") if cls else "none", opt_value=new,
                         traced="yes" if cls else "no"))
    cache = {}
    for r in rows:
        if r["cls"] == "pin" and abs(r["opt_value"] - r["value"]) > 1e-12:
            p = r["parameter"]
            if p not in cache:
                cache[p] = df.cells(p)  # edits in place keep line numbers
            df.set(p, tuple(r["key"].split("|")), r["opt_value"], cache[p])
    return rows


# ------------------------------------------------------------------------------------------------ LTSOPT
def ltsopt_labels(country):
    return LT.emissions("energy_cap", country)


def write_ltsopt_placeholders(df, country):
    """AnnualEmissionLimit rows on the energy_cap labels for every year after history_end_year, holding the block
    default (no limit) until the run writes the solved LTS emissions; a comment line marks them."""
    p = "AnnualEmissionLimit"
    d = df.default(p)
    last = history_end()
    n = 0
    for lab in ltsopt_labels(country):
        for y in df.years:
            if int(y) > last:
                df.set(p, (df.region, lab, y), d)
                n += 1
    a, _, _ = df.blocks[p]
    df.lines.insert(a, "# LTSOPT: the AnnualEmissionLimit values of the energy_cap labels after history_end_year are "
                       "placeholders (the no-limit default); the run writes them from the solved LTS energy emissions "
                       "(stage4_apply.py ltsopt-limits)")
    df._index()
    return n


def lts_emissions(glpk_output, region, labels):
    """{(label, year): emissions} of the solved LTS run (stage3_results.parse_glpk_output, as stage3_emission_cap.py)."""
    from stage3_results import parse_glpk_output
    res = parse_glpk_output(Path(glpk_output), ["AnnualEmissions"])["AnnualEmissions"]
    out = {}
    for idx, v in res:
        if len(idx) == 3 and idx[0] == region and idx[1] in labels:
            out[(idx[1], int(idx[2]))] = out.get((idx[1], int(idx[2])), 0.0) + v
    return out


def write_ltsopt_limits(ltsopt_file, glpk_output, country, out_file=None):
    """The LTS-OPT rule: AnnualEmissionLimit of each energy_cap label in every year after history_end_year = the
    solved LTS energy emissions of the label and year of the same run. Returns the values written."""
    df = DataFile(ltsopt_file)
    labels = ltsopt_labels(country)
    em = lts_emissions(glpk_output, df.region, labels)
    last = history_end()
    written = {}
    for lab in labels:
        for y in df.years:
            if int(y) > last:
                v = round(em.get((lab, int(y)), 0.0), 6)
                df.set("AnnualEmissionLimit", (df.region, lab, y), v)
                written[(lab, int(y))] = v
    df.lines = [ln for ln in df.lines if not ln.startswith("# LTSOPT: the AnnualEmissionLimit values")]
    df._index()
    df.write(out_file or ltsopt_file)
    return written


# ------------------------------------------------------------------------------------------------ cases
def case_table(root):
    return {r["case"]: r for r in _csv(root / "config" / "scenarios" / "stage4_cases.csv")}


def apply_fuel(root, m, df, case, scenario):
    rows = [r for r in _csv(root / "inputs" / "scenarios" / "fuel_prices_cases.csv")
            if r["model"] == m["model"] and r["case"] == case]
    cells = df.cells("VariableCost")
    supply = LT.tech_map("blend_supply", m["country"])
    n, missing = 0, []
    by = defaultdict(dict)
    for r in rows:
        by[(r["technology"], r["mode"])][r["year"]] = float(r["value"])
    for (tech, mode), ys in by.items():
        blend = {}
        if tech in supply:
            years = sorted(int(y) for y in ys)
            sh = LT.blend_shares(m["country"], scenario, supply[tech], years)
            pr = LT.biofuel_prices_gj(supply[tech], years)
            blend = {str(y): (b, p) for y, b, p in zip(years, sh, pr)}
        for y, v in ys.items():
            key = (df.region, tech, mode, y)
            if key not in cells:
                missing.append(key)
                continue
            if blend.get(y, (0, 0))[0] > 0:
                b, p = blend[y]
                v = round((1.0 - b) * v + b * p, 4)
            if abs(cells[key][2] - v) > 1e-9:
                df.set("VariableCost", key, v, cells)
                n += 1
    return n, missing


def hydro_techs(techs, country):
    """Hydro power plants: a power plant name (group power_plant_prefix) holding a token of group hydro_token and no
    token of group solar_wind_token, and not a technology of group hydrogen (the token HYD is also part of hydrogen
    names)."""
    pre = tuple(LT.techs("power_plant_prefix"))
    hyd, sw = tuple(LT.techs("hydro_token")), tuple(LT.techs("solar_wind_token"))
    try:
        h2 = set(LT.techs("hydrogen", country))
    except KeyError:
        h2 = set()
    return [t for t in techs if t.upper().startswith(pre) and any(k in t.upper() for k in hyd)
            and not any(k in t.upper() for k in sw) and t not in h2]


def apply_dry_hydro(root, m, df):
    fac = {r["country"]: float(r["factor"]) for r in _csv(root / "inputs" / "scenarios" / "dry_hydro_factors.csv")}
    f = fac[m["country"]]
    techs = re.search(r"set TECHNOLOGY\s*:=\s*([^;]+);", "\n".join(df.lines))
    techs = techs.group(1).split() if techs else []
    hyd = hydro_techs(techs, m["country"])
    last = history_end()
    cells = df.cells("CapacityFactor")
    slices = re.search(r"set TIMESLICE\s*:=\s*([^;]+);", "\n".join(df.lines)).group(1).split()
    d = df.default("CapacityFactor")
    n, no_row = 0, []
    have = {k[1] for k in cells}
    for t in hyd:
        if t not in have:
            no_row.append(t)
        for l in slices:
            for y in df.years:
                if int(y) <= last:
                    continue
                key = (df.region, t, l, y)
                v = cells[key][2] if key in cells else d
                df.set("CapacityFactor", key, round(v * f, 6), cells if key in cells else None)
                if key not in cells:
                    cells = df.cells("CapacityFactor")
                n += 1
    return n, hyd, no_row, f


# ------------------------------------------------------------------------------------------------ main
def log(path, rows):
    if not path:
        return
    p = Path(path)
    new = not p.exists()
    with open(p, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["command", "model", "scenario", "file", "changed", "note"],
                           lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["opt", "ltsopt", "ltsopt-limits", "case"])
    ap.add_argument("case", nargs="?")
    ap.add_argument("--scenarios", nargs="*", default=[])
    ap.add_argument("--countries", nargs="*", default=[])
    ap.add_argument("--lts-output", default="")
    ap.add_argument("--country", default="")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--classes-out", default="")
    ap.add_argument("--log", default="", help="CSV file to append one line per file written")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    cat = catalogue(root)
    opt, ltsopt, base = cat["opt"]["scenario"], cat["lts_optimal"]["scenario"], LT.scenario("base")
    ms = [m for m in models(root) if not a.countries or m["country"] in a.countries]
    out = []
    if a.command == "opt":
        classes = load_classes(root)
        digits = int(LT.controller("limit_digits", "2"))
        allrows = []
        for m in ms:
            src = data_path(root, m, base)
            df = DataFile(src)
            rows = opt_release(root, m, df, classes, digits)
            allrows += rows
            dst = out_path(root, m, opt)
            df.write(dst)
            n = sum(1 for r in rows if r["cls"] == "pin" and abs(r["opt_value"] - r["value"]) > 1e-12)
            out.append(dict(command="opt", model=m["model"], scenario=opt, file=dst.relative_to(root).as_posix(),
                            changed=n, note=f"{sum(r['cls'] == 'pin' for r in rows)} pin keys, "
                                            f"{sum(r['cls'] == 'physical' for r in rows)} physical keys"))
            print(out[-1], flush=True)
        if a.classes_out:
            with open(a.classes_out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(allrows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(allrows)
    elif a.command == "ltsopt":
        for m in ms:
            df = DataFile(out_path(root, m, opt))
            n = write_ltsopt_placeholders(df, m["country"]) if m.get("stage3") == "yes" or m["kind"] == "energy" \
                else 0
            dst = out_path(root, m, ltsopt)
            df.write(dst)
            out.append(dict(command="ltsopt", model=m["model"], scenario=ltsopt, file=dst.relative_to(root).as_posix(),
                            changed=n, note="placeholder limits on " + "|".join(ltsopt_labels(m["country"]))
                            if n else "no energy_cap label written (transport model)"))
            print(out[-1], flush=True)
    elif a.command == "ltsopt-limits":
        m = next(x for x in ms if x["country"] == a.country and x["kind"] == "energy")
        f = out_path(root, m, ltsopt)
        w = write_ltsopt_limits(f, a.lts_output, a.country)
        out.append(dict(command="ltsopt-limits", model=m["model"], scenario=ltsopt, file=f.relative_to(root).as_posix(),
                        changed=len(w), note=f"limits from {Path(a.lts_output).name}"))
        print(out[-1])
    else:
        case = a.case
        if case not in case_table(root):
            raise SystemExit(f"unknown case {case}")
        for m in ms:
            for sc in a.scenarios:
                src = data_path(root, m, sc)
                if not src.exists():
                    out.append(dict(command=f"case {case}", model=m["model"], scenario=sc, file="", changed=0,
                                    note=f"no base file {src.name}"))
                    continue
                df = DataFile(src)
                if case.startswith("fuel"):
                    n, missing = apply_fuel(root, m, df, case, sc)
                    note = f"{len(missing)} table cells missing from the file" if missing else ""
                else:
                    n, hyd, no_row, f = apply_dry_hydro(root, m, df)
                    note = f"factor {f}; hydro {'|'.join(hyd)}" + (f"; no CapacityFactor row: {'|'.join(no_row)}"
                                                                    if no_row else "")
                dst = out_path(root, m, f"{sc}_{case}")
                df.write(dst)
                out.append(dict(command=f"case {case}", model=m["model"], scenario=f"{sc}_{case}",
                                file=dst.relative_to(root).as_posix(), changed=n, note=note))
                print(out[-1], flush=True)
    log(a.log, out)


if __name__ == "__main__":
    main()
