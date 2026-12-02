"""Tests for stage4_apply.py (LAC_STAGE4_INPUTS) on tiny synthetic data files and a synthetic GLPK output; no model
of the repository is read or solved.

Run:  py -I test_stage4.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lac_tables as LT  # noqa: E402
import stage4_apply as S4  # noqa: E402

DATA = """set REGION := HON ;
set YEAR := 2023 2024 2025 2026 ;
set TECHNOLOGY := PPHDAM PPPVT DIST_DSL ;
set TIMESLICE := S1 S2 ;
set EMISSION := CO2e_sources ;
set MODE_OF_OPERATION := 1 ;
param AnnualEmissionLimit default 99999 :=
;
param CapacityFactor default 1 :=
[HON,PPPVT,*,*]:
2023 2024 2025 2026 :=
S1 0.2 0.2 0.2 0.2
S2 0.3 0.3 0.3 0.3
;
param TotalTechnologyAnnualActivityLowerLimit default 0 :=
[HON,*,*]:
2023 2024 2025 2026 :=
PPPVT 1 1 2 3
;
param VariableCost default 0 :=
[HON,DIST_DSL,*,*]:
2023 2024 2025 2026 :=
1 10 10 11 12
;
end;
"""

GLPK = """Problem:    osemosys
Status:     OPTIMAL
Objective:  cost = 100 (MINimum)

   No. Column name  St   Activity     Lower bound   Upper bound    Marginal
------ ------------ -- ------------- ------------- ------------- -------------
     1 AnnualEmissions[HON,CO2e_sources,2024]
                    B            4.5             0
     2 AnnualEmissions[HON,CO2e_sources,2025]
                    B            5.25            0
     3 AnnualEmissions[HON,CO2e_sources,2026]
                    B            4.75            0
     4 AnnualEmissions[HON,CO2_other,2026]
                    B            9               0

Karush-Kuhn-Tucker optimality conditions:
"""


def _file(tmp, text=DATA, name="d.txt"):
    p = Path(tmp) / name
    p.write_text(text, encoding="utf-8")
    return p


def test_datafile_cells_and_set():
    with tempfile.TemporaryDirectory() as tmp:
        df = S4.DataFile(_file(tmp))
        c = df.cells("CapacityFactor")
        assert c[("HON", "PPPVT", "S2", "2025")][2] == 0.3
        df.set("CapacityFactor", ("HON", "PPPVT", "S2", "2025"), 0.15)
        df.set("CapacityFactor", ("HON", "PPHDAM", "S1", "2026"), 0.5)  # new slice
        df.set("TotalTechnologyAnnualActivityLowerLimit", ("HON", "PPHDAM", "2025"), 4)  # new row
        df.write(Path(tmp) / "out.txt")
        d2 = S4.DataFile(Path(tmp) / "out.txt")
        c2 = d2.cells("CapacityFactor")
        assert c2[("HON", "PPPVT", "S2", "2025")][2] == 0.15 and c2[("HON", "PPHDAM", "S1", "2026")][2] == 0.5
        assert c2[("HON", "PPHDAM", "S1", "2023")][2] == 1.0  # other columns take the block default
        low = d2.cells("TotalTechnologyAnnualActivityLowerLimit")
        assert low[("HON", "PPHDAM", "2025")][2] == 4 and low[("HON", "PPPVT", "2026")][2] == 3


def test_ltsopt_limits_from_synthetic_glpk_output():
    """The LTS-OPT rule writes the solved LTS emissions of each energy_cap label in every year after history_end_year
    and nothing in history years; other labels of the output are ignored."""
    assert LT.emissions("energy_cap", "Honduras") == ["CO2e_sources"]
    with tempfile.TemporaryDirectory() as tmp:
        f = _file(tmp)
        df = S4.DataFile(f)
        n = S4.write_ltsopt_placeholders(df, "Honduras")
        df.write(f)
        assert n == 2 and any(ln.startswith("# LTSOPT") for ln in S4.DataFile(f).lines)
        out = _file(tmp, GLPK, "lts.out")
        w = S4.write_ltsopt_limits(f, out, "Honduras")
        lim = S4.DataFile(f).cells("AnnualEmissionLimit")
    assert w == {("CO2e_sources", 2025): 5.25, ("CO2e_sources", 2026): 4.75}, w
    assert lim[("HON", "CO2e_sources", "2025")][2] == 5.25 and lim[("HON", "CO2e_sources", "2024")][2] == 99999


def test_classify_first_match():
    import re
    rows = [dict(model="M", parameter="TotalTechnologyAnnualActivityLowerLimit", technology_pattern="PP.*",
                 **{"class": "pin"}, basis="controller", release_to="floor_lower", _rx=re.compile("PP.*")),
            dict(model="all", parameter="all", technology_pattern=".*", **{"class": "physical"}, basis="kept",
                 release_to="", _rx=re.compile(".*"))]
    assert S4.classify(rows, "M", "TotalTechnologyAnnualActivityLowerLimit", "PPPVT")["class"] == "pin"
    assert S4.classify(rows, "M", "TotalAnnualMaxCapacity", "PPPVT")["class"] == "physical"
    assert S4.classify(rows, "X", "TotalTechnologyAnnualActivityLowerLimit", "PPPVT")["class"] == "physical"


def test_dry_hydro_only_hydro_after_history():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "dry_hydro_factors.csv").write_text(
            "country,factor\nHonduras,0.5\n", encoding="utf-8")
        df = S4.DataFile(_file(tmp))
        n, hyd, no_row, f = S4.apply_dry_hydro(t, {"country": "Honduras"}, df)
        c = df.cells("CapacityFactor")
    assert hyd == ["PPHDAM"] and no_row == ["PPHDAM"] and f == 0.5 and n == 4
    assert c[("HON", "PPHDAM", "S1", "2025")][2] == 0.5 and c[("HON", "PPHDAM", "S1", "2024")][2] == 1.0
    assert c[("HON", "PPPVT", "S1", "2026")][2] == 0.2  # not hydro: unchanged


def test_fuel_case_replaces_listed_cells():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "inputs" / "scenarios").mkdir(parents=True)
        (t / "inputs" / "scenarios" / "fuel_prices_cases.csv").write_text(
            "country,model,technology,parameter,mode,year,case,value\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2024,fuel_high,10\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2025,fuel_high,13\n"
            "Honduras,M,DIST_DSL,VariableCost,1,2026,fuel_high,14\n", encoding="utf-8")
        df = S4.DataFile(_file(tmp))
        n, missing = S4.apply_fuel(t, {"model": "M", "country": "Honduras"}, df, "fuel_high", "BAU")
        c = df.cells("VariableCost")
    assert n == 2 and not missing
    assert [c[("HON", "DIST_DSL", "1", y)][2] for y in ("2023", "2024", "2025", "2026")] == [10, 10, 13, 14]


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]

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
