"""Tests for the check suite gates/ (LAC_INPUT_GATES). Each check gets a tiny synthetic data file in a temporary
folder with one case that must be flagged and one that must pass. No model of the repository is read.

Run:  py -I test_gates.py      or      py -m pytest test_gates.py
"""

from __future__ import annotations

import copy
import csv
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # the repository root
sys.path.insert(0, str(HERE))
import clewise  # noqa: E402,F401

from clewise.gates import gmpl  # noqa: E402
from clewise.gates import run as RUN  # noqa: E402
from clewise.gates.findings import FIELDS  # noqa: E402
from clewise.gates.layers import layer_b, layer_p, layer_s  # noqa: E402
from clewise.gates.results import layer_x  # noqa: E402
from clewise.gates.standard import (bau_differences, history_identity, layer_r_scenario,  # noqa: E402
                            lts_equals_ndc, opt_placeholder_cost_open, provenance, renewable_rule_outputs,
                            start_year_identity, value_register_check)
from clewise.gates.targets import lts_not_below_ndc, published_targets_exact, published_values_compiled  # noqa: E402
from clewise.gates.view import View  # noqa: E402
from clewise.gates.config import folder_rel as _folder_rel  # noqa: E402
AREA = _folder_rel("areas")  # synthetic roots hold their model folder M under the area folder

# Parameter declarations of the OSeMOSYS model files (structure only).
MODEL = """
set EMISSION; set FUEL; set MODE_OF_OPERATION; set REGION; set STORAGE; set TECHNOLOGY; set TIMESLICE; set YEAR;
param AccumulatedAnnualDemand{r in REGION, f in FUEL, y in YEAR};
param AnnualEmissionLimit{r in REGION, e in EMISSION, y in YEAR};
param AnnualExogenousEmission{r in REGION, e in EMISSION, y in YEAR};
param AvailabilityFactor{r in REGION, t in TECHNOLOGY, y in YEAR};
param CapacityFactor{r in REGION, t in TECHNOLOGY, l in TIMESLICE, y in YEAR};
param CapacityToActivityUnit{r in REGION, t in TECHNOLOGY};
param CapitalCost{r in REGION, t in TECHNOLOGY, y in YEAR};
param EmissionActivityRatio{r in REGION, t in TECHNOLOGY, e in EMISSION, m in MODE_OF_OPERATION, y in YEAR};
param EmissionsPenalty{r in REGION, e in EMISSION, y in YEAR};
param InputActivityRatio{r in REGION, t in TECHNOLOGY, f in FUEL, m in MODE_OF_OPERATION, y in YEAR};
param OperationalLife{r in REGION, t in TECHNOLOGY};
param OutputActivityRatio{r in REGION, t in TECHNOLOGY, f in FUEL, m in MODE_OF_OPERATION, y in YEAR};
param REMinProductionTarget{r in REGION, y in YEAR};
param RETagFuel{r in REGION, f in FUEL, y in YEAR};
param RETagTechnology{r in REGION, t in TECHNOLOGY, y in YEAR};
param ReserveMargin{r in REGION, y in YEAR};
param ReserveMarginTagFuel{r in REGION, f in FUEL, y in YEAR};
param ReserveMarginTagTechnology{r in REGION, t in TECHNOLOGY, y in YEAR};
param ResidualCapacity{r in REGION, t in TECHNOLOGY, y in YEAR};
param SpecifiedAnnualDemand{r in REGION, f in FUEL, y in YEAR};
param SpecifiedDemandProfile{r in REGION, f in FUEL, l in TIMESLICE, y in YEAR};
param TechnologyFromStorage{r in REGION, t in TECHNOLOGY, s in STORAGE, m in MODE_OF_OPERATION};
param TechnologyToStorage{r in REGION, t in TECHNOLOGY, s in STORAGE, m in MODE_OF_OPERATION};
param TotalAnnualMaxCapacity{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalAnnualMaxCapacityInvestment{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalAnnualMinCapacity{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalAnnualMinCapacityInvestment{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalTechnologyAnnualActivityLowerLimit{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalTechnologyAnnualActivityUpperLimit{r in REGION, t in TECHNOLOGY, y in YEAR};
param TotalTechnologyModelPeriodActivityLowerLimit{r in REGION, t in TECHNOLOGY};
param TotalTechnologyModelPeriodActivityUpperLimit{r in REGION, t in TECHNOLOGY};
param VariableCost{r in REGION, t in TECHNOLOGY, m in MODE_OF_OPERATION, y in YEAR};
param YearSplit{l in TIMESLICE, y in YEAR};
"""

YEARS = ["2023", "2024", "2025"]
DEFAULTS = {"TotalAnnualMaxCapacity": 99999, "TotalAnnualMaxCapacityInvestment": 99999,
            "TotalTechnologyAnnualActivityUpperLimit": 99999, "TotalTechnologyModelPeriodActivityUpperLimit": 99999,
            "AnnualEmissionLimit": 99999, "CapacityFactor": 1, "AvailabilityFactor": 1, "OperationalLife": 1,
            "CapacityToActivityUnit": 1}

# A tiny system: SRC (no input) gives F1, CONV turns F1 into DEM, DEM has a demand of 10 a year in two slices.
BASE = {
    "sets": {"REGION": ["R"], "YEAR": YEARS, "TECHNOLOGY": ["SRC", "CONV"], "FUEL": ["F1", "DEM"],
             "EMISSION": ["CO2"], "MODE_OF_OPERATION": ["1"], "TIMESLICE": ["S1", "S2"], "STORAGE": []},
    "params": {
        "OperationalLife": {("R", "SRC"): 10, ("R", "CONV"): 10},
        "CapacityToActivityUnit": {("R", "SRC"): 1, ("R", "CONV"): 1},
        "YearSplit": {(l, y): 0.5 for l in ("S1", "S2") for y in YEARS},
        "SpecifiedAnnualDemand": {("R", "DEM", y): 10 for y in YEARS},
        "SpecifiedDemandProfile": {("R", "DEM", l, y): 0.5 for l in ("S1", "S2") for y in YEARS},
        "OutputActivityRatio": {**{("R", "SRC", "F1", "1", y): 1 for y in YEARS},
                                **{("R", "CONV", "DEM", "1", y): 1 for y in YEARS}},
        "InputActivityRatio": {("R", "CONV", "F1", "1", y): 1 for y in YEARS},
        "EmissionActivityRatio": {("R", "SRC", "CO2", "1", y): 0.1 for y in YEARS},
        "CapitalCost": {("R", t, y): 1 for t in ("SRC", "CONV") for y in YEARS},
    },
}

THR = None


def thresholds():
    global THR
    if THR is None:
        from clewise.gates import config as C
        THR = C.thresholds(HERE)
    return THR


def write_data(path: Path, spec, model: Path | None = None):
    out = []
    for name, members in spec["sets"].items():
        out.append(f"set {name} := {' '.join(members)} ;")
    dims = gmpl.model_dims(str(model or path.parent / "OSeMOSYS_Model.txt"))
    for name in dims:
        vals = spec["params"].get(name, {})
        d = DEFAULTS.get(name, 0)
        out.append(f"param {name} default {d} :=")
        for k, v in vals.items():
            out.append(" ".join(k) + f" {v}")
        out.append(";")
    out.append("end;")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def view_of(tmp: Path, spec, name="BAU_0.txt"):
    (tmp / "OSeMOSYS_Model.txt").write_text(MODEL, encoding="utf-8")
    f = tmp / name
    write_data(f, spec)
    d = gmpl.read_data(str(f), gmpl.model_dims(str(tmp / "OSeMOSYS_Model.txt")))
    return View(d, "R", thresholds())


def ctx(**kw):
    c = dict(model="TEST", scenario="BAU", point="b1", thr=thresholds(), root=HERE, base="BAU")
    c.update(kw)
    return c


def found(rows, check, cls=None):
    return [r for r in rows if r["check"] == check and (cls is None or r["class"] == cls)]


def spec_with(**changes):
    s = copy.deepcopy(BASE)
    for name, vals in changes.items():
        if name == "sets":
            s["sets"].update(vals)
        else:
            s["params"].setdefault(name, {}).update(vals)
    return s


def run_layers(spec, *layers):
    with tempfile.TemporaryDirectory() as tmp:
        v = view_of(Path(tmp), spec)
        rows = []
        for layer in layers:
            rows += list(layer(v, ctx()))
        return rows


def flagged_and_pass(check, bad, good, layer, cls="FAIL"):
    rb = run_layers(bad, layer)
    rg = run_layers(good, layer)
    assert found(rb, check, cls), (check, "not flagged", rb)
    assert not found(rg, check), (check, "flagged on the passing case", found(rg, check))


# ------------------------------------------------------------------------------------------------ parser
def test_parser_table_and_slice_forms():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "OSeMOSYS_Model.txt").write_text(MODEL, encoding="utf-8")
        (t / "d.txt").write_text(
            "set REGION := R ;\nset YEAR := 2023 2024 ;\nset TECHNOLOGY := A B ;\nset FUEL := F ;\n"
            "set MODE_OF_OPERATION := 1 ;\nset TIMESLICE := S ;\n"
            "param CapacityToActivityUnit default 1 :\nA B :=\nR 31.5 2\n;\n"
            "param OutputActivityRatio default 0 :=\n[R,A,F,*,*]:\n2023 2024 :=\n1 0.5 0.7\n;\n"
            "param ResidualCapacity default 0 :=\nR A 2023 3\n;\nend;\n", encoding="utf-8")
        d = gmpl.read_data(str(t / "d.txt"), gmpl.model_dims(str(t / "OSeMOSYS_Model.txt")))
        assert d.params["CapacityToActivityUnit"].values[("R", "A")] == 31.5
        assert d.params["OutputActivityRatio"].values[("R", "A", "F", "1", "2024")] == 0.7
        assert d.params["ResidualCapacity"].get(("R", "B", "2024")) == 0


