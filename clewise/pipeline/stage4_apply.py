"""Stage 4 inputs (LAC_STAGE4_INPUTS): the OPT and LTSOPT scenarios and the stress cases of the energy-chain models,
written as data files from the FINAL data files of Stage 3. This script holds rules only; every value comes from a
table:

  config/scenarios/scenario_catalogue.csv   OPT (role opt) and LTSOPT (role lts_optimal) and their folders
  config/scenarios/stage4_cases.csv         the stress cases: what each changes and its value table
  config/scenarios/opt_limit_classes.csv    the class (pin, physical or kept) of every limit key of the BAU FINAL file,
                                            by technology pattern or by a set computed every run (OPT rules 2, 3, 6
                                            and 7 of the decisions of 1 and 2 December 2026)
  config/scenarios/rules/build_rate_limits.csv the plant groups and their largest single-year addition on record
                                            (OPT rule 7: the limit of a group is the larger of the record and the
                                            pathway pace, the fastest build the FINAL files of the scenarios of group
                                            in_use need, computed every run)
  config/gates/thresholds.csv               placeholder_cost_at_or_below (OPT rule 3), limit_parameters
  config/gates/no_limit_values.csv          the declared default ("no limit") of each limit parameter
  inputs/scenarios/fuel_prices_cases.csv    fuel prices of the cases fuel_high and fuel_low
  inputs/scenarios/dry_hydro_factors.csv    the dry hydro year factor of each country
  _STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx sheet FLOOR_LOWER: frozen output and committed builds of power plants

Commands (from the repository root; nothing is solved, but OPT and LTSOPT read the solved base scenario):
  py stage4_apply.py opt                      OPT_FINAL_0 of every energy-chain model from the BAU FINAL file and the
                                              solved BAU output beside it
  py stage4_apply.py ltsopt                   LTSOPT_FINAL_0 from the LTS FINAL file and the solved LTS output beside
                                              it, by the same rules as OPT, plus AnnualEmissionLimit rows on the labels
                                              of group energy_cap after scenario_start_year: the solved LTS emissions
  py stage4_apply.py ltsopt-limits --lts-output <glpsol -o file of the solved LTS> --country <Country>
                                              writes the LTSOPT emission limits of one country again from an LTS output
  py stage4_apply.py case <fuel_high|fuel_low|dry_hydro> --scenarios BAU NDC LTS ...
                                              <scenario>_<case>_FINAL_0 from the FINAL file of each named scenario
  py stage4_apply.py base-check [--out FILE]  feasibility gate before the Stage 4 solves: every limit of each OPT and
                                              LTSOPT file is met by the solved values of its base scenario (BAU for OPT,
                                              LTS for LTSOPT) within rel_tol and solver_abs_tol; every limit of a year up
                                              to scenario_start_year of the NDC and LTS FINAL files and of every case
                                              file on BAU, NDC and LTS is met by the solved BAU (LAC_RUN_FIX2, F1);
                                              exit 1 on a failure
  py stage4_apply.py register --out FILE [--classes <opt classes> <ltsopt classes>]
                                              the scenario difference register of the run: the tracked rows of
                                              config/scenarios/scenario_differences.csv and the rows the rules of the
                                              run write (rule 8, OPT, LTSOPT and the cases), from the files on disk
  py stage4_apply.py tables --out DIR [--limits <opt limits> <ltsopt limits>]
                                              pace_limits_by_group.csv, release_factors.csv, opt_build_limits.csv and
                                              ltsopt_limits_check.csv

Release of OPT and LTSOPT (decisions D2, D3 and D4 of 6 December 2026; stage controller scenario_start_year s and
release_years N): through s the file equals its base scenario, except the build limits, which hold the solved
builds of the base scenario of those years (rule 8, no building in the past: hold_base). After s a limit key of class
pin is released little by little with the factor f(y) = max(0, 1 - (y - s) / N): a lower limit or minimum capacity
is released value + f(y) x (base value - released value), never above the base value; an upper limit or maximum
capacity takes its released value. OPT rule 7 gives each plant of a plant group, after s, the larger of the group
limit shared equally among the plants of the group on the menu of the scenario, and the largest build of the plant in
any year after s in the solved base scenario.
Options: --countries ..., --root DIR, --log FILE (append one line per file written), --classes-out FILE (opt: the
class of every limit key).

A model without Stage 3 (JAM_TRANSPORT) has no FINAL file; its compiled <scenario>_0 file is the base.

Rule 8 (hold_base; decision F1 of 7 December 2026): every scenario and case keeps the solved new capacity of BAU
through scenario_start_year. For every technology of the file and every year up to s, TotalAnnualMaxCapacityInvestment
is the solved new capacity of the base raised by solved_ceiling and TotalAnnualMinCapacityInvestment is it lowered
by solved_floor (half a printed unit or solver_abs_tol, then rounded down at the sixth significant digit, not below
0). The base is the solved BAU for OPT, for the NDC
and LTS FINAL files (stage3_apply.py --hold-base-builds) and for the cases on BAU, NDC and LTS; the solved LTS (equal
to BAU through s) for LTSOPT.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT  # noqa: E402

ROOT = LT.ROOT
UPPER_WORDS = ("Max", "Upper", "EmissionLimit")
FILE_DIGITS = 6  # decimals of the values this script writes (fmt)
PACE_TIE = 1e-9  # builds of two scenarios within this many GW reach the same pathway pace
SHARE_DIGITS = 4  # decimals of a share written in the build limits table
CHECK_DIGITS = 9  # decimals of the difference column of the LTS-OPT limits check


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
    ex = root / LT.folder_rel("areas") / m["path"] / "Executables"
    f = folder_of(root, scenario)
    p = ex / f / f"{f}.txt"
    if m.get("stage3") == "yes" or p.exists():
        return p
    return ex / f"{scenario}_0" / f"{scenario}_0.txt"


def out_path(root, m, name):
    f = folder_of(root, name)
    return root / LT.folder_rel("areas") / m["path"] / "Executables" / f / f"{f}.txt"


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
    """Text of a value: FILE_DIGITS decimals, or 12 significant digits where those decimals would change the value
    (a small value rounded up at its sixth significant digit keeps it)."""
    v = float(v)
    if v == int(v) and abs(v) < 1e12:
        return str(int(v))
    t = f"{v:.{FILE_DIGITS}f}".rstrip("0").rstrip(".")
    if abs(float(t) - v) > 1e-12 * max(1.0, abs(v)):
        t = f"{v:.12g}"
    return t


def history_end():
    return int(LT.controller("history_end_year"))


def start_year():
    """scenario_start_year of the stage controller: the last year in which every scenario equals its base (D1)."""
    return int(LT.controller("scenario_start_year"))


def release_years():
    return int(LT.controller("release_years"))


def release_factor(y, s=None, n=None):
    """f(y) of the gradual release (D4): 1 up to the start year s, max(0, 1 - (y - s) / N) after."""
    s = start_year() if s is None else s
    n = release_years() if n is None else n
    y = int(y)
    return 1.0 if y <= s else max(0.0, 1.0 - (y - s) / float(n))


def ceil_sig(v, digits=6):
    """v rounded up at its sixth significant digit (0 stays 0)."""
    if v <= 0:
        return 0.0 if v == 0 else -ceil_sig(-v, digits)
    e = math.floor(math.log10(v)) - digits + 1
    q = 10.0 ** e
    return round(math.ceil(round(v / q, 6)) * q, max(0, -e) + 1)


def floor_sig(v, digits=6):
    """v rounded down at its sixth significant digit (0 stays 0)."""
    if v <= 0:
        return 0.0 if v == 0 else -ceil_sig(-v, digits)
    e = math.floor(math.log10(v)) - digits + 1
    q = 10.0 ** e
    return round(math.floor(round(v / q, 6)) * q, max(0, -e) + 1)


def solved_floor(v, digits=6, root=None):
    """A solved value as a lower limit the solved run meets (rule 8, F1 of 7 December 2026): the mirror of
    solved_ceiling. The output prints 6 significant digits, so a printed value may lie above the true one by half a
    unit of its last digit; the value is lowered by the larger of that half unit and solver_abs_tol
    (config/gates/thresholds.csv), then rounded down at the sixth significant digit, not below 0."""
    if v <= 0:
        return 0.0
    tol = float(thresholds(root or ROOT)["solver_abs_tol"])
    x = v - max(0.5 * 10.0 ** (math.floor(math.log10(abs(v))) - digits + 1), tol)
    return max(0.0, floor_sig(x, digits)) if x > 0 else 0.0


def solved_ceiling(v, digits=6, root=None):
    """A solved value as a limit the solved run meets: the output prints 6 significant digits and the solver meets
    its constraints within its feasibility tolerance, so the value is raised by the larger of half a unit of the last
    printed digit and solver_abs_tol (config/gates/thresholds.csv), then rounded up at the sixth significant digit
    (0 stays 0)."""
    if v == 0:
        return 0.0
    tol = float(thresholds(root or ROOT)["solver_abs_tol"])
    x = v + max(0.5 * 10.0 ** (math.floor(math.log10(abs(v))) - digits + 1), tol)
    if x <= 0:  # a negative value: toward plus infinity at its sixth significant digit
        q = 10.0 ** (math.floor(math.log10(abs(x))) - digits + 1) if x else 1.0
        return math.ceil(round(x / q, 6)) * q
    return ceil_sig(x, digits)


def base_scenario_of(root, scenario):
    """The scenario a Stage 4 scenario is written from: the base scenario for role opt, LTS for role lts_optimal."""
    cat = catalogue(root)
    if scenario == cat["lts_optimal"]["scenario"]:
        return LT.scenario("lts")
    return LT.scenario("base")


def solved(output, variables):
    """{variable: {indices: value}} of a solved output (stage3_results.parse_glpk_output)."""
    from stage3_results import parse_glpk_output
    res = parse_glpk_output(Path(output), list(variables))
    return {v: {tuple(k): val for k, val in res[v]} for v in variables}


HOLD_BUILD = ("TotalAnnualMaxCapacityInvestment", "TotalAnnualMinCapacityInvestment")


def base_new_capacity(output):
    """{(tech, year): GW} of NewCapacity of a solved output."""
    sol = solved(output, ["NewCapacity"])
    return {(k[1], int(k[2])): v for k, v in sol["NewCapacity"].items()}


def hold_base(df, newcap, s=None, root=None, techs=None):
    """Rule 8, no building in the past (decision F1 of 7 December 2026): for every technology of the data file (or of
    techs) and every year up to s (scenario_start_year), TotalAnnualMaxCapacityInvestment = solved_ceiling of the
    solved new capacity of the base and TotalAnnualMinCapacityInvestment = solved_floor of it (newcap:
    {(tech, year): GW}; a technology the output does not list built 0). Writes the cells that change and returns one
    row (parameter, key, value before, value after) per cell of the rule."""
    s = start_year() if s is None else s
    techs = sorted(techs if techs is not None else technologies(df))
    out = []
    for p in HOLD_BUILD:
        if p not in df.blocks:
            continue
        cells = df.cells(p)
        for t in techs:
            for y in df.years:
                if int(y) > s:
                    continue
                key = (df.region, t, y)
                v = value_of(df, cells, p, key)
                b = newcap.get((t, int(y)), 0.0)
                new = solved_ceiling(b, root=root) if p == HOLD_BUILD[0] else solved_floor(b, root=root)
                out.append((p, key, v, new))
    write_values(df, [(p, k, n) for p, k, v, n in out if v is None or abs(n - v) > 1e-12])
    return out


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
    """Rows of opt_limit_classes.csv. A row of selection `pattern` selects by its technology pattern; a row of
    selection `computed` selects the technologies its computed_set computes for each model (computed_sets), among the
    candidates its technology_pattern names (see candidates)."""
    rows = _csv(root / "config" / "scenarios" / "opt_limit_classes.csv")
    for r in rows:
        r.setdefault("selection", "pattern")
        r["_rx"] = re.compile(r["technology_pattern"]) if r["selection"] != "computed" else None
        r["_set"] = None
    return rows


def classify(classes, model, param, tech):
    """First row of opt_limit_classes.csv whose model (or all), parameter (or all) and technology selection match.
    A computed row matches only once its set is computed for the model (computed_sets)."""
    for r in classes:
        if r["model"] not in (model, "all") or r["parameter"] not in (param, "all"):
            continue
        if r.get("selection") == "computed":
            if r.get("_set") is not None and r.get("_set_model") == model and (tech or "") in r["_set"]:
                return r
            continue
        if r["_rx"].fullmatch(tech or ""):
            return r
    return None


# ------------------------------------------------------------------------------------------------ computed sets
def technologies(df):
    m = re.search(r"set TECHNOLOGY\s*:=\s*([^;]+);", "\n".join(df.lines))
    return m.group(1).split() if m else []


def value_of(df, cells, param, key):
    """Explicit value of a key, else the declared default of the block (None when the block is absent)."""
    if key in cells:
        return cells[key][2]
    return df.default(param)


def is_power_plant(tech):
    return tech.upper().startswith(tuple(LT.techs("power_plant_prefix")))


def placeholder_cost(root):
    """Capital cost at or below which a cost is read as a placeholder (config/gates/thresholds.csv)."""
    return float(thresholds(root)["placeholder_cost_at_or_below"])


def compiled_base_path(root, m, scenario=None):
    """The compiled data file of the base scenario of a model (Executables/<base>_0, the file before Stage 3), or of
    the given scenario (LTS for LTSOPT)."""
    b = scenario or LT.scenario("base")
    return root / LT.folder_rel("areas") / m["path"] / "Executables" / f"{b}_0" / f"{b}_0.txt"


def candidates(spec, ctx):
    """Technologies a computed row may select, from its technology_pattern written as terms joined by '+':
    group:<group> names of a group of config/scenarios/technology_types.csv (prefix or token match as the group
    says, power_plant_prefix by prefix); rule:<rule_id> technologies with at least one limit key after
    history_end_year in the base file whose first matching pattern row has that rule id."""
    out = set()
    for term in [t.strip() for t in spec.split("+") if t.strip()]:
        kind, _, name = term.partition(":")
        if kind == "group":
            toks = tuple(LT.techs(name))
            out |= {t for t in ctx["techs"] if t.upper().startswith(toks)}
        elif kind == "rule":
            out |= ctx["rule_techs"].get(name, set())
        else:
            raise ValueError(f"unknown candidate term {term}")
    return out


def _rule_techs(ctx):
    """{rule_id: technologies} of the limit keys after history_end_year, by the pattern rows alone."""
    out = defaultdict(set)
    pattern_rows = [r for r in ctx["classes"] if r.get("selection") != "computed"]
    for p, key, tech, year, v in ctx["keys"]:
        r = classify(pattern_rows, ctx["m"]["model"], p, tech)
        if r:
            out[r["rule_id"]].add(tech)
    return out


def _zero_in_compiled_base(row, ctx):
    """Technologies whose value of the row's parameter in the compiled base file is 0 in every year after
    history_end_year (OPT rule 2: plants the model does not offer)."""
    c0 = ctx["compiled"]
    if c0 is None:
        return {}
    p = row["parameter"]
    cells = c0.cells(p)
    years = [y for y in c0.years if int(y) > ctx["last"]]
    out = {}
    for t in ctx["cand"]:
        vals = [value_of(c0, cells, p, (c0.region, t, y)) for y in years]
        if years and all(v is not None and v == 0 for v in vals):
            out[t] = dict(compiled_value=0.0)
    return out


def _capital_cost_placeholder(row, ctx):
    """Technologies whose CapitalCost in the base file is absent or at or below placeholder_cost_at_or_below in any
    year after history_end_year (OPT rule 3: no sourced cost)."""
    df, lim = ctx["df"], placeholder_cost(ctx["root"])
    cells = df.cells("CapitalCost")
    years = [y for y in df.years if int(y) > ctx["last"]]
    out = {}
    for t in ctx["cand"]:
        vals = [cells[(df.region, t, y)][2] if (df.region, t, y) in cells else None for y in years]
        if all(v is None for v in vals):
            out[t] = dict(lowest_capital_cost="absent")
            continue
        d = df.default("CapitalCost") or 0.0
        low = min(v if v is not None else d for v in vals)
        if low <= lim:
            out[t] = dict(lowest_capital_cost=low)
    return out


def _output_fuel_has_demand(row, ctx):
    """Technologies with an output fuel that carries SpecifiedAnnualDemand or AccumulatedAnnualDemand above 0 in
    the compiled base file (OPT rule 6: class and mode technologies of transport)."""
    c0 = ctx["compiled"] or ctx["df"]
    dem = set()
    for p in ("SpecifiedAnnualDemand", "AccumulatedAnnualDemand"):
        for k, (_, _, v) in c0.cells(p).items():
            if v > 0:
                dem.add(k[1])
    outs = defaultdict(set)
    for k, (_, _, v) in ctx["df"].cells("OutputActivityRatio").items():
        if v > 0:
            outs[k[1]].add(k[2])
    return {t: dict(demand_fuel="|".join(sorted(outs[t] & dem))) for t in ctx["cand"] if outs[t] & dem}


def build_rate_groups(root, country):
    """{group: (technologies, record GW or None)} of the rows of config/scenarios/rules/build_rate_limits.csv of a
    country: the largest single-year addition on record (MW / capacity_mw_per_gw), None where the row holds none."""
    out = {}
    f = root / "config" / "scenarios" / "rules" / "build_rate_limits.csv"
    if not f.exists():
        return out
    per_gw = float(LT.controller("capacity_mw_per_gw", "1"))
    for r in _csv(f):
        if r["country"] != country:
            continue
        mw = str(r["largest_addition_mw"]).strip()
        techs = [t.strip() for t in str(r["technologies"]).split("|") if t.strip()]
        out[r["technology_group"]] = (techs, float(mw) / per_gw if mw else None)
    return out


def pace_view(path, dims, root=ROOT):
    """A gates.view.View of one data file (gates.gmpl reader; dims: {parameter: [set, ...]} of the model file)."""
    from clewise.gates import config as GC
    from clewise.gates import gmpl
    from clewise.gates.view import View
    d = gmpl.read_data(str(path), dims)
    return View(d, d.sets["REGION"][0], GC.thresholds(root))


def _output_per_capacity(v, t, y):
    """Yearly output of one unit of capacity: CapacityToActivityUnit x sum over time slices of CapacityFactor x
    YearSplit x AvailabilityFactor (held within 0 and 1; 1 where the file has no such parameter)."""
    af = v.val("AvailabilityFactor", t, y)
    af = 1.0 if af is None else af
    return (v.val("CapacityToActivityUnit", t) or 0.0) * v.cfys(t, y) * min(max(af, 0.0), 1.0)


def pathway_builds(v, groups, last):
    """Rows of the build each plant group needs in one data file (View v), per year after the last history year: the
    capacity the group needs to produce the sum of its activity lower limits (lower limit / output per unit of
    capacity, per plant), its increase from the year before, the fall of the group's residual capacity, and the build
    needed (increase plus fall, where the increase is above 0 and the sum above 0; else 0). groups: as
    build_rate_groups. The first row of a group (the first projection year) measures the step from the last history
    year."""
    years = [y for y in v.years if int(y) >= last]
    rows = []
    for g, (techs, rec) in groups.items():
        need, res = {}, {}
        for y in years:
            n = r = 0.0
            for t in techs:
                if t not in v.techs:
                    continue
                lo = v.val("TotalTechnologyAnnualActivityLowerLimit", t, y) or 0.0
                pu = _output_per_capacity(v, t, y)
                if lo > 0 and pu > 0:
                    n += lo / pu
                r += v.val("ResidualCapacity", t, y) or 0.0
            need[y], res[y] = n, r
        for i, y in enumerate(years[1:], 1):
            p = years[i - 1]
            inc = need[y] - need[p]
            fall = max(0.0, res[p] - res[y])
            rows.append(dict(group=g, year=y, first_projection_year=(i == 1), capacity_needed_gw=need[y],
                             increase_gw=inc, residual_fall_gw=fall,
                             build_needed_gw=max(0.0, inc + fall) if inc > 0 else 0.0, record_limit_gw=rec))
    return rows


def pathway_pace(views, groups, last):
    """OPT rule 7, pathway pace: {group: (GW, scenarios, year)}, the largest build needed of the group over the
    scenarios (views: {scenario: View} of their FINAL files) and every year after scenario_start_year, with
    the scenarios that reach it and the first year it is reached. A group whose pathways need no build has no pace.
    Also returns the rows of every scenario (pathway_builds plus the scenario)."""
    best, rows = {}, []
    for sc, v in views.items():
        for r in pathway_builds(v, groups, last):
            rows.append(dict(scenario=sc, **r))
            if int(r["year"]) <= start_year() or r["build_needed_gw"] <= 0:  # pathways read after the start year
                continue
            b = r["build_needed_gw"]
            cur = best.get(r["group"])
            if cur is None or b > cur[0] + PACE_TIE:
                best[r["group"]] = [b, [sc], r["year"]]
            elif abs(b - cur[0]) <= PACE_TIE:
                if sc not in cur[1]:
                    cur[1].append(sc)
                cur[2] = min(cur[2], r["year"], key=int)
    return {g: (b, "|".join(s), y) for g, (b, s, y) in best.items()}, rows


def group_limit(record, pace):
    """OPT rule 7 for one plant group: (limit GW, basis), the larger of the record and the pathway pace (basis
    'record' or 'pathway'); the pace alone where there is no record; (None, '') where there is neither. A pace is
    rounded up to the digits the data file writes, so the written limit is never below it."""
    if pace is not None and pace > 0:
        pace = math.ceil(round(pace * 10 ** FILE_DIGITS, 3)) / 10 ** FILE_DIGITS
    else:
        pace = None
    if record is None and pace is None:
        return None, ""
    if pace is None or (record is not None and record >= pace):
        return record, "record"
    return pace, "pathway"


_PACE = {}


def build_rate_detail(root, m, techs):
    """{technology: details} of OPT rule 7 for model m among techs: every power plant of a plant group of the build
    rate table of its country, with the group's record, its pathway pace over the FINAL files of the scenarios of
    group in_use of the scenario catalogue (pathway_pace), and the limit (group_limit). A group with neither record
    nor pace is left out. The FINAL files are read only when a plant of a group is among techs."""
    groups = build_rate_groups(root, m["country"])
    if not any(t in techs for g in groups.values() for t in g[0]):
        return {}
    key = (str(root), m["model"])
    if key not in _PACE:
        from clewise.gates import gmpl
        dims = gmpl.model_dims(str(root / LT.folder_rel("areas") / m["path"] / "OSeMOSYS_Model.txt"))
        views = {sc: pace_view(data_path(root, m, sc), dims, root) for sc in LT.scenarios("in_use")}
        _PACE[key] = pathway_pace(views, groups, history_end())
    pace = _PACE[key][0]
    out = {}
    for g, (members, rec) in groups.items():
        pc = pace.get(g)
        lim, basis = group_limit(rec, pc[0] if pc else None)
        if lim is None:
            continue
        for t in members:
            if t in techs:
                out[t] = dict(limit_gw=lim, group=g, record_gw="" if rec is None else rec,
                              pathway_pace_gw=round(pc[0], FILE_DIGITS) if pc else "",
                              pathway_scenario=pc[1] if pc else "", pathway_year=pc[2] if pc else "",
                              limit_basis=basis)
    return out


def _record_or_pathway_pace(row, ctx):
    """Power plants of a plant group of config/scenarios/rules/build_rate_limits.csv of the model's country, with
    the group's limit: the larger of the record and the pathway pace of the country's BAU, NDC and LTS FINAL files
    (build_rate_detail; GW per year; OPT rule 7)."""
    return build_rate_detail(ctx["root"], ctx["m"], ctx["cand"])


COMPUTED = {"zero_in_compiled_base": _zero_in_compiled_base,
            "capital_cost_at_or_below_placeholder": _capital_cost_placeholder,
            "output_fuel_has_demand": _output_fuel_has_demand,
            "record_or_pathway_pace": _record_or_pathway_pace}


def computed_sets(root, m, df, classes, compiled=None, base_scen=None):
    """Compute, for model m, the technology set of every computed row of the class table (stored on the row) and
    return {rule_id: {tech: details}}. A technology that an earlier row of parameter `all` already selects (a pattern
    row matching it or an earlier computed set) is not selected again, so each technology has one rule for all of its
    keys. compiled: the compiled base file (DataFile), read from disk when not given."""
    last = history_end()
    if compiled is None:
        p = compiled_base_path(root, m, base_scen)
        compiled = DataFile(p) if p.exists() else None
    techs = technologies(df)
    ctx = dict(root=root, m=m, df=df, compiled=compiled, classes=classes, last=last, techs=techs,
               keys=limit_keys(df, limit_parameters(root), last))
    ctx["rule_techs"] = _rule_techs(ctx)
    out = {}
    taken = set()
    for r in classes:
        if r["model"] not in (m["model"], "all"):
            continue
        if r.get("selection") != "computed":
            if r["parameter"] == "all":  # rows after the last computed row never reach a computed row
                taken |= {t for t in techs if r["_rx"].fullmatch(t)}
            continue
        ctx["cand"] = candidates(r["technology_pattern"], ctx) - taken
        sel = COMPUTED[r["computed_set"]](r, ctx)
        r["_set"], r["_set_model"] = set(sel), m["model"]
        out[r["rule_id"]] = sel
        if r["parameter"] == "all":
            taken |= set(sel)
    return out


def floor_lower(root, country, scenario):
    """{tech: {year: PJ}} of the Stage 2 sheet FLOOR_LOWER (frozen output and committed builds of power plants)."""
    import pandas as pd
    p = root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"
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


def build_limit_value(limit, min_inv, file_max):
    """OPT rule 7 for one technology and year: the limit of the plant, except where the base file commits a larger
    build (TotalAnnualMinCapacityInvestment above the limit: the committed build) or already holds a smaller maximum
    (TotalAnnualMaxCapacityInvestment below the limit: the file's value). Returns (value, guard)."""
    if file_max is not None and file_max < limit:
        return file_max, "file maximum below the limit kept"
    if min_inv is not None and min_inv > limit:
        return min_inv, "committed build above the limit"
    return limit, ""


def plant_build_limits(root, m, df, sets, newcap, held_zero):
    """OPT rule 7 per plant (D3): {tech: (value GW, group, group limit, plants on the menu, share term, base term)} for
    the plants of the computed rule record_or_pathway_pace. The value is the larger of (a) the group limit divided by
    the number of plants of the group on the menu of the scenario (in the data file and not held at capacity 0 by OPT
    rule 2) and (b) the largest new capacity of the plant in any year after scenario_start_year in the solved base
    scenario of the file (newcap: {(tech, year): GW})."""
    s = start_year()
    det = {}
    for rule, sel in sets.items():
        for t, d in sel.items():
            if "limit_gw" in d:
                det[t] = d
    groups = defaultdict(list)
    for t, d in det.items():
        groups[d["group"]].append(t)
    techs = set(technologies(df))
    out = {}
    for g, members in groups.items():
        lim = det[members[0]]["limit_gw"]
        menu = sorted(t for t in build_rate_groups(root, m["country"]).get(g, ([], None))[0]
                      if t in techs and t not in held_zero)
        n = max(1, len(menu))
        share = lim / n
        for t in members:
            b = max([v for (tt, y), v in newcap.items() if tt == t and y > s] or [0.0])
            out[t] = dict(value=max(share, solved_ceiling(b)), group=g, group_limit_gw=lim, plants_on_menu=len(menu),
                          share_term_gw=share, base_term_gw=solved_ceiling(b))
    return out


def opt_release(root, m, df, classes, digits, compiled=None, base_scen=None, newcap=None, capacity=None):
    """OPT (or LTSOPT) from the FINAL data of its base scenario (BAU, or LTS for LTSOPT): through scenario_start_year
    every key keeps the base value; after it a pin key is released gradually (release_factor; a lower-type limit never
    above the base value, an upper-type limit at its released value), every kept and physical key stays, and the
    computed rules apply (rule 2: plants at 0 in the compiled base keep 0; rule 7: build limits per plant). Rule 8 (no
    building in the past): every power plant gets, in every year up to the start year, TotalAnnualMaxCapacityInvestment
    equal to its solved new capacity of that year in the base scenario (newcap: {(tech, year): GW}), rounded up at
    the sixth significant digit. Returns the classification rows (one per key written or examined) and the sets."""
    s = start_year()
    base_scen = base_scen or LT.scenario("base")
    params = limit_parameters(root)
    sets = computed_sets(root, m, df, classes, compiled, base_scen)
    floors = floor_lower(root, m["country"], base_scen) if m.get("stage3") == "yes" else {}
    keys = limit_keys(df, params, s)
    have = {(p, key) for p, key, *_ in keys}
    # keys the computed rules write that the base file does not hold (the block default applies there)
    for r in classes:
        if r.get("selection") == "computed" and r.get("release_to") and r.get("_set") and r["parameter"] in params \
                and r.get("_set_model") == m["model"]:
            for t in sorted(r["_set"]):
                for y in df.years:
                    k = (df.region, t, y)
                    if int(y) > s and (r["parameter"], k) not in have and r["parameter"] in df.blocks:
                        keys.append((r["parameter"], k, t, y, df.default(r["parameter"])))
                        have.add((r["parameter"], k))
    c0 = compiled
    if c0 is None:
        p0 = compiled_base_path(root, m, base_scen)
        c0 = DataFile(p0) if p0.exists() else None
    cache = {}

    def cells(p, f=df):
        if (id(f), p) not in cache:
            cache[(id(f), p)] = f.cells(p)
        return cache[(id(f), p)]
    held_zero = {t for r in classes if r.get("computed_set") == "zero_in_compiled_base"
                 for t in sets.get(r["rule_id"], {})}
    plant_lim = plant_build_limits(root, m, df, sets, newcap or {}, held_zero)
    rows = []
    for p, key, tech, year, v in keys:
        cls = classify(classes, m["model"], p, tech)
        c = cls["class"] if cls else "physical"
        basis = cls["basis"] if cls else "no traceable origin: kept as physical"
        rel = cls.get("release_to", "") if cls else ""
        new, guard, f = v, "", ""
        if c == "pin":
            if rel == "floor_lower":
                released = round(floors.get(tech, {}).get(int(year), 0.0), digits) if year else 0.0
            elif is_upper(p):
                released = no_limit_default(root, m["model"], p, df)
            else:
                released = 0.0
            if is_upper(p) or not year:
                new = released
            else:
                f = release_factor(year, s)
                released = min(released, v)  # a release never tightens a lower limit
                new = math.floor((released + f * (v - released)) * 10 ** FILE_DIGITS + 1e-6) / 10 ** FILE_DIGITS
                if f >= 1.0:
                    new = v
        elif rel == "compiled_base" and c0 is not None:
            new = value_of(c0, cells(p, c0), p, key)
            if p == "TotalAnnualMaxCapacity" and capacity and year:  # never below the solved base capacity
                new = max(new, solved_ceiling(capacity.get((tech, int(year)), 0.0)))
        elif rel == "build_rate_limit":
            lim = plant_lim[tech]["value"] if tech in plant_lim else sets[cls["rule_id"]][tech]["limit_gw"]
            mi = value_of(df, cells("TotalAnnualMinCapacityInvestment"), "TotalAnnualMinCapacityInvestment", key)
            fm = cells(p)[key][2] if key in cells(p) else None
            new, guard = build_limit_value(lim, mi, fm)
        rows.append(dict(model=m["model"], parameter=p, technology=tech, year=year, key="|".join(key), value=v,
                         cls=c, basis=basis, rule=cls.get("rule_id", "") if cls else "none", opt_value=new,
                         traced="yes" if cls else "no", selection=cls.get("selection", "pattern") if cls else "",
                         in_base_file="yes" if key in cells(p) else "no", guard=guard, release_factor=f))
    write_values(df, [(r["parameter"], tuple(r["key"].split("|")), r["opt_value"]) for r in rows
                      if abs(r["opt_value"] - r["value"]) > 1e-12])
    # rule 8: no building in the past (every technology, maximum and minimum investment; F1 of 7 December 2026)
    if newcap is not None:
        before = {p: dict(cells(p)) for p in HOLD_BUILD if p in df.blocks}
        for p, key, v, new in hold_base(df, newcap, s, root):
            rows.append(dict(model=m["model"], parameter=p, technology=key[1], year=key[2], key="|".join(key),
                             value=v if v is not None else 0.0, cls="past",
                             basis="rule 8: solved new capacity of the base scenario up to the start year (no "
                                   "building in the past)", rule="OPT8", opt_value=new, traced="yes",
                             selection="computed", in_base_file="yes" if key in before.get(p, {}) else "no",
                             guard="", release_factor=""))
    return rows, dict(sets, _plant_limits=plant_lim)


def write_values(df, items):
    """Set [(param, key, value)] in the data file: cells the file holds are edited in place first (line numbers
    stay), then the missing ones are added (a row or slice inserted; the cells are read again after each insert)."""
    edit = {}
    later = []
    for p, k, v in items:
        if p not in edit:
            edit[p] = df.cells(p)
        if k in edit[p]:
            df.set(p, k, v, edit[p])
        else:
            later.append((p, k, v))
    cur = {}
    for p, k, v in later:
        if p not in cur:
            cur[p] = df.cells(p)
        if k in cur[p]:
            df.set(p, k, v, cur[p])
        else:
            df.set(p, k, v)
            cur = {}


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


def write_ltsopt_limits(ltsopt_file, glpk_output, country, out_file=None, df=None):
    """The LTS-OPT rule: AnnualEmissionLimit of each energy_cap label in every year = the solved LTS energy emissions
    of the label and year of the same run (solved_ceiling). The limit holds through scenario_start_year too: without
    it the least-cost solve moves emissions into the years before the limit starts (found in LAC_RUN_FIX); with it
    LTS-OPT emits at most as LTS in those years, where its other inputs equal LTS. Returns the values written."""
    own = df is None
    df = DataFile(ltsopt_file) if own else df
    labels = ltsopt_labels(country)
    em = lts_emissions(glpk_output, df.region, labels)
    written = {}
    for lab in labels:
        for y in df.years:  # every year (see above)
            v = solved_ceiling(em.get((lab, int(y)), 0.0))
            df.set("AnnualEmissionLimit", (df.region, lab, y), v)
            written[(lab, int(y))] = v
    df.lines = [ln for ln in df.lines if not ln.startswith("# LTSOPT: the AnnualEmissionLimit values")]
    df._index()
    if own:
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
    s = start_year()
    by = {k: {y: v for y, v in ys.items() if int(y) > s} for k, ys in by.items()}  # through the start year: base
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


def fossil_techs(techs, country):
    """Fossil power plants: a power plant name (group power_plant_prefix) holding a token of group fossil_token, no
    token of groups hydro_token and solar_wind_token, and not a technology of group hydrogen."""
    pre = tuple(LT.techs("power_plant_prefix"))
    fos = tuple(LT.techs("fossil_token"))
    hyd, sw = tuple(LT.techs("hydro_token")), tuple(LT.techs("solar_wind_token"))
    try:
        h2 = set(LT.techs("hydrogen", country))
    except KeyError:
        h2 = set()
    return [t for t in techs if t.upper().startswith(pre) and any(k in t.upper() for k in fos)
            and not any(k in t.upper() for k in hyd + sw) and t not in h2]


def plants_held_at_zero(root, m, df, classes=None):
    """The power plants of OPT rule 2 for model m (the computed row of opt_limit_classes.csv whose computed_set is
    zero_in_compiled_base): 0 in every year after history_end_year in the compiled base file. Empty when the model
    has no compiled base file."""
    if "path" not in m or not compiled_base_path(root, m).exists():
        return set()
    classes = classes if classes is not None else load_classes(root)
    sets = computed_sets(root, m, df, classes)
    return {t for r in classes if r.get("computed_set") == "zero_in_compiled_base"
            for t in sets.get(r["rule_id"], {})}


def apply_dry_hydro(root, m, df, cells_out=None, zero=None):
    """The dry hydro case on any base file, in every year after scenario_start_year: CapacityFactor of every hydro plant
    times the country factor; the activity lower and upper limits of every hydro plant times the same factor (a
    limit at or above the declared no-limit value of its parameter stays), rounded to the Stage 2 limit digits; the
    activity upper limit of every fossil power plant set to the declared no-limit value, except the plants of OPT rule
    2 (zero: held at capacity 0), which keep their limits. Lower limits of fossil plants do not change.
    cells_out: a list that receives (technology, parameter, year, before, after) of every changed limit cell."""
    fac = {r["country"]: float(r["factor"]) for r in _csv(root / "inputs" / "scenarios" / "dry_hydro_factors.csv")}
    f = fac[m["country"]]
    techs = technologies(df)
    hyd = hydro_techs(techs, m["country"])
    last = start_year()  # a case differs from its base only after the start year (D1)
    digits = int(LT.controller("limit_digits", "2"))
    zero = set(zero) if zero is not None else plants_held_at_zero(root, m, df)
    fos = [t for t in fossil_techs(techs, m["country"]) if t not in zero]
    changes = []
    lo_p, up_p = "TotalTechnologyAnnualActivityLowerLimit", "TotalTechnologyAnnualActivityUpperLimit"
    for p in (lo_p, up_p):
        if p not in df.blocks:
            continue
        nolim = no_limit_default(root, m.get("model", ""), p, df)
        cl = df.cells(p)
        for (r, t, y), (_, _, v) in cl.items():
            if int(y) <= last:
                continue
            if t in hyd and not (is_upper(p) and v >= nolim):
                new = round(v * f, digits)
            elif t in fos and p == up_p:
                new = nolim
            else:
                continue
            if abs(new - v) > 1e-12:
                changes.append((p, (r, t, y), new, v))
    write_values(df, [(p, k, new) for p, k, new, v in changes])
    if cells_out is not None:
        cells_out.extend((k[1], p, k[2], v, new) for p, k, new, v in changes)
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


# ------------------------------------------------------------------------------------------------ base check
CHECK_VARS = {"TotalAnnualMaxCapacity": ("TotalCapacityAnnual", "max"),
              "TotalAnnualMinCapacity": ("TotalCapacityAnnual", "min"),
              "TotalAnnualMaxCapacityInvestment": ("NewCapacity", "max"),
              "TotalAnnualMinCapacityInvestment": ("NewCapacity", "min"),
              "TotalTechnologyAnnualActivityUpperLimit": ("TotalTechnologyAnnualActivity", "max"),
              "TotalTechnologyAnnualActivityLowerLimit": ("TotalTechnologyAnnualActivity", "min"),
              "TotalTechnologyModelPeriodActivityUpperLimit": ("TotalTechnologyModelPeriodActivity", "max"),
              "TotalTechnologyModelPeriodActivityLowerLimit": ("TotalTechnologyModelPeriodActivity", "min"),
              "AnnualEmissionLimit": ("AnnualEmissions", "max"),
              "ModelPeriodEmissionLimit": ("ModelPeriodEmissions", "max")}


def print_step(v, digits=6):
    """Half a unit of the last printed digit of a solved value (the output prints 6 significant digits)."""
    if v == 0:
        return 0.0
    return 0.5 * 10.0 ** (math.floor(math.log10(abs(v))) - digits + 1)


def base_check(root, m, scen, data, base_data, base_output, thr, last_year=None):
    """Rows of the feasibility gate for one OPT or LTSOPT file: every explicit limit of the parameters of CHECK_VARS
    (limit_parameters of the thresholds table and the emission limits) against the solved value of its base scenario.
    A limit is met when the solved value lies on the right side within rel_tol x |limit| + solver_abs_tol + half a unit
    of the last printed digit of the solved value (print_step); a limit
    at or above the declared no-limit value is met. Every failing key and every key whose value differs from the base
    file is written; the others are counted. With last_year, only the keys of a year up to last_year (F1: a file
    that holds the solved BAU through the start year)."""
    rel, ab = float(thr["rel_tol"]), float(thr["solver_abs_tol"])
    df, bf = DataFile(data), DataFile(base_data)
    want = {CHECK_VARS[p][0] for p in CHECK_VARS if p in df.blocks}
    sol = solved(base_output, sorted(want))
    rows, n, nfail = [], 0, 0
    for p, (var, side) in CHECK_VARS.items():
        if p not in df.blocks:
            continue
        nolim = no_limit_default(root, m["model"], p, df)
        bcells = bf.cells(p)
        for key, (_, _, lim) in df.cells(p).items():
            if side == "max" and lim >= min(nolim, float(thr["no_limit_at_or_above"])):
                continue
            if last_year is not None and not (key[-1].isdigit() and int(key[-1]) <= last_year):
                continue
            n += 1
            v = sol[var].get(tuple(key), 0.0)
            tol = rel * abs(lim) + ab + print_step(v)
            ok = v <= lim + tol if side == "max" else v >= lim - tol
            base_v = bcells[key][2] if key in bcells else bf.default(p)
            changed = base_v is None or abs(lim - base_v) > 1e-12
            if not ok:
                nfail += 1
            if not ok or changed:
                rows.append(dict(model=m["model"], scenario=scen, parameter=p, key="|".join(key), limit=lim,
                                 base_value=round(v, 9), side=side, limit_in_base_file=base_v,
                                 result="met" if ok else "FAIL"))
    return rows, n, nfail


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


# ------------------------------------------------------------------------------------- tables of the run (results/)
REGISTER_FIELDS = ["model", "parameter", "scenario", "technology", "fuel", "emission", "year_group", "cells",
                   "first_year", "last_year", "example_year", "bau_value", "policy_value", "policy_measure", "source"]


def equal_margin():
    """equal_rel_margin of the stage controller: two values computed from the same inputs are equal within this share."""
    return float(LT.controller("equal_rel_margin"))


def write_rows(path, rows, fields=None):
    """A CSV table with Unix line ends (the tables of results/ are tracked)."""
    fields = fields or (list(rows[0]) if rows else ["none"])
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(Path(path).name, len(rows), flush=True)


def _model_data(root, m, path):
    from clewise.gates import gmpl
    dims = gmpl.model_dims(str(root / LT.folder_rel("areas") / m["path"] / "OSeMOSYS_Model.txt"))
    return gmpl.read_data(str(path), dims), dims


def _differing_keys(a, b, dims):
    """[(parameter, key, value a, value b)] of every key whose values differ by more than equal_rel_margin (a key a
    file does not hold reads as 0, as the register rows of the earlier runs read it)."""
    out, eps = [], equal_margin()
    for name in dims:
        pa, pb = a.params.get(name), b.params.get(name)
        if pa is None and pb is None:
            continue
        for k in set(pa.values if pa else {}) | set(pb.values if pb else {}):
            va = pa.get(k, 0.0) if pa else 0.0
            vb = pb.get(k, 0.0) if pb else 0.0
            if abs(va - vb) > eps * max(1.0, abs(va), abs(vb)):
                out.append((name, k, va, vb))
    return out


def register_measures(root):
    """{origin: policy measure sentence} of config/scenarios/register_measures.csv."""
    return {r["origin"]: r["policy_measure"] for r in _csv(root / "config" / "scenarios" / "register_measures.csv")}


def difference_register_rows(root, classes_files=()):
    """The rows of the scenario difference register that the rules of the run write, from the files on disk: every
    key in which a Stage 4 file differs from the file it starts from (OPT from the base scenario, LTSOPT from LTS,
    <scenario>_<case> from the scenario), and the build limits of rule 8 that the NDC and LTS FINAL files take from
    the base scenario up to scenario_start_year (stage3_apply.py --hold-base-builds); grouped by parameter,
    technology, fuel, emission and rule. The OPT and LTSOPT rule of a key comes from the classification tables
    written by the opt and ltsopt commands (--classes-out), given in that order."""
    cat = catalogue(root)
    opt, ltsopt = cat["opt"]["scenario"], cat["lts_optimal"]["scenario"]
    base, ndc, lts = LT.scenario("base"), LT.scenario("ndc"), LT.scenario("lts")
    classes = {}
    for name, f in zip((opt, ltsopt), classes_files):
        if f and Path(f).exists():
            for r in _csv(f):
                classes[(name, r["model"], r["parameter"], r["key"])] = r["rule"]
    meas = register_measures(root)
    s = start_year()
    cases = list(dict.fromkeys(r["case"] for r in _csv(root / "config" / "scenarios" / "stage4_cases.csv")))
    rows = []
    for m in models(root):
        pairs = [(opt, base), (ltsopt, lts)] + [(f"{sc}_{c}", sc) for sc in LT.scenarios() + [opt] for c in cases]
        if m.get("stage3") == "yes":
            pairs += [(ndc, base), (lts, base)]
        for name, src in pairs:
            held_only = name in (ndc, lts)
            f = data_path(root, m, name) if held_only else out_path(root, m, name)
            fs = out_path(root, m, src) if src == opt else data_path(root, m, src)
            if not f.exists() or not fs.exists():
                continue
            a, dims = _model_data(root, m, fs)
            b, _ = _model_data(root, m, f)
            grp = defaultdict(list)
            for p, k, va, vb in _differing_keys(a, b, dims):
                parts = dict(zip(dims[p], k))
                r8 = p in HOLD_BUILD and "YEAR" in parts and int(parts["YEAR"]) <= s
                if held_only and not r8:
                    continue
                rule = classes.get((name, m["model"], p, "|".join(k)), "") if name in (opt, ltsopt) else ""
                if r8:
                    rule = "R8"
                grp[(p, parts.get("TECHNOLOGY", ""), parts.get("FUEL", ""), parts.get("EMISSION", ""), rule)].append(
                    (int(parts["YEAR"]) if "YEAR" in parts else 0, va, vb))
            case = next((c for c in cases if name.endswith("_" + c)), None)
            origin = case or ("opt" if name == opt else "lts_optimal")
            for (p, t, fu, e, rule), items in sorted(grp.items()):
                items.sort()
                ys = [i[0] for i in items]
                measure = meas["rule_8"] if rule == "R8" else \
                    meas.get(origin, origin).format(rule=rule or meas["lts_optimal_no_rule"])
                rows.append(dict(model=m["path"], parameter=p, scenario=name, technology=t, fuel=fu, emission=e,
                                 year_group="projection", cells=len(items), first_year=min(ys), last_year=max(ys),
                                 example_year=items[0][0], bau_value=items[0][1], policy_value=items[0][2],
                                 policy_measure=measure,
                                 source=(f"stage3_apply.py --hold-base-builds on {src}" if held_only
                                         else f"stage4_apply.py on {src}")))
    return rows


def write_difference_register(root, out, classes_files=()):
    """The scenario difference register of the run (R5 reads it): the tracked rows of
    config/scenarios/scenario_differences.csv (policy measures of the compiled inputs, each with its source), then
    the rows the rules of this run write (difference_register_rows)."""
    tracked = _csv(root / "config" / "scenarios" / "scenario_differences.csv")
    rows = difference_register_rows(root, classes_files)
    write_rows(out, tracked + rows, REGISTER_FIELDS)
    print(len(tracked), "tracked rows,", len(rows), "rows of the rules of the run", flush=True)


def pace_rows(root):
    """pace_limits_by_group.csv: OPT rule 7 per country and build rate group, from the FINAL files of the run
    (build_rate_groups, pace_view, pathway_pace and group_limit, as the opt command computes it)."""
    from clewise.gates import gmpl
    last = int(LT.controller("history_end_year"))
    eps = equal_margin()

    def r6(x):
        return "" if x in ("", None) else round(float(x), FILE_DIGITS)
    out = []
    for m in models(root):
        if m["kind"] != "energy":
            continue
        mod, c = m["model"], m["country"]
        groups = build_rate_groups(root, c)
        dims = gmpl.model_dims(str(root / LT.folder_rel("areas") / m["path"] / "OSeMOSYS_Model.txt"))
        views = {sc: pace_view(data_path(root, m, sc), dims) for sc in LT.scenarios("in_use")}
        pace, _ = pathway_pace(views, groups, last)
        for g, (techs, rec) in groups.items():
            pc = pace.get(g)
            lim, basis = group_limit(rec, pc[0] if pc else None)
            present = [t for t in techs if any(t in v.techs for v in views.values())]
            out.append(dict(country=c, model=mod, group=g, technologies="|".join(techs),
                            technologies_in_model="|".join(present), record_limit_gw=r6(rec),
                            pathway_pace_gw=r6(pc[0]) if pc else "", pathway_scenario=pc[1] if pc else "",
                            pathway_year=pc[2] if pc else "", limit_written_gw=r6(lim),
                            limit_basis=basis or "no limit",
                            limit_rose="yes" if lim is not None and (rec is None or lim > rec * (1 + eps)) else ""))
    return out


def release_factor_rows():
    """release_factors.csv: the release factor of every year from two years before the start year to two years
    after the release (release_factor)."""
    s, n = start_year(), release_years()
    return [dict(year=y, release_factor=round(release_factor(y), FILE_DIGITS)) for y in range(s - 2, s + n + 3)]


def build_limit_rows(root, limits_files):
    """opt_build_limits.csv: per model, scenario (opt and lts_optimal), plant and year after the start year, the two
    terms of rule 7 (group limit shared by the plants on the menu; largest solved base build after the start year)
    and the value written in the file; and per group and year a row with the sum over its plants against the group
    limit. limits_files: the tables the opt and ltsopt commands write with --limits-out, in that order."""
    cat = catalogue(root)
    s = start_year()
    rows = []
    for name, f in zip((cat["opt"]["scenario"], cat["lts_optimal"]["scenario"]), limits_files):
        by_model = defaultdict(list)
        for r in _csv(f):
            by_model[r["model"]].append(r)
        for m in models(root):
            if m["model"] not in by_model:
                continue
            df = DataFile(out_path(root, m, name))
            cells = df.cells("TotalAnnualMaxCapacityInvestment")
            groups = defaultdict(list)
            for r in by_model[m["model"]]:
                groups[(r["group"], float(r["group_limit_gw"]))].append(r)
            for (g, gl), members in sorted(groups.items()):
                for y in df.years:
                    if int(y) <= s:
                        continue
                    tot = 0.0
                    for r in members:
                        v = cells.get((df.region, r["technology"], y),
                                      (None, None, df.default("TotalAnnualMaxCapacityInvestment")))[2]
                        tot += v
                        rows.append(dict(model=m["model"], scenario=name, group=g, technology=r["technology"], year=y,
                                         group_limit_gw=gl, plants_on_menu=r["plants_on_menu"],
                                         share_term_gw=round(float(r["share_term_gw"]), FILE_DIGITS),
                                         base_term_gw=r["base_term_gw"], value_written_gw=v, group_sum_gw="",
                                         group_sum_over_limit=""))
                    rows.append(dict(model=m["model"], scenario=name, group=g, technology="(group sum)", year=y,
                                     group_limit_gw=gl, plants_on_menu=members[0]["plants_on_menu"], share_term_gw="",
                                     base_term_gw="", value_written_gw="", group_sum_gw=round(tot, FILE_DIGITS),
                                     group_sum_over_limit=round(tot / gl, SHARE_DIGITS) if gl else ""))
    return rows


def ltsopt_check_rows(root):
    """ltsopt_limits_check.csv: each LTSOPT file holds the solved LTS emissions of its label and year in every year
    after scenario_start_year (AnnualEmissionLimit of the energy_cap labels, rounded up, solved_ceiling), read from
    the solved LTS output of the run with lts_emissions. A model of kind transport has no energy_cap label: its
    LTSOPT file keeps the no-limit value, recorded as such."""
    last = start_year()
    eps = equal_margin()
    cat = catalogue(root)
    rows = []
    for m in models(root):
        df = DataFile(out_path(root, m, cat["lts_optimal"]["scenario"]))
        cells = df.cells("AnnualEmissionLimit")
        if m["kind"] != "energy":
            for (r, lab, y), (_, _, v) in sorted(cells.items()):
                if int(y) > last:
                    rows.append(dict(model=m["model"], country=m["country"], label=lab, year=y, solved_lts="",
                                     ltsopt_limit=v, difference="", result="no energy_cap label: no-limit value kept"))
            if not any(int(k[2]) > last for k in cells):
                rows.append(dict(model=m["model"], country=m["country"], label="", year="", solved_lts="",
                                 ltsopt_limit=f'default {df.default("AnnualEmissionLimit")}', difference="",
                                 result="no energy_cap label: no limit row, the no-limit default applies"))
            continue
        lts = data_path(root, m, cat["lts"]["scenario"])
        out = lts.with_name(lts.stem + "_output.txt")
        labels = ltsopt_labels(m["country"])
        em = lts_emissions(out, df.region, labels)
        for lab in labels:
            for y in df.years:
                if int(y) <= last:
                    continue
                solved = em.get((lab, int(y)), 0.0)
                want = solved_ceiling(solved)
                got = cells.get((df.region, lab, y), (None, None, None))[2]
                d = None if got is None else got - want
                ok = d is not None and abs(d) <= eps * max(1.0, abs(want)) and got >= solved
                rows.append(dict(model=m["model"], country=m["country"], label=lab, year=y, solved_lts=solved,
                                 ltsopt_limit="" if got is None else got,
                                 difference="" if d is None else round(d, CHECK_DIGITS),
                                 result="equal, rounded up" if ok else "differs"))
    return rows


def write_tables(root, out_dir, limits_files=()):
    """The Stage 4 tables of results/: pace_limits_by_group.csv, release_factors.csv, opt_build_limits.csv (when the
    limits tables of the opt and ltsopt commands are given) and ltsopt_limits_check.csv."""
    out_dir = Path(out_dir)
    write_rows(out_dir / "pace_limits_by_group.csv", pace_rows(root))
    write_rows(out_dir / "release_factors.csv", release_factor_rows())
    if limits_files:
        write_rows(out_dir / "opt_build_limits.csv", build_limit_rows(root, limits_files))
    write_rows(out_dir / "ltsopt_limits_check.csv", ltsopt_check_rows(root))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["opt", "ltsopt", "ltsopt-limits", "case", "base-check", "register", "tables"])
    ap.add_argument("case", nargs="?")
    ap.add_argument("--scenarios", nargs="*", default=[])
    ap.add_argument("--countries", nargs="*", default=[])
    ap.add_argument("--lts-output", default="")
    ap.add_argument("--country", default="")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--classes-out", default="")
    ap.add_argument("--sets-out", default="", help="opt: CSV of the technologies of every computed rule")
    ap.add_argument("--cells-out", default="", help="case dry_hydro: CSV of every changed activity limit cell")
    ap.add_argument("--log", default="", help="CSV file to append one line per file written")
    ap.add_argument("--out", default="", help="base-check: CSV of the checked keys that fail or differ from the base")
    ap.add_argument("--limits-out", default="", help="opt and ltsopt: CSV of the build limit of every plant (rule 7)")
    ap.add_argument("--classes", nargs="*", default=[],
                    help="register: the tables the opt and ltsopt commands wrote with --classes-out, in that order")
    ap.add_argument("--limits", nargs="*", default=[],
                    help="tables: the tables the opt and ltsopt commands wrote with --limits-out, in that order")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    if a.command == "register":
        write_difference_register(root, a.out, a.classes)
        return 0
    if a.command == "tables":
        write_tables(root, a.out, a.limits)
        return 0
    cat = catalogue(root)
    opt, ltsopt, base = cat["opt"]["scenario"], cat["lts_optimal"]["scenario"], LT.scenario("base")
    ms = [m for m in models(root) if not a.countries or m["country"] in a.countries]
    out = []
    if a.command in ("opt", "ltsopt"):
        classes = load_classes(root)
        digits = int(LT.controller("limit_digits", "2"))
        name = opt if a.command == "opt" else ltsopt
        bsc = base_scenario_of(root, name)
        allrows, allsets, lims = [], [], []
        for m in ms:
            src = data_path(root, m, bsc)
            df = DataFile(src)
            outp = src.with_name(src.stem + "_output.txt")
            if not outp.exists():
                raise SystemExit(f"{m['model']}: no solved {bsc} output {outp.name}; the base scenario is solved first")
            sol = solved(outp, ["NewCapacity", "TotalCapacityAnnual"])
            newcap = {(k[1], int(k[2])): v for k, v in sol["NewCapacity"].items()}
            capacity = {(k[1], int(k[2])): v for k, v in sol["TotalCapacityAnnual"].items()}
            classes = load_classes(root)
            rows, sets = opt_release(root, m, df, classes, digits, base_scen=bsc, newcap=newcap, capacity=capacity)
            note_extra = ""
            if a.command == "ltsopt" and (m.get("stage3") == "yes" or m["kind"] == "energy"):
                w = write_ltsopt_limits(None, outp, m["country"], df=df)
                note_extra = f"; {len(w)} emission limits from the solved {bsc}"
            allrows += rows
            for t, d in sorted(sets.pop("_plant_limits").items()):
                lims.append(dict(model=m["model"], scenario=name, technology=t, **d))
            for rule, sel in sets.items():
                for t, det in sorted(sel.items()):
                    allsets.append(dict(model=m["model"], rule=rule, technology=t,
                                        details=";".join(f"{k}={v}" for k, v in det.items())))
            dst = out_path(root, m, name)
            df.write(dst)
            n = sum(1 for r in rows if abs(r["opt_value"] - r["value"]) > 1e-12)
            cnt = {c: sum(r["cls"] == c for r in rows) for c in ("pin", "physical", "kept", "past")}
            out.append(dict(command=a.command, model=m["model"], scenario=name, file=dst.relative_to(root).as_posix(),
                            changed=n, note=", ".join(f"{v} {k} keys" for k, v in cnt.items()) + note_extra))
            print(out[-1], flush=True)
        for f, data in ((a.classes_out, allrows), (a.sets_out, allsets), (a.limits_out, lims)):
            if f and data:
                with open(f, "w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(data[0]), lineterminator="\n")
                    w.writeheader()
                    w.writerows(data)
    elif a.command == "base-check":
        thr = thresholds(root)
        allrows, bad = [], 0
        for name in (opt, ltsopt):
            bsc = base_scenario_of(root, name)
            for m in ms:
                data, bdata = out_path(root, m, name), data_path(root, m, bsc)
                outp = bdata.with_name(bdata.stem + "_output.txt")
                if not data.exists() or not outp.exists():
                    out.append(dict(command="base-check", model=m["model"], scenario=name, file="", changed=0,
                                    note="no data file or no solved base output"))
                    bad += 1
                    continue
                rows, n, nfail = base_check(root, m, name, data, bdata, outp, thr)
                allrows += rows
                bad += nfail
                out.append(dict(command="base-check", model=m["model"], scenario=name,
                                file=data.relative_to(root).as_posix(), changed=nfail,
                                note=f"{n} limits checked against the solved {bsc}, {nfail} not met"))
                print(out[-1], flush=True)
        # F1 (LAC_RUN_FIX2): the NDC and LTS FINAL files and every case on BAU, NDC and LTS, through the start year,
        # against the solved BAU
        s = start_year()
        held = [LT.scenario("ndc"), LT.scenario("lts")]
        for m in ms:
            bdata = data_path(root, m, base)
            outp = bdata.with_name(bdata.stem + "_output.txt")
            names = [x for x in held if m.get("stage3") == "yes"]
            names += [f"{sc}_{c}" for sc in [base] + held for c in case_table(root)]
            for name in names:
                data = data_path(root, m, name) if name in held else out_path(root, m, name)
                if not data.exists():
                    continue
                if not outp.exists():
                    out.append(dict(command="base-check", model=m["model"], scenario=name, file="", changed=0,
                                    note="no solved base output"))
                    bad += 1
                    continue
                rows, n, nfail = base_check(root, m, name, data, bdata, outp, thr, last_year=s)
                allrows += rows
                bad += nfail
                out.append(dict(command="base-check", model=m["model"], scenario=name,
                                file=data.relative_to(root).as_posix(), changed=nfail,
                                note=f"{n} limits up to {s} checked against the solved {base}, {nfail} not met"))
                print(out[-1], flush=True)
        if a.out:
            with open(a.out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=["model", "scenario", "parameter", "key", "limit", "base_value",
                                                   "side", "limit_in_base_file", "result"], lineterminator="\n")
                w.writeheader()
                w.writerows(allrows)
        log(a.log, out)
        if bad:
            raise SystemExit(1)
        return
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
        cells_rows = []
        held = {base, LT.scenario("ndc"), LT.scenario("lts")}
        for m in ms:
            bdata = data_path(root, m, base)
            bout = bdata.with_name(bdata.stem + "_output.txt")
            newcap = None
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
                    ch = []
                    n, hyd, no_row, f = apply_dry_hydro(root, m, df, ch)
                    note = f"factor {f}; hydro {'|'.join(hyd)}; {len(ch)} activity limit cells" + (
                        f"; no CapacityFactor row: {'|'.join(no_row)}" if no_row else "")
                    cells_rows += [dict(model=m["model"], scenario=sc, technology=t, parameter=p, year=y, before=b,
                                        after=v) for t, p, y, b, v in ch]
                if sc in held:  # rule 8 (F1 of 7 December 2026): the solved BAU builds through the start year
                    if not bout.exists():
                        raise SystemExit(f"{m['model']}: no solved {base} output {bout.name}; BAU is solved first")
                    if newcap is None:
                        newcap = base_new_capacity(bout)
                    h = hold_base(df, newcap, root=root)
                    note = (note + "; " if note else "") + f"rule 8: {len(h)} build limit cells from the solved {base}"
                dst = out_path(root, m, f"{sc}_{case}")
                df.write(dst)
                out.append(dict(command=f"case {case}", model=m["model"], scenario=f"{sc}_{case}",
                                file=dst.relative_to(root).as_posix(), changed=n, note=note))
                print(out[-1], flush=True)
        if a.cells_out and cells_rows:
            with open(a.cells_out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(cells_rows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(cells_rows)
    log(a.log, out)


if __name__ == "__main__":
    main()