# ------------------------------------------------------------------------------------------------ layer S
def test_S0_b1_consistency():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        v = view_of(t, BASE)
        folder = t / AREA / "M" / "B1_Output_Params" / "BAU"
        folder.mkdir(parents=True)

        def table(value):
            with open(folder / "ResidualCapacity.csv", "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["PARAMETER", "Scenario", "REGION", "TECHNOLOGY", "YEAR", "Value"])
                w.writerow(["ResidualCapacity", "BAU", "R", "SRC", "2023", value])
        table(5)
        m = {"path": "M"}
        bad = list(RUN.b1_consistency(m, "BAU", v.d, ctx(), t, thresholds()))
        table(0)
        good = list(RUN.b1_consistency(m, "BAU", v.d, ctx(), t, thresholds()))
        assert found(bad, "S0", "FAIL") and not found(good, "S0")


def test_S1_demand_not_reachable():
    bad = spec_with(OutputActivityRatio={("R", "SRC", "F1", "1", y): 0 for y in YEARS})
    flagged_and_pass("S1", bad, BASE, layer_s)


def test_S2_input_without_producer():
    bad = spec_with(OutputActivityRatio={("R", "SRC", "F1", "1", y): 0 for y in YEARS},
                    TotalTechnologyAnnualActivityLowerLimit={("R", "CONV", "2024"): 1})
    flagged_and_pass("S2", bad, BASE, layer_s)


def test_S3_dead_end_fuel():
    bad = spec_with(sets={"FUEL": ["F1", "DEM", "WASTE"]},
                    OutputActivityRatio={("R", "SRC", "WASTE", "1", y): 0.2 for y in YEARS})
    flagged_and_pass("S3", bad, BASE, layer_s, cls="WARN")


def test_S4_forced_with_dead_chain():
    bad = spec_with(TotalAnnualMaxCapacity={("R", "SRC", y): 0 for y in YEARS},
                    TotalTechnologyAnnualActivityLowerLimit={("R", "CONV", "2024"): 1})
    good = spec_with(TotalTechnologyAnnualActivityLowerLimit={("R", "CONV", "2024"): 1})
    flagged_and_pass("S4", bad, good, layer_s)


def test_S5_duplicate_key():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        v = view_of(t, BASE)
        text = (t / "BAU_0.txt").read_text().replace("R SRC 2023 1\n", "R SRC 2023 1\nR SRC 2023 2\n", 1)
        (t / "bad.txt").write_text(text)
        d = gmpl.read_data(str(t / "bad.txt"), v.d.dims)
        bad = list(layer_s(View(d, "R", thresholds()), ctx()))
        good = list(layer_s(v, ctx()))
        assert found(bad, "S5", "FAIL") and not found(good, "S5")


def test_S6_capacity_factor_range():
    bad = spec_with(CapacityFactor={("R", "SRC", "S1", "2024"): 1.3})
    flagged_and_pass("S6", bad, BASE, layer_s)


def test_S7_missing_scenario_file():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for rel in ("config/gates/thresholds.csv", "config/scenarios/scenario_catalogue.csv",
                    "config/scenarios/rules/stage_controller.csv", "config/scenarios/technology_types.csv"):
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, t / rel)
        md = t / AREA / "M"
        (md / "Executables" / "BAU_0").mkdir(parents=True)
        (md / "B1_Output_Params" / "BAU").mkdir(parents=True)
        (md / "OSeMOSYS_Model.txt").write_text(MODEL, encoding="utf-8")
        write_data(md / "Executables" / "BAU_0" / "BAU_0.txt", BASE, md / "OSeMOSYS_Model.txt")
        m = {"model": "M", "path": "M", "kind": "sector", "a2_compiler": "a2.py", "b1_runner": "b1.py",
             "scenarios": "BAU|NDC", "base_scenario": "BAU", "stage3": "no"}
        rows, _, _ = RUN.check_model((m, "b1", [], t / AREA, t / AREA, t))
        assert [r for r in found(rows, "S7", "FAIL") if r["scenario"] == "NDC"]
        assert not [r for r in found(rows, "S7") if r["scenario"] == "BAU"]


# ------------------------------------------------------------------------------------------------ layer B
def test_B1_min_above_max_capacity():
    bad = spec_with(TotalAnnualMinCapacity={("R", "SRC", "2024"): 50}, TotalAnnualMaxCapacity={("R", "SRC", "2024"): 40})
    good = spec_with(TotalAnnualMinCapacity={("R", "SRC", "2024"): 30}, TotalAnnualMaxCapacity={("R", "SRC", "2024"): 40})
    flagged_and_pass("B1", bad, good, layer_b)


def test_B2_min_above_max_investment():
    bad = spec_with(TotalAnnualMinCapacityInvestment={("R", "SRC", "2024"): 5},
                    TotalAnnualMaxCapacityInvestment={("R", "SRC", "2024"): 4})
    good = spec_with(TotalAnnualMinCapacityInvestment={("R", "SRC", "2024"): 3},
                     TotalAnnualMaxCapacityInvestment={("R", "SRC", "2024"): 4})
    flagged_and_pass("B2", bad, good, layer_b)


def test_B3_lower_above_upper_activity():
    bad = spec_with(TotalTechnologyAnnualActivityLowerLimit={("R", "SRC", "2024"): 5},
                    TotalTechnologyAnnualActivityUpperLimit={("R", "SRC", "2024"): 4})
    good = spec_with(TotalTechnologyAnnualActivityLowerLimit={("R", "SRC", "2024"): 3},
                     TotalTechnologyAnnualActivityUpperLimit={("R", "SRC", "2024"): 4})
    flagged_and_pass("B3", bad, good, layer_b)


def test_B4_model_period_limits():
    bad = spec_with(TotalTechnologyAnnualActivityLowerLimit={("R", "SRC", y): 5 for y in YEARS},
                    TotalTechnologyModelPeriodActivityUpperLimit={("R", "SRC"): 12})
    good = spec_with(TotalTechnologyAnnualActivityLowerLimit={("R", "SRC", y): 5 for y in YEARS},
                     TotalTechnologyModelPeriodActivityUpperLimit={("R", "SRC"): 15})
    flagged_and_pass("B4", bad, good, layer_b)


def test_B5_residual_above_max():
    bad = spec_with(ResidualCapacity={("R", "SRC", "2024"): 2}, TotalAnnualMaxCapacity={("R", "SRC", "2024"): 1.5})
    good = spec_with(ResidualCapacity={("R", "SRC", "2024"): 1}, TotalAnnualMaxCapacity={("R", "SRC", "2024"): 1.5})
    flagged_and_pass("B5", bad, good, layer_b)


def test_B6_residual_plus_committed_above_max():
    bad = spec_with(ResidualCapacity={("R", "SRC", "2024"): 1.0},
                    TotalAnnualMinCapacityInvestment={("R", "SRC", "2023"): 0.5},
                    TotalAnnualMaxCapacity={("R", "SRC", "2024"): 1.4999})
    good = spec_with(ResidualCapacity={("R", "SRC", "2024"): 1.0},
                     TotalAnnualMinCapacityInvestment={("R", "SRC", "2023"): 0.5},
                     TotalAnnualMaxCapacity={("R", "SRC", "2024"): 1.5})
    flagged_and_pass("B6", bad, good, layer_b)


def test_B7_min_capacity_unreachable():
    inv = {("R", "SRC", y): 0.1 for y in YEARS}
    bad = spec_with(TotalAnnualMinCapacity={("R", "SRC", "2024"): 1}, TotalAnnualMaxCapacityInvestment=inv)
    good = spec_with(TotalAnnualMinCapacity={("R", "SRC", "2024"): 0.15}, TotalAnnualMaxCapacityInvestment=inv)
    flagged_and_pass("B7", bad, good, layer_b)


def test_B8_lower_limit_above_capacity_allows():
    cap = {("R", "SRC", y): 2 for y in YEARS}
    bad = spec_with(TotalAnnualMaxCapacity=cap, TotalTechnologyAnnualActivityLowerLimit={("R", "SRC", "2024"): 2.5})
    good = spec_with(TotalAnnualMaxCapacity=cap, TotalTechnologyAnnualActivityLowerLimit={("R", "SRC", "2024"): 1.5})
    flagged_and_pass("B8", bad, good, layer_b)


# ------------------------------------------------------------------------------------------------ layer P
def test_P1_fuel_short_in_year_and_slice():
    bad = spec_with(TotalTechnologyAnnualActivityUpperLimit={("R", "SRC", "2024"): 8})
    good = spec_with(TotalTechnologyAnnualActivityUpperLimit={("R", "SRC", "2024"): 12})
    flagged_and_pass("P1", bad, good, layer_p)
    # time slice: capacity 21 a year covers 10 a year but not a profile of 0.9 in one slice of half the year
    slc = spec_with(TotalAnnualMaxCapacity={("R", "CONV", "2024"): 12},
                    SpecifiedDemandProfile={("R", "DEM", "S1", "2024"): 0.9, ("R", "DEM", "S2", "2024"): 0.1})
    rows = run_layers(slc, layer_p)
    assert [r for r in found(rows, "P1", "FAIL") if r["timeslice"] == "S1"], rows


def test_P2_emission_limit_unreachable():
    bad = spec_with(AnnualEmissionLimit={("R", "CO2", "2024"): 0.5})
    good = spec_with(AnnualEmissionLimit={("R", "CO2", "2024"): 1.5})
    flagged_and_pass("P2", bad, good, layer_p)
    # two levels: emissions sit on the fuel supply, a ceiling on the clean vehicle forces the fossil path
    two = {"sets": {"TECHNOLOGY": ["GSUP", "ESUP", "CARG", "CARE"], "FUEL": ["GSL", "ELE", "DEM"]}}

    def two_level(ceiling):
        s = copy.deepcopy(BASE)
        s["sets"].update(two["sets"])
        p = s["params"]
        p["OperationalLife"] = {("R", t): 10 for t in two["sets"]["TECHNOLOGY"]}
        p["CapacityToActivityUnit"] = {("R", t): 1 for t in two["sets"]["TECHNOLOGY"]}
        p["OutputActivityRatio"] = {k: 1 for y in YEARS for k in (("R", "GSUP", "GSL", "1", y), ("R", "ESUP", "ELE", "1", y),
                                                                     ("R", "CARG", "DEM", "1", y), ("R", "CARE", "DEM", "1", y))}
        p["InputActivityRatio"] = {k: 1 for y in YEARS for k in (("R", "CARG", "GSL", "1", y), ("R", "CARE", "ELE", "1", y))}
        p["EmissionActivityRatio"] = {("R", "GSUP", "CO2", "1", y): 1 for y in YEARS}
        p["CapitalCost"] = {}
        p["TotalTechnologyAnnualActivityUpperLimit"] = {("R", "CARE", "2024"): ceiling}
        p["AnnualEmissionLimit"] = {("R", "CO2", "2024"): 5}
        return s
    flagged_and_pass("P2", two_level(4), two_level(6), layer_p)


def test_P3_renewable_target_unreachable():
    tags = {"RETagFuel": {("R", "DEM", "2024"): 1}, "RETagTechnology": {("R", "CONV", "2024"): 1},
            "REMinProductionTarget": {("R", "2024"): 0.9}}
    bad = spec_with(**tags, TotalTechnologyAnnualActivityUpperLimit={("R", "CONV", "2024"): 10})
    bad["params"]["SpecifiedAnnualDemand"][("R", "DEM", "2024")] = 10
    bad["sets"]["TECHNOLOGY"] = ["SRC", "CONV", "ALT"]
    bad["params"]["OutputActivityRatio"].update({("R", "ALT", "DEM", "1", y): 1 for y in YEARS})
    bad["params"]["TotalTechnologyAnnualActivityUpperLimit"][("R", "CONV", "2024")] = 5
    good = spec_with(**tags)
    flagged_and_pass("P3", bad, good, layer_p)


def test_P4_reserve_margin_uncovered():
    tags = {"ReserveMargin": {("R", "2024"): 1.2}, "ReserveMarginTagFuel": {("R", "DEM", "2024"): 1},
            "ReserveMarginTagTechnology": {("R", "CONV", "2024"): 1}}
    bad = spec_with(**tags, TotalAnnualMaxCapacity={("R", "CONV", "2024"): 11})
    good = spec_with(**tags, TotalAnnualMaxCapacity={("R", "CONV", "2024"): 13})
    flagged_and_pass("P4", bad, good, layer_p)


# ------------------------------------------------------------------------------------------------ layer R
def two_scenarios(tmp: Path, policy_changes, base_changes=None):
    vb = view_of(tmp, spec_with(**(base_changes or {})), "BAU_0.txt")
    vp = view_of(tmp, spec_with(**{**(base_changes or {}), **policy_changes}), "NDC_0.txt")
    return {"BAU": vb, "NDC": vp}


def test_R1_register_value_stale():
    reg = [{"model": "M", "parameter": "CapitalCost", "tech": "SRC", "year": "2024", "before": "1", "after": "2",
            "unit": "", "_where": "job/value_register.csv line 2"}]
    with tempfile.TemporaryDirectory() as tmp:
        vs = two_scenarios(Path(tmp), {})
        bad = list(value_register_check({"path": "M"}, vs, ctx(), reg, {}))
        reg[0]["before"], reg[0]["after"] = "3", "1"
        good = list(value_register_check({"path": "M"}, vs, ctx(), reg, {}))
    assert found(bad, "R1", "FAIL") and not found(good, "R1")


def test_R2_emission_penalty():
    bad = spec_with(EmissionsPenalty={("R", "CO2", "2024"): 10})
    flagged_and_pass("R2", bad, BASE, layer_r_scenario)


def test_R3_rule_outputs_in_range():
    bad = spec_with(REMinProductionTarget={("R", "2024"): 1.35})
    good = spec_with(REMinProductionTarget={("R", "2024"): 0.95})
    flagged_and_pass("R3", bad, good, layer_r_scenario)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        from clewise.gates import config as GCF
        (t / GCF.folder_rel("stage1_output")).mkdir(parents=True)
        (t / GCF.folder_rel("stage1_output") / "RENEWABLE_TARGETS.csv").write_text(
            "country,scenario,year,value,basis,value_ids,derivation\nX,NDC,2030,1.35,capacity rule,,test\n"
            "X,NDC,2035,0.9,capacity rule,,test\n")
        rows = list(renewable_rule_outputs(t, ctx(point="final")))
    assert len(found(rows, "R3", "FAIL")) == 1


def test_R4_history_identical():
    with tempfile.TemporaryDirectory() as tmp:
        bad = list(history_identity({}, two_scenarios(Path(tmp), {"CapitalCost": {("R", "SRC", "2023"): 5}}),
                                    ctx(), stage3_model=False))
        good = list(history_identity({}, two_scenarios(Path(tmp), {"CapitalCost": {("R", "SRC", "2025"): 5}}),
                                     ctx(), stage3_model=False))
    assert found(bad, "R4", "FAIL") and not found(good, "R4")


def _no_limit_root(t: Path, rows):
    """A temporary root with the tables R4, R5 and R12 read and a config/gates/no_limit_values.csv of the given rows
    (model, parameter, value, is_default)."""
    for rel in ("config/gates/thresholds.csv", "config/scenarios/rules/stage_controller.csv",
                "config/scenarios/scenario_catalogue.csv", "config/scenarios/technology_types.csv"):
        (t / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(HERE / rel, t / rel)
    with open(t / "config" / "gates" / "no_limit_values.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["model", "parameter", "value", "is_default", "declared_in", "line_text", "read_by"])
        for m, p, v, d in rows:
            w.writerow([m, p, v, d, "test", "test", "test"])
    return t


def test_R12_lts_equals_ndc_through_until():
    """R12 fails on an LTS value that differs from NDC in a year up to lts_equals_ndc_until; a pair of declared
    no-limit values and an absent key read as its default pass."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [("TEST", "TotalAnnualMaxCapacity", 99999, "yes"),
                                       ("TEST", "TotalAnnualMaxCapacity", 9999999999, "no")])
        vn = view_of(t, spec_with(TotalAnnualMaxCapacity={("R", "CONV", "2025"): 99999}), "NDC_0.txt")
        bad = view_of(t, spec_with(CapitalCost={("R", "SRC", "2025"): 5}), "LTS_0.txt")
        good = view_of(t, spec_with(TotalAnnualMaxCapacity={("R", "CONV", "2024"): 9999999999}), "LTS_0.txt")
        rb = list(lts_equals_ndc({}, {"NDC": vn, "LTS": bad}, ctx(root=t), stage3_model=False))
        rg = list(lts_equals_ndc({}, {"NDC": vn, "LTS": good}, ctx(root=t), stage3_model=False))
    assert found(rb, "R12", "FAIL") and not found(rg, "R12"), (rb, rg)


def _r13_spec(names, **changes):
    """BASE with SRC renamed (a power plant PPX or a vehicle type TRVEH), plus the given parameter values."""
    s = copy.deepcopy(BASE)
    s["sets"]["TECHNOLOGY"] = [names.get(t, t) for t in s["sets"]["TECHNOLOGY"]]
    s["params"] = {n: {tuple(names.get(x, x) for x in k): v for k, v in vals.items()} for n, vals in s["params"].items()}
    for n, vals in changes.items():
        s["params"].setdefault(n, {}).update(vals)
    return s


def test_R13_plant_with_placeholder_cost_and_open_limit():
    """R13 fails on a power plant with CapitalCost 1 (at the placeholder threshold) whose activity upper limit OPT
    released (BAU 5 in 2025, OPT the no-limit default) and whose capacity is open; the same plant held at maximum
    capacity 0 passes."""
    p = {"SRC": "PPX"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        bau = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 5}), "BAU.txt")
        opt_open = view_of(t, _r13_spec(p), "OPT.txt")
        opt_zero = view_of(t, _r13_spec(p, TotalAnnualMaxCapacity={("R", "PPX", "2025"): 0}), "OPT0.txt")
        c = ctx(point="final")
        bad = list(opt_placeholder_cost_open({"BAU": bau, "OPT": opt_open}, c, {"OPT": "opt"}))
        good = list(opt_placeholder_cost_open({"BAU": bau, "OPT": opt_zero}, c, {"OPT": "opt"}))
    assert found(bad, "R13", "FAIL") and bad[0]["technology"] == "PPX", bad
    assert not found(good, "R13"), good


def test_R13_vehicle_without_cost_that_keeps_bau_limits_passes():
    """A vehicle type with no CapitalCost whose limits OPT keeps as in BAU has no released key: R13 passes. The same
    vehicle with its upper limit released fails (control)."""
    v = {"SRC": "TRVEH"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        lim = {"TotalTechnologyAnnualActivityUpperLimit": {("R", "TRVEH", "2025"): 5}}
        s = _r13_spec(v, **lim)
        s["params"]["CapitalCost"] = {k: x for k, x in s["params"]["CapitalCost"].items() if k[1] != "TRVEH"}
        bau = view_of(t, s, "BAU.txt")
        kept = view_of(t, s, "OPT.txt")
        s2 = copy.deepcopy(s)
        del s2["params"]["TotalTechnologyAnnualActivityUpperLimit"][("R", "TRVEH", "2025")]
        opened = view_of(t, s2, "OPT1.txt")
        c = ctx(point="final")
        good = list(opt_placeholder_cost_open({"BAU": bau, "LTSOPT": kept}, c, {"LTSOPT": "lts_optimal"}))
        bad = list(opt_placeholder_cost_open({"BAU": bau, "LTSOPT": opened}, c, {"LTSOPT": "lts_optimal"}))
    assert not found(good, "R13"), good
    assert found(bad, "R13", "FAIL") and "vehicle type" in bad[0]["message"], bad


def test_R13_rule8_build_limit_up_to_start_year_is_not_a_release():
    """LAC_RUN_FIX2: a maximum investment that rule 8 writes up to scenario_start_year (the solved base build, here a
    no-limit build of 99999 written 99999.1) on a technology without a capital cost is not a released limit; the same
    key after the start year is (control: R13 fails)."""
    v = {"SRC": "TRVEH"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        s = _r13_spec(v)
        s["params"]["CapitalCost"] = {k: x for k, x in s["params"]["CapitalCost"].items() if k[1] != "TRVEH"}
        s["params"]["TotalAnnualMaxCapacityInvestment"] = {("R", "TRVEH", "2025"): 99999}
        bau = view_of(t, s, "BAU.txt")
        s8 = copy.deepcopy(s)
        s8["params"]["TotalAnnualMaxCapacityInvestment"] = {("R", "TRVEH", "2025"): 99999.1}
        held = view_of(t, s8, "OPT.txt")
        c = ctx(point="final")
        good = list(opt_placeholder_cost_open({"BAU": bau, "OPT": held}, c, {"OPT": "opt"}))
        import clewise.gates.standard as GS
        old = GS.C.controller
        GS.C.controller = lambda root, key: "2024" if key == "scenario_start_year" else old(root, key)
        try:
            bad = list(opt_placeholder_cost_open({"BAU": bau, "OPT": held}, c, {"OPT": "opt"}))
        finally:
            GS.C.controller = old
    assert not found(good, "R13"), good
    assert found(bad, "R13", "FAIL"), bad


def test_D1_large_values_that_differ_are_flagged():
    """A CR_IPPU-like case: two HFC values at or above 99,999 that differ (a demand, not a limit) are flagged by R4 and
    R5; the same pair on a limit parameter, both declared no-limit values of the model, counts as equal."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [("TEST", "TotalTechnologyAnnualActivityUpperLimit", 150000, "no"),
                                       ("TEST", "TotalTechnologyAnnualActivityUpperLimit", 400000, "no")])
        demand = two_scenarios(t, {"SpecifiedAnnualDemand": {("R", "DEM", y): 400000 for y in YEARS}},
                               {"SpecifiedAnnualDemand": {("R", "DEM", y): 150000 for y in YEARS}})
        r5 = list(bau_differences("M", demand, ctx(root=t), {}))
        r4 = list(history_identity({}, demand, ctx(root=t), stage3_model=False))
        limit = two_scenarios(t, {"TotalTechnologyAnnualActivityUpperLimit": {("R", "SRC", y): 400000 for y in YEARS}},
                              {"TotalTechnologyAnnualActivityUpperLimit": {("R", "SRC", y): 150000 for y in YEARS}})
        r5l = list(bau_differences("M", limit, ctx(root=t), {}))
        undeclared = two_scenarios(t, {"TotalTechnologyAnnualActivityUpperLimit": {("R", "SRC", "2025"): 400001}},
                                   {"TotalTechnologyAnnualActivityUpperLimit": {("R", "SRC", "2025"): 150000}})
        r5u = list(bau_differences("M", undeclared, ctx(root=t), {}))
    assert found(r5, "R5", "FAIL") and found(r4, "R4", "FAIL"), (r5, r4)
    assert not found(r5l, "R5"), r5l
    assert found(r5u, "R5", "FAIL"), r5u


def test_D1_absent_key_reads_declared_default():
    """A key absent from a file reads as the default the file declares, else the default of no_limit_values.csv;
    with neither it reads 0 and the parameter is recorded."""
    from clewise.gates.standard import ValueReader
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [("TEST", "TotalAnnualMaxCapacity", 9999999999, "yes")])
        rd = ValueReader(ctx(root=t))
        declared = gmpl.Param("TotalAnnualMaxCapacity", default=99999.0)
        silent = gmpl.Param("TotalAnnualMaxCapacity", default=None)
        none = gmpl.Param("ResidualCapacity", default=None)
        key = ("R", "SRC", "2025")
        assert rd.get(declared, "TotalAnnualMaxCapacity", key) == 99999.0
        assert rd.get(silent, "TotalAnnualMaxCapacity", key) == 9999999999.0
        assert rd.get(None, "TotalAnnualMaxCapacity", key) == 9999999999.0
        assert rd.get(none, "ResidualCapacity", key) == 0.0 and rd.no_default == {"ResidualCapacity"}
        # BAU holds a maximum of 0 that the policy file lacks: the policy reads its declared default, so R5 sees it
        vs = two_scenarios(t, {}, {"TotalAnnualMaxCapacity": {("R", "SRC", "2025"): 0}})
        vs["NDC"].d.params["TotalAnnualMaxCapacity"].values.clear()
        rows = list(bau_differences("M", vs, ctx(root=t), {}))
    assert found(rows, "R5", "FAIL"), rows


def test_D2_old_scenario_names_mapped_or_retired():
    """R1 maps a register row's scenario through config/gates/scenario_renames.csv: a renamed scenario is checked under
    its new name (a stale value fails), a retired one is counted as retired, not as unchecked."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [])
        (t / "config" / "gates" / "scenario_renames.csv").write_text(
            "model,old_name,new_name,basis\nM,NDCcond,NDC,test\nM,NDCincond,retired,test\n", encoding="utf-8")
        vs = two_scenarios(t, {})
        reg = [{"model": "M", "parameter": "CapitalCost", "tech": "NDCcond|SRC", "year": "2024", "before": "1",
                "after": "2", "unit": "", "_where": "job/value_register.csv line 2"},
               {"model": "M", "parameter": "CapitalCost", "tech": "NDCincond|SRC", "year": "2024", "before": "1",
                "after": "2", "unit": "", "_where": "job/value_register.csv line 3"}]
        c = ctx(root=t)
        rows = list(value_register_check({"path": "M"}, vs, c, reg, {}))
    u = c["_r1_unchecked"]["M"]
    assert [r["scenario"] for r in found(rows, "R1", "FAIL")] == ["NDC"], rows
    assert u["retired_rows"] == 1 and u["register_rows"] == 0, u


def test_R1_unchecked_counts_rows_and_scenario_years():
    """r1_unchecked is reported twice: register rows (once per row) and scenario-years (once per cell)."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [])
        vs = two_scenarios(t, {})
        reg = [{"model": "M", "parameter": "CapitalCost", "tech": "SRC", "year": "", "before": "3", "after": "4",
                "unit": "", "_where": "job/value_register.csv line 2"},
               {"model": "M", "parameter": "CapitalCost", "tech": "SRC", "year": "2024", "before": "x", "after": "4",
                "unit": "", "_where": "job/value_register.csv line 3"}]
        c = ctx(root=t)
        list(value_register_check({"path": "M"}, vs, c, reg, {}))
    u = c["_r1_unchecked"]["M"]
    # row 2: 3 years x 2 scenarios neither before nor after; row 3: not a number
    assert u["register_rows"] == 2 and u["scenario_years"] == 6, u


def test_R7_folder_missing_is_one_fail():
    """R7 reports one FAIL row per scenario whose A2_Output_Params folder is missing, and no UNTRACED rows for it."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [])
        vs = {"BAU": view_of(t, spec_with(TotalAnnualMaxCapacity={("R", "SRC", "2024"): 7,
                                                                  ("R", "CONV", "2024"): 8}))}
        m = {"model": "M", "path": "M", "a2_compiler": "a2.py", "b1_runner": "b1.py"}
        missing = list(provenance(m, vs, ctx(root=t), [], None, t))
        (t / AREA / "M" / "A2_Output_Params" / "BAU").mkdir(parents=True)
        present = list(provenance(m, vs, ctx(root=t), [], None, t))
    assert len(found(missing, "R7", "FAIL")) == 1 and not found(missing, "R7", "WARN"), missing
    assert len(found(present, "R7", "WARN")) == 2 and not found(present, "R7", "FAIL"), present


def test_R5_difference_registered():
    with tempfile.TemporaryDirectory() as tmp:
        vs = two_scenarios(Path(tmp), {"CapitalCost": {("R", "SRC", "2025"): 5}})
        bad = list(bau_differences("M", vs, ctx(), {}))
        good = list(bau_differences("M", vs, ctx(), {("M", "CapitalCost", "NDC", "SRC", "", ""): [(2025, 2025)]}))
    assert found(bad, "R5", "FAIL") and not found(good, "R5")


def _targets_root(t: Path, rows):
    """A temporary root with the tables R6, R9 and R10 read and a published_values_loaded.csv of the given rows."""
    (t / "config" / "gates").mkdir(parents=True, exist_ok=True)
    (t / "config" / "scenarios").mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "config" / "gates" / "thresholds.csv", t / "config" / "gates" / "thresholds.csv")
    shutil.copy(HERE / "config" / "scenarios" / "scenario_catalogue.csv",
                t / "config" / "scenarios" / "scenario_catalogue.csv")
    (t / "inputs" / "scenarios").mkdir(parents=True, exist_ok=True)
    (t / "inputs" / "scenarios" / "scenario_values.csv").write_text(
        "country,scenario,lever,lever_kind,year,value,unit,source_id,value_id,note\n", encoding="utf-8")
    job = t / _folder_rel("registers")
    job.mkdir(parents=True, exist_ok=True)
    head = ("value_id,country,scenario,year,value_standard,unit_standard,check_status,result,model_input,value_written,"
            "unit_written,reason\n")
    body = "".join(f"{vid},X,{sc},{year},{val},fraction,3 of 3,loaded,M/B1_Scenario_Config.xlsx Tech_Adoption {sc} SRC "
                   f"{col},{val},share,\n" for vid, sc, year, col, val in rows)
    (job / "published_values_loaded_1_job.csv").write_text(head + body, encoding="utf-8")
    (t / AREA / "M").mkdir(parents=True, exist_ok=True)


def test_R6_published_target_exact():
    import pandas as pd
    res = {}
    for case, col in (("own year", "v_2025"), ("later column", "v_2040")):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _targets_root(t, [("X-T1", "NDC", 2025, col, 0.1)])
            vs = two_scenarios(t, {})
            pd.DataFrame({"Scenario": ["NDC"], "Tech_Set": ["SRC"], "v_2025": [0.1 if col == "v_2025" else "interp"],
                          "v_2040": [0.1], "Restriction_Type": ["Min/Max"]}).to_excel(
                t / AREA / "M" / "B1_Scenario_Config.xlsx", sheet_name="Tech_Adoption", index=False)
            res[case] = list(published_targets_exact({"path": "M"}, vs, ctx(root=t), t))
    assert found(res["later column"], "R6", "FAIL") and not found(res["own year"], "R6")


def test_R9_published_value_compiled():
    # SRC is the class technology, CONV its group (it takes SRC's output F1); share = SRC lower / (0.999 x CONV lower)
    res = {}
    for case, src_low in (("exact", 0.999), ("off", 0.5)):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _targets_root(t, [("X-T1", "NDC", 2025, "v_2025", 0.1)])
            vs = two_scenarios(t, {"TotalTechnologyAnnualActivityLowerLimit": {("R", "SRC", "2025"): src_low,
                                                                              ("R", "CONV", "2025"): 10}})
            res[case] = list(published_values_compiled({"path": "M"}, vs, ctx(root=t), t))
    assert found(res["off"], "R9", "FAIL") and not found(res["exact"], "R9")


def test_R9_renewable_share_floor_kept_by_base():
    """LAC_RUN_FIX2: at the final point a scenario whose implied renewable share is above its published share passes
    where the base scenario implies that share in the year (the scenario keeps the base share); above it without
    such a base, and below it, it fails."""
    path = "CostaRica/CR_ENERGY/t1_confection"
    res = {}
    for case, ndc_ren, bau_ren in (("kept base", 7, 7), ("above base", 7, 5), ("published", 5, 3), ("below", 4, 3)):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _targets_root(t, [])
            (t / "inputs" / "scenarios" / "scenario_values.csv").write_text(
                "country,scenario,lever,lever_kind,year,value,unit,source_id,value_id,note\n"
                "CostaRica,NDC,renewable_share,share of generation,2025,0.5,fraction,S,S-T1,test\n",
                encoding="utf-8")
            names = {"SRC": "PPHYD", "CONV": "PPDSL"}
            vb = view_of(t, _r13_spec(names, TotalTechnologyAnnualActivityLowerLimit={
                ("R", "PPHYD", "2025"): bau_ren, ("R", "PPDSL", "2025"): 10 - bau_ren}), "BAU.txt")
            vn = view_of(t, _r13_spec(names, TotalTechnologyAnnualActivityLowerLimit={
                ("R", "PPHYD", "2025"): ndc_ren, ("R", "PPDSL", "2025"): 10 - ndc_ren}), "NDC.txt")
            res[case] = [r for r in published_values_compiled({"path": path}, {"BAU": vb, "NDC": vn},
                                                               ctx(root=t, point="final"), t)
                         if r["parameter"] == "renewable share"]
    assert not res["kept base"] and not res["published"], res
    assert found(res["above base"], "R9", "FAIL") and found(res["below"], "R9", "FAIL"), res


def test_R10_lts_not_below_ndc():
    res = {}
    for case, lts_low in (("above", 1.5), ("below", 0.5)):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            _targets_root(t, [("X-T1", "LTS", 2025, "v_2025", 0.1)])
            low = {("R", "CONV", "2025"): 10}
            vb = view_of(t, spec_with(), "BAU_0.txt")
            vn = view_of(t, spec_with(TotalTechnologyAnnualActivityLowerLimit={**low, ("R", "SRC", "2025"): 0.999}),
                         "NDC_0.txt")
            vl = view_of(t, spec_with(TotalTechnologyAnnualActivityLowerLimit={**low, ("R", "SRC", "2025"): lts_low}),
                         "LTS_0.txt")
            res[case] = list(lts_not_below_ndc({"path": "M"}, {"BAU": vb, "NDC": vn, "LTS": vl}, ctx(root=t), t))
    assert found(res["below"], "R10", "FAIL") and not found(res["above"], "R10")


def test_R7_untraced_limit():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for rel in ("config/scenarios/rules/stage_controller.csv", "config/scenarios/technology_types.csv"):
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, t / rel)
        vs = {"BAU": view_of(t, spec_with(TotalAnnualMaxCapacity={("R", "SRC", "2024"): 7}))}
        m = {"model": "M", "path": "M", "a2_compiler": "a2.py", "b1_runner": "b1.py"}
        (t / AREA / "M" / "A2_Output_Params" / "BAU").mkdir(parents=True)  # present but without the value
        bad = list(provenance(m, vs, ctx(root=t), [], None, t))
        reg = [{"model": "M", "parameter": "TotalAnnualMaxCapacity", "tech": "SRC", "year": "2024", "after": "7",
                "_where": "job/value_register.csv line 2"}]
        good = list(provenance(m, vs, ctx(root=t), reg, None, t))
    assert found(bad, "R7", "WARN") and not found(good, "R7")


def test_R8_free_unlimited_source():
    bad = spec_with(CapitalCost={("R", "SRC", y): 0 for y in YEARS})
    flagged_and_pass("R8", bad, BASE, layer_r_scenario, cls="WARN")


# ------------------------------------------------------------------------------------------------ layer X
def test_R4_rule8_history_build_limits_left_out():
    """A power plant build limit of a history year in an OPT file (OPT rule 8) is not an R4 finding when the file is
    named in the rule 8 set the suite builds; any other history difference still fails."""
    p = {"SRC": "PPX"}
    with tempfile.TemporaryDirectory() as tmp:
        t = _no_limit_root(Path(tmp), [])
        bau = view_of(t, _r13_spec(p), "BAU.txt")
        opt = view_of(t, _r13_spec(p, TotalAnnualMaxCapacityInvestment={("R", "PPX", "2023"): 0.5}), "OPT.txt")
        left = list(history_identity({}, {"BAU": bau, "OPT": opt}, ctx(root=t, point="final", _rule8={"OPT"}), True))
        kept = list(history_identity({}, {"BAU": bau, "OPT": opt}, ctx(root=t, point="final"), True))
    assert not found(left, "R4") and found(kept, "R4", "FAIL"), (left, kept)


def test_R13_ltsopt_read_against_lts():
    """LTSOPT keeps the LTS limit of a plant with a placeholder cost: no R13 finding when LTS is among the files,
    although the limit differs from BAU."""
    p = {"SRC": "PPX"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        bau = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 5}), "BAU.txt")
        lts = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 8}), "LTS.txt")
        ltsopt = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2025"): 8}), "LO.txt")
        c = ctx(point="final")
        rows = list(opt_placeholder_cost_open({"BAU": bau, "LTS": lts, "LTSOPT": ltsopt}, c,
                                              {"LTS": "lts", "LTSOPT": "lts_optimal"}))
    assert not found(rows, "R13"), rows


def test_P1_print_rounding_does_not_raise_a_floor():
    """A shortfall of a fuel below p1_raise_rel_tol of its requirement (print rounding of written limits) raises no
    least activity of another producer; a real shortfall does."""
    from clewise.gates.layers import propagate
    base = dict(sets={"TECHNOLOGY": ["SRC", "CONV", "ALT"]},
                OutputActivityRatio={("R", "ALT", "DEM", "1", y): 1 for y in YEARS},
                InputActivityRatio={("R", "ALT", "F1", "1", y): 1.5 for y in YEARS})
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        tiny = view_of(t, spec_with(**base, TotalTechnologyAnnualActivityUpperLimit={("R", "CONV", "2024"): 9.99995}),
                       "a.txt")
        real = view_of(t, spec_with(**base, TotalTechnologyAnnualActivityUpperLimit={("R", "CONV", "2024"): 9.9}),
                       "b.txt")
        lo1 = propagate(tiny, "2024", tiny.own_activity_bounds())[0]
        lo2 = propagate(real, "2024", real.own_activity_bounds())[0]
    assert lo1["ALT"] == 0 and abs(lo2["ALT"] - 0.1) < 1e-6, (lo1["ALT"], lo2["ALT"])


def _r14_root(t: Path, exceptions=()):
    """A temporary root with the tables R14 reads and a start year exceptions table of the given rows (model,
    scenario, parameter, technology, first year, last year)."""
    _no_limit_root(t, [])
    with open(t / "config" / "scenarios" / "rules" / "start_year_exceptions.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["model", "scenario", "parameter", "technology", "fuel", "emission", "first_year", "last_year",
                    "source_id", "value_id", "description"])
        for m, sc, p, tech, fy, ly in exceptions:
            w.writerow([m, sc, p, tech, "", "", fy, ly, "S", "S-T1", "test"])
    return t


def test_R14_start_year_identity():
    """R14 fails on an NDC value that differs from BAU in a year up to scenario_start_year (the test years all lie
    there); the same key listed in the start year exceptions table passes, and an identical file passes."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _r14_root(Path(tmp))
        vb = view_of(t, BASE, "BAU_0.txt")
        bad = view_of(t, spec_with(CapitalCost={("R", "SRC", "2025"): 5}), "NDC_0.txt")
        same = view_of(t, BASE, "LTS_0.txt")
        rows = list(start_year_identity({"model": "TEST"}, {"BAU": vb, "NDC": bad, "LTS": same}, ctx(root=t),
                                        {"NDC": "BAU", "LTS": "BAU"}))
        t2 = _r14_root(Path(tmp), [("TEST", "NDC", "CapitalCost", "SRC", 2025, 2025)])
        kept = list(start_year_identity({"model": "TEST"}, {"BAU": vb, "NDC": bad}, ctx(root=t2), {"NDC": "BAU"}))
    r = found(rows, "R14", "FAIL")
    assert len(r) == 1 and r[0]["scenario"] == "NDC" and r[0]["technology"] == "SRC", rows
    assert not found(kept, "R14"), kept


def test_R14_stage4_sources_and_build_limits():
    """LTSOPT is read against LTS (its base file) and a case against its scenario; the power plant build limits of
    OPT and LTSOPT in the years up to the start year are left out, any other OPT key that differs from BAU fails."""
    p = {"SRC": "PPX"}
    with tempfile.TemporaryDirectory() as tmp:
        t = _r14_root(Path(tmp))
        bau = view_of(t, _r13_spec(p), "BAU.txt")
        lts = view_of(t, _r13_spec(p, SpecifiedAnnualDemand={("R", "DEM", "2025"): 9}), "LTS.txt")
        ltsopt = view_of(t, _r13_spec(p, SpecifiedAnnualDemand={("R", "DEM", "2025"): 9},
                                      TotalAnnualMaxCapacityInvestment={("R", "PPX", "2025"): 0.5}), "LTSOPT.txt")
        opt_bad = view_of(t, _r13_spec(p, TotalTechnologyAnnualActivityUpperLimit={("R", "PPX", "2024"): 3}),
                          "OPT.txt")
        case = view_of(t, _r13_spec(p, SpecifiedAnnualDemand={("R", "DEM", "2025"): 9}), "LTS_fuel_high.txt")
        views = {"BAU": bau, "LTS": lts, "LTSOPT": ltsopt, "OPT": opt_bad, "LTS_fuel_high": case}
        rows = list(start_year_identity({"model": "TEST"}, views,
                                        ctx(root=t, point="final", _rule8={"LTSOPT", "OPT", "LTS_fuel_high"}),
                                        {"LTS": "LTS", "LTSOPT": "LTS", "OPT": "BAU", "LTS_fuel_high": "LTS"}))
    r = found(rows, "R14", "FAIL")
    assert [x["scenario"] for x in r] == ["OPT"], rows
    assert r[0]["parameter"] == "TotalTechnologyAnnualActivityUpperLimit", r


def test_R14_rule8_build_limits_of_ndc_left_out_only_where_rule8_writes():
    """LAC_RUN_FIX2 (F1): the build limits up to the start year (maximum and minimum investment, any technology) of a
    file rule 8 writes (an NDC FINAL file at the final point) are left out of R14; the same keys in a file rule 8 does
    not write (an NDC compiled file at the b1 point) fail."""
    p = {"SRC": "TRVEH"}
    with tempfile.TemporaryDirectory() as tmp:
        t = _r14_root(Path(tmp))
        bau = view_of(t, _r13_spec(p), "BAU.txt")
        ndc = view_of(t, _r13_spec(p, TotalAnnualMaxCapacityInvestment={("R", "TRVEH", "2025"): 0.5},
                                   TotalAnnualMinCapacityInvestment={("R", "TRVEH", "2025"): 0.4}), "NDC.txt")
        views = {"BAU": bau, "NDC": ndc}
        held = list(start_year_identity({"model": "TEST"}, views, ctx(root=t, point="final", _rule8={"NDC"}),
                                        {"NDC": "BAU"}))
        not_held = list(start_year_identity({"model": "TEST"}, views, ctx(root=t, point="b1"), {"NDC": "BAU"}))
    assert not found(held, "R14"), held
    assert sorted(x["parameter"] for x in found(not_held, "R14", "FAIL")) == [
        "TotalAnnualMaxCapacityInvestment", "TotalAnnualMinCapacityInvestment"], not_held


def test_X8_published_step_is_a_warning():
    """LAC_RUN_FIX2: X8 reads config/gates/published_steps.csv; a jump of a listed model, scenario and pair of years is
    a WARN, the same jump in another pair a FAIL."""
    from clewise.gates.results import no_emission_cliff
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "config" / "scenarios" / "rules").mkdir(parents=True)
        (t / "config" / "gates").mkdir(parents=True)
        for f in ("rules/stage_controller.csv", "scenario_catalogue.csv"):
            shutil.copy(HERE / "config" / "scenarios" / f, t / "config" / "scenarios" / f)
        (t / "config" / "gates" / "published_steps.csv").write_text(
            "model,scenario,from_year,to_year,source_id,value_id,description\n"
            "XM,NDC,2026,2027,S,S-T1,test\n", encoding="utf-8")
        yrs = {2026: {"energy_emissions_kt": "100"}, 2027: {"energy_emissions_kt": "70"},
               2028: {"energy_emissions_kt": "40"}}
        x = list(no_emission_cliff(t, {(("X", "XM"), "NDC"): yrs}, ["energy_emissions_kt"],
                                   ctx(point="results", root=t)))
    assert [(r["year"], r["class"]) for r in x] == [("2027", "WARN"), ("2028", "FAIL")], x


def test_X11_backstop_idle():
    """X11 fails when a backstop (a technology of the backstop activity table) runs in a solved file, one row per
    run and technology; a missing table fails; zero activity passes."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = results_case_mc(t, [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5]], [])
        assert found(rows, "X11", "FAIL") and "no backstop" in found(rows, "X11")[0]["message"]
        (t / "backstop_activity.csv").write_text(
            "country,model,scenario,case,technology,year,activity_pj,largest_cost\n"
            "X,XM,BAU,,BACK,2049,0,9999999\n"
            "X,XM,LTS,,BACK,2049,0.3,9999999\n"
            "X,XM,LTS,,BACK,2050,3,9999999\n"
            "X,XM,LTS,fuel_high,BACK,2050,1e-9,9999999\n", encoding="utf-8")
        from clewise.gates.results import backstop_idle
        x = list(backstop_idle(t, t / "results_summary.csv", ctx(point="results", root=t)))
    assert [(r["scenario"], r["year"]) for r in x] == [("LTS", "2049")], x
    assert "2 years" in x[0]["values"], x


def results_case(tmp: Path, rows, values):
    (tmp / "config" / "scenarios" / "rules").mkdir(parents=True)
    shutil.copy(HERE / "config" / "scenarios" / "rules" / "stage_controller.csv",
                tmp / "config" / "scenarios" / "rules" / "stage_controller.csv")
    shutil.copy(HERE / "config" / "scenarios" / "scenario_catalogue.csv",
                tmp / "config" / "scenarios" / "scenario_catalogue.csv")
    (tmp / "inputs" / "scenarios").mkdir(parents=True)
    (tmp / "inputs" / "scenarios" / "scenario_values.csv").write_text(
        "country,scenario,lever,lever_kind,year,value,unit,source_id,value_id,note\n" + values)
    f = tmp / "results_summary.csv"
    with open(f, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["country", "scenario", "year", "energy_emissions_kt", "gen_pj_solar", "newcap_gw_solar",
                    "renewable_share"])
        w.writerows(rows)
    return list(layer_x(tmp, f, ctx(point="results", root=tmp)))


def test_X1_jump():
    """X1 lists a jump of energy emissions in a pair X8 does not read (a later year up to scenario_start_year)."""
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), [["X", "BAU", 2020, 100, 5, 0, 0.5], ["X", "BAU", 2021, 60, 5, 0, 0.5]], "")
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), [["X", "BAU", 2020, 100, 5, 0, 0.5], ["X", "BAU", 2021, 95, 5, 0, 0.5]], "")
    assert found(bad, "X1", "WARN") and not found(good, "X1")


def test_X6_start_year_results_equal_bau():
    """X6 fails when a scenario differs from BAU by more than x6_identity_rel_tol up to scenario_start_year (2026);
    within the tolerance and after the start year it passes."""
    rows = [["X", "BAU", 2026, 100, 5, 0, 0.5], ["X", "NDC", 2026, 101, 5, 0, 0.5],
            ["X", "BAU", 2027, 100, 5, 0, 0.5], ["X", "NDC", 2027, 90, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, "")
    rows[1][3] = 100.3
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, "")
    x = found(bad, "X6", "FAIL")
    assert len(x) == 1 and x[0]["year"] == "2026", bad
    assert not found(good, "X6"), good


def test_X7_ndc_not_above_bau_after_start_year():
    rows = [["X", "BAU", 2030, 100, 5, 0, 0.5], ["X", "NDC", 2030, 101, 5, 0, 0.5], ["X", "LTS", 2030, 99, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, "")
    rows[1][3] = 100.4
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, "")
    assert [r["scenario"] for r in found(bad, "X7", "FAIL")] == ["NDC"] and not found(good, "X7")


def test_X8_no_cliff_after_start_year():
    """X8 fails on a jump above x1_emissions_jump whose later year is after the start year in a scenario without a
    case; a case (column case) is left to the X1 list."""
    rows = [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5], ["X", "XM", "BAU", "", 2031, 80, 5, 0, 0.5],
            ["X", "XM", "BAU", "fuel_high", 2030, 100, 5, 0, 0.5], ["X", "XM", "BAU", "fuel_high", 2031, 80, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        out = results_case_mc(Path(tmp), rows, [])
    x8 = found(out, "X8", "FAIL")
    assert [r["scenario"] for r in x8] == ["BAU"], x8
    assert [r["scenario"] for r in found(out, "X1", "WARN")] == ["BAU_fuel_high"], found(out, "X1")


def test_X9_unused_production():
    """X9 fails when the production of a fuel power plants produce exceeds demand plus use by more than
    x9_unused_share of production after history_end_year; history years and cases are not read."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = results_case_mc(t, [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5]], [])
        assert found(rows, "X9", "FAIL") and "no fuel balance" in found(rows, "X9")[0]["message"]
        (t / "fuel_balance.csv").write_text(
            "country,model,scenario,case,fuel,year,production,use,demand\n"
            "X,XM,BAU,,ELE,2024,100,90,0\n"
            "X,XM,BAU,,ELE,2030,100,98,0\n"
            "X,XM,BAU,,ELE,2031,100,95,4.5\n"
            "X,XM,BAU,fuel_high,ELE,2030,100,90,0\n", encoding="utf-8")
        from clewise.gates.results import unused_production
        x = list(unused_production(t, t / "results_summary.csv", ctx(point="results", root=t)))
    assert [r["year"] for r in x] == ["2030"], x


def test_X10_no_limit_value_in_results():
    """X10 fails on a result at or above no_limit_at_or_above (a new capacity of 99999); money is left out."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = results_case_mc(t, [["X", "XM", "BAU", "", 2030, 100, 5, 99999.0, 0.5]], [])
        (t / "paper_indicators.csv").write_text(
            "country,model,scenario,case,year,indicator,value,unit\n"
            "X,XM,BAU,,2030,discounted_cost_cumulative,150000,M US$\n"
            "X,XM,BAU,,2030,generation:solar,5,PJ\n", encoding="utf-8")
        from clewise.gates.results import no_limit_values
        x = list(no_limit_values(t, t / "results_summary.csv", ctx(point="results", root=t)))
    assert [r["parameter"] for r in x] == ["newcap_gw_solar"], x


def test_X2_target_met():
    val = "X,NDC,renewable_share,share of generation,2030,0.9,fraction,S,X-T1,test\n"
    rows = [["X", "BAU", 2030, 100, 5, 0, 0.5], ["X", "NDC", 2030, 100, 5, 0, 0.8]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, val)
    rows[1][6] = 0.9
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, val)
    assert found(bad, "X2", "FAIL") and not found(good, "X2")


def test_X4_lts_not_above_ndc_after_until():
    """X4 fails when LTS energy emissions exceed NDC in a year after lts_equals_ndc_until; within tolerance passes."""
    rows = [["X", "NDC", 2040, 100, 5, 0, 0.5], ["X", "LTS", 2040, 110, 5, 0, 0.5],
            ["X", "NDC", 2030, 100, 5, 0, 0.5], ["X", "LTS", 2030, 150, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, "")
    rows[1][3] = 100.4
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, "")
    assert found(bad, "X4", "FAIL") and not found(good, "X4"), (bad, good)


def test_X3_history_results_identical():
    rows = [["X", "BAU", 2023, 100, 5, 0, 0.5], ["X", "NDC", 2023, 187, 5, 0, 0.5]]
    with tempfile.TemporaryDirectory() as tmp:
        bad = results_case(Path(tmp), rows, "")
    rows[1][3] = 100
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case(Path(tmp), rows, "")
    assert found(bad, "X3", "WARN") and not found(good, "X3")


X_HEAD = ["country", "model", "scenario", "case", "year", "energy_emissions_kt", "gen_pj_solar", "newcap_gw_solar",
          "renewable_share"]


def results_case_mc(tmp: Path, rows, activity=None):
    """A results summary with the columns model and case (rows as X_HEAD) and, when given, a technology activity
    table beside it (X5)."""
    results_case(tmp, [], "")
    (tmp / "config" / "scenarios").mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "config" / "scenarios" / "technology_types.csv",
                tmp / "config" / "scenarios" / "technology_types.csv")
    f = tmp / "results_summary.csv"
    with open(f, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(X_HEAD)
        w.writerows(rows)
    if activity is not None:
        with open(tmp / "technology_activity.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["country", "model", "scenario", "case", "technology", "year", "plant_group", "activity_pj",
                        "capital_cost", "capital_cost_in_file"])
            w.writerows(activity)
    return list(layer_x(tmp, f, ctx(point="results", root=tmp)))


def test_X5_placeholder_cost_plant_produces_nothing():
    """X5 fails for a power plant with a capital cost at or below placeholder_cost_at_or_below (or absent from the
    file) after the last history year that produces after it; history output, a sourced cost or no output pass."""
    summ = [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5]]
    ok = [["X", "XM", "BAU", "", "PPGEO", 2024, "geothermal", 3.0, 1.0, "yes"],      # history year only
          ["X", "XM", "BAU", "", "PPGEO", 2030, "geothermal", 0.0, 1.0, "yes"],
          ["X", "XM", "BAU", "", "PPHDAM", 2030, "hydro", 5.0, 2500.0, "yes"],      # sourced cost
          ["X", "XM", "BAU", "", "DIST_DSL", 2030, "other", 9.0, 0.0, "no"]]        # not a power plant
    bad_cost = ok + [["X", "XM", "BAU", "fuel_high", "PPPVDS", 2031, "solar", 0.2, 1.0, "yes"]]
    bad_absent = ok + [["X", "XM", "OPT", "", "PWRSUG", 2040, "bioenergy", 0.5, 0.0, "no"]]
    with tempfile.TemporaryDirectory() as tmp:
        good = results_case_mc(Path(tmp), summ, ok)
    with tempfile.TemporaryDirectory() as tmp:
        bad1 = results_case_mc(Path(tmp), summ, bad_cost)
    with tempfile.TemporaryDirectory() as tmp:
        bad2 = results_case_mc(Path(tmp), summ, bad_absent)
    assert not found(good, "X5"), good
    x1 = [r for r in bad1 if r["check"] == "X5"]
    x2 = [r for r in bad2 if r["check"] == "X5"]
    assert len(x1) == 1 and x1[0]["technology"] == "PPPVDS" and x1[0]["scenario"] == "BAU_fuel_high", x1
    assert x1[0]["model"] == "XM" and x1[0]["class"] == "FAIL"
    assert len(x2) == 1 and x2[0]["technology"] == "PWRSUG" and "absent" in x2[0]["values"], x2


def test_X5_without_activity_table_fails():
    with tempfile.TemporaryDirectory() as tmp:
        rows = results_case_mc(Path(tmp), [["X", "XM", "BAU", "", 2030, 100, 5, 0, 0.5]])
    assert found(rows, "X5", "FAIL")


def test_X_rows_keyed_by_model_and_case():
    """With the columns model and case, the rows of two models of one country and of a case are kept apart: a case
    row does not replace the base row of the same year, and X3 compares a case with BAU of the same model."""
    rows = [["X", "XE", "BAU", "", 2023, 100, 5, 0, 0.5], ["X", "XE", "BAU", "dry", 2023, 187, 5, 0, 0.5],
            ["X", "XT", "BAU", "", 2023, 9, 0, 0, ""], ["X", "XT", "NDC", "", 2023, 9, 0, 0, ""]]
    with tempfile.TemporaryDirectory() as tmp:
        out = results_case_mc(Path(tmp), rows, [])
    x3 = [r for r in out if r["check"] == "X3"]
    assert len(x3) == 1 and x3[0]["model"] == "XE" and x3[0]["scenario"] == "BAU_dry", x3


def test_result_fields():
    assert FIELDS[:2] == ["check", "class"]


def _wording_root(t: Path, note):
    (t / "config" / "gates").mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "config" / "gates" / "process_words.csv", t / "config" / "gates" / "process_words.csv")
    (t / "inputs" / "scenarios").mkdir(parents=True, exist_ok=True)
    with open(t / "inputs" / "scenarios" / "values.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["country", "value", "note"])
        w.writerow(["X", "0.1", note])
    return t


def test_R11_process_words_flagged():
    from clewise.gates.wording import process_word_findings
    with tempfile.TemporaryDirectory() as tmp:
        t = _wording_root(Path(tmp), "ASSUMPTION: 0.1 of the fleet, kept as used by the earlier job (sheet Tech_Adoption)")
        rows = list(process_word_findings(t, ctx(point="b1")))
    assert found(rows, "R11", "FAIL"), rows
    assert any("row 2" in r["values"] and "note" in r["values"] for r in rows)


def test_R11_plain_wording_passes():
    from clewise.gates.wording import process_word_findings
    with tempfile.TemporaryDirectory() as tmp:
        t = _wording_root(Path(tmp), "ASSUMPTION: 0.1 of the light vehicle fleet electric in 2030, the share the "
                                     "national plan names for that year (p.12)")
        rows = list(process_word_findings(t, ctx(point="b1")))
    assert not found(rows, "R11"), rows


def test_R5_register_of_the_run_covers_its_cell():
    """R5 reads the register the run writes into the results folder: a tracked row covers its cell."""
    from clewise.gates.standard import load_difference_register
    head = ("model,parameter,scenario,technology,fuel,emission,year_group,cells,first_year,last_year,example_year,"
            "bau_value,policy_value,policy_measure,source\n")
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        res = t / _folder_rel("results")
        res.mkdir(parents=True)
        (res / "scenario_difference_register.csv").write_text(
            head + "M,CapitalCost,NDC,SRC,,,policy,1,2025,2025,2025,1,5,measure,\n"
            "M,VariableCost,NDC,SRC,,,policy,1,2025,2025,2025,1,5,other measure,\n", encoding="utf-8")
        reg, files = load_difference_register(t, thresholds())
        vs = two_scenarios(t, {"CapitalCost": {("R", "SRC", "2025"): 5}})
        rows = list(bau_differences("M", vs, ctx(), reg))
    assert len(files) == 1 and not found(rows, "R5"), rows


def test_models_table_is_current():
    """The tracked config/gates/models.csv equals the output of its builder (a stale table fails)."""
    from clewise.gates import models_table
    assert (HERE / "config" / "gates" / "models.csv").read_bytes().decode("utf-8") == \
        models_table.render(models_table.build(HERE)), "config/gates/models.csv is stale: run py -I clewise/gates/models_table.py"


def x12_root(tmp: Path, activity_rows, committed=""):
    """A results folder for X12: tables copied from the repository, a build rate limits table of country X and a
    technology activity table (country X, model XM)."""
    for rel in (("config", "scenarios", "rules", "stage_controller.csv"), ("config", "scenarios", "scenario_catalogue.csv"),
                ("config", "scenarios", "technology_types.csv"), ("inputs", "history", "normal_hydrology_groups.csv")):
        (tmp.joinpath(*rel[:-1])).mkdir(parents=True, exist_ok=True)
        shutil.copy(HERE.joinpath(*rel), tmp.joinpath(*rel))
    (tmp / "config" / "scenarios" / "rules" / "build_rate_limits.csv").write_text(
        "country,technology_group,technologies,largest_addition_mw\nX,solar,PPPVT,100\nX,wind,PPWNDON,100\n"
        "X,natural gas,PPNGS,\n", encoding="utf-8")
    (tmp / "config" / "gates").mkdir(parents=True, exist_ok=True)
    (tmp / "config" / "gates" / "join_committed_builds.csv").write_text(
        "model,technology,year,gw,source_id\n" + committed, encoding="utf-8")
    with open(tmp / "technology_activity.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["country", "model", "scenario", "case", "technology", "year", "plant_group", "activity_pj",
                    "capital_cost", "capital_cost_in_file", "new_capacity_gw"])
        groups = {"PPHDAM": "hydro", "PPCOA": "coal and petcoke", "PPPVT": "solar", "PPWNDON": "wind",
                  "PPNGS": "natural gas"}
        for t, y, a, nc in activity_rows:
            w.writerow(["X", "XM", "BAU", "", t, y, groups[t], a, 1000, "yes", nc])
    from clewise.gates.results import join_steps
    return list(join_steps(tmp, tmp / "results_summary.csv", {}, [], ctx(point="results", root=tmp)))


X12_GOOD = [("PPHDAM", 2024, 40, 0), ("PPHDAM", 2025, 38, 0), ("PPHDAM", 2026, 38, 0),
            ("PPCOA", 2024, 40, 0), ("PPCOA", 2025, 46, 0), ("PPCOA", 2026, 50, 0),
            ("PPPVT", 2024, 10, 0), ("PPPVT", 2025, 10.5, 0.05), ("PPPVT", 2026, 11, 0),
            ("PPWNDON", 2024, 10, 0), ("PPWNDON", 2025, 10.5, 0), ("PPWNDON", 2026, 11, 0)]


def test_X12_join_passes_rule_a_and_fails_a_plant_step():
    """X12: a run that follows rule A passes (plants with the change of total generation, the fossil plants with the
    hydro departure added back); a non-hydro, non-fossil plant whose output leaves the change of total generation by
    more than join_ratio_tolerance fails, and so do the fossil plants when they do not take the hydro difference."""
    with tempfile.TemporaryDirectory() as tmp:
        good = x12_root(Path(tmp), X12_GOOD)
    assert not found(good, "X12"), good
    bad = [(t, y, (5 if (t, y) == ("PPPVT", 2025) else 51 if (t, y) == ("PPCOA", 2025) else a), nc)
           for t, y, a, nc in X12_GOOD]
    with tempfile.TemporaryDirectory() as tmp:
        rows = x12_root(Path(tmp), bad)
    assert [(r.get("technology"), r["year"]) for r in found(rows, "X12", "FAIL") if r.get("technology")] == \
        [("PPPVT", "2025"), ("PPPVT", "2026")], rows
    hyd = [(t, y, (40 if t == "PPHDAM" else 42 if (t, y) == ("PPCOA", 2025) else 48 if (t, y) == ("PPCOA", 2026)
                   else a), nc) for t, y, a, nc in X12_GOOD]
    with tempfile.TemporaryDirectory() as tmp:
        rows = x12_root(Path(tmp), hyd)  # hydro flat, fossil grows with generation: passes
    assert not found(rows, "X12"), rows
    hyd_bad = [(t, y, (20 if t == "PPHDAM" and y > 2024 else 40 if t in ("PPHDAM", "PPCOA") else a), nc)
               for t, y, a, nc in X12_GOOD]
    with tempfile.TemporaryDirectory() as tmp:
        rows = x12_root(Path(tmp), hyd_bad)  # hydro halves in 2025 and the fossil plants do not take the difference
    assert "fossil plants" in [r["parameter"] for r in found(rows, "X12", "FAIL")], rows


def test_X12_new_capacity_record_and_committed_builds():
    """X12: new capacity of a plant group above its record year of additions fails; committed builds of the table
    raise the limit; a group without a record is a WARN above its committed builds."""
    rows_in = [(t, y, a, (0.5 if (t, y) == ("PPPVT", 2025) else 0.3 if (t, y) == ("PPWNDON", 2026) else nc))
               for t, y, a, nc in X12_GOOD] + [("PPNGS", 2024, 0, 0), ("PPNGS", 2025, 0, 0.05), ("PPNGS", 2026, 0, 0)]
    with tempfile.TemporaryDirectory() as tmp:
        rows = x12_root(Path(tmp), rows_in, committed="XM,PPWNDON,2026,0.3,SRC-1\n")
    got = sorted((r["class"], r["parameter"], r["year"]) for r in found(rows, "X12"))
    assert got == [("FAIL", "new capacity solar", "2025"), ("WARN", "new capacity natural gas", "2025")], got


def test_X12_input_form_compares_stage2_with_rule_a():
    """X12 at the final point: a Stage 2 share of a plateau year more than join_share_tolerance from the rule A share
    fails; a plant year a correction row sets is a WARN; equal shares pass."""
    from clewise.gates.results import compare_join_shares
    tol = thresholds()["join_share_tolerance"]
    exp = {("PPA", 2025): 0.5, ("PPB", 2025): 0.3, ("PPC", 2025): 0.2}
    got = {("PPA", 2025): 0.5 + tol / 2, ("PPB", 2025): 0.3 + 2 * tol, ("PPC", 2025): 0.1}
    rows = list(compare_join_shares(ctx(point="final"), exp, got, {("PPC", 2025): 0.1}, tol))
    assert [(r["class"], r["technology"]) for r in rows] == [("FAIL", "PPB"), ("WARN", "PPC")], rows


def x13_rows(tmp: Path, use_rows, committed=""):
    """X13 on a results folder: the stage controller copied from the repository, a join committed builds table and a
    capacity use table (country X, model XM, BAU). use_rows: (technology, year, total capacity, new capacity,
    activity, capital cost, required investment)."""
    rel = ("config", "scenarios", "rules", "stage_controller.csv")
    (tmp.joinpath(*rel[:-1])).mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE.joinpath(*rel), tmp.joinpath(*rel))
    (tmp / "config" / "gates").mkdir(parents=True, exist_ok=True)
    (tmp / "config" / "gates" / "join_committed_builds.csv").write_text(
        "model,technology,year,gw,source_id\n" + committed, encoding="utf-8")
    with open(tmp / "capacity_use.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["country", "model", "scenario", "case", "technology", "cost_group", "year", "total_capacity",
                    "new_capacity", "activity_pj", "capital_cost", "min_capacity_investment"])
        for t, y, cap, new, act, cc, mi in use_rows:
            w.writerow(["X", "XM", "BAU", "", t, "other", y, cap, new, act, cc, mi])
    from clewise.gates.results import capacity_bought_without_use
    return list(capacity_bought_without_use(tmp, tmp / "results_summary.csv", ctx(point="results", root=tmp)))


def test_X13_capacity_bought_without_use():
    """X13: a technology bought beside idle capacity (capacity grows, output flat) gives a FAIL row, and so does one
    with no capacity the year before; a replacement of capacity that leaves (total capacity flat while output keeps
    pace) gives none; a build the inputs commit (required investment, or a row of the join committed builds table)
    gives none; a build below join_capital_min_musd gives none. Only years after history_end_year up to
    scenario_start_year are read."""
    from clewise.gates import config as GC
    a = int(float(GC.controller(HERE, "history_end_year")))
    s = int(float(GC.controller(HERE, "scenario_start_year")))
    use = [("TIDLE", a, 1.0, 0.0, 0.5, 100, 0), ("TIDLE", a + 1, 3.0, 2.0, 0.5, 100, 0),
           ("TNEW", a, 0.0, 0.0, 0.0, 60, 0), ("TNEW", a + 1, 300.0, 300.0, 39.0, 60, 0),
           ("TREPL", a, 1.0, 0.0, 2.0, 1000, 0), ("TREPL", a + 1, 1.0, 0.5, 2.0, 1000, 0),
           ("TREQ", a, 1.0, 0.0, 1.0, 1000, 0), ("TREQ", a + 1, 3.0, 2.0, 1.0, 1000, 2.0),
           ("TCOM", a, 1.0, 0.0, 1.0, 1000, 0), ("TCOM", a + 1, 2.0, 1.0, 1.0, 1000, 0),
           ("TSMALL", a, 1.0, 0.0, 1.0, 10, 0), ("TSMALL", a + 1, 3.0, 2.0, 1.0, 10, 0),
           ("TLATE", s, 1.0, 0.0, 1.0, 1000, 0), ("TLATE", s + 1, 3.0, 2.0, 1.0, 1000, 0)]
    with tempfile.TemporaryDirectory() as tmp:
        rows = x13_rows(Path(tmp), use, committed=f"XM,TCOM,{a + 1},1.0,SRC\n")
    assert [(r["class"], r["technology"], r["year"]) for r in rows] == \
        [("FAIL", "TIDLE", str(a + 1)), ("FAIL", "TNEW", str(a + 1))], rows  # X13 is a FAIL (decision L)
    assert "capital 200.0 M US$" in rows[0]["values"] and "ratio n/a" in rows[1]["values"], rows


TESTS =[v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]

if __name__ == "__main__":
    failed = 0
    for t in TESTS:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as exc:  # report every test, then fail
            failed += 1
            print(f"FAIL {t.__name__}: {exc!r}"[:600])
    sys.exit(1 if failed else 0)
