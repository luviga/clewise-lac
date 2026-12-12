"""Tables the suite reads. No value of the system lives in the code: models, scenarios, tolerances, file names and
the history cut-off come from config/gates/*.csv, the model's own configuration or the pipeline's tables."""
from __future__ import annotations

import csv
import re
from functools import lru_cache
from pathlib import Path


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


@lru_cache(maxsize=None)
def _paths():
    """{key: folder} of config/execution/paths.csv of this repository (the folder layout, the same for any root)."""
    f = Path(__file__).resolve().parents[2] / "config" / "execution" / "paths.csv"
    return {r["key"]: r["path"] for r in read_csv(f)}


def folder_rel(key: str) -> str:
    """A folder of config/execution/paths.csv, relative to the root, with forward slashes."""
    return _paths()[key]


def area(root: Path) -> Path:
    """The folder of the country folders under a root: model paths of config/gates/models.csv are relative to it."""
    return Path(root) / folder_rel("areas")


def thresholds(root: Path) -> dict:
    out = {}
    for r in read_csv(root / "config" / "gates" / "thresholds.csv"):
        v = r["value"]
        try:
            out[r["key"]] = float(v)
        except ValueError:
            out[r["key"]] = v
    return out


def models(root: Path):
    return read_csv(root / "config" / "gates" / "models.csv")


# the data file a B1 runner writes and solves for a scenario, relative to the model folder
B1_DATA_FILE = "Executables/{scenario}_0/{scenario}_0.txt"


def script_steps(root: Path):
    """Rows of config/execution/model_scripts.csv: the script steps of the models run by their own scripts."""
    f = Path(root) / "config" / "execution" / "model_scripts.csv"
    return read_csv(f) if f.exists() else []


def data_file(root: Path, m, scenario) -> Path:
    """The data file the compile of model row m writes and solves for a scenario: the one the solving step of its
    script table names for a model run by its own scripts, else the one of the B1 runners."""
    pattern = next((r["data_file"] for r in script_steps(root) if r["model"] == m["model"] and r["data_file"]),
                   B1_DATA_FILE)
    return area(root) / m["path"] / pattern.format(scenario=scenario)


def output_file(data: Path) -> Path:
    """The solver output of a data file, beside it (<data file stem>_output.txt), as the runners and scripts write it."""
    return Path(data).with_name(Path(data).stem + "_output.txt")


def checks(root: Path):
    return read_csv(root / "config" / "gates" / "checks.csv")


def controller(root: Path, key: str):
    """A value of config/scenarios/rules/stage_controller.csv (stage 'all' or any stage), as the pipeline reads it."""
    for r in read_csv(root / "config" / "scenarios" / "rules" / "stage_controller.csv"):
        if r.get("name") == key:
            return r["value"]
    raise KeyError(key)


def catalogue(root: Path):
    return read_csv(root / "config" / "scenarios" / "scenario_catalogue.csv")


def final_folder(root: Path):
    """{scenario: Stage 3 folder name} from the scenario catalogue."""
    return {r["scenario"]: r["stage3_folder"] for r in catalogue(root) if r.get("stage3_folder")}


def _order(stem: str, p: Path):
    m = re.match(r"(\d+)_", p.stem[len(stem) + 1:])
    return int(m.group(1)) if m else 0


def job_files(root: Path, name: str, exclude=None):
    """Every register table of a name (a file name of config/gates/thresholds.csv, such as value_register.csv) in the
    registers folder of config/execution/paths.csv: <name stem>_<n>_<origin>.csv, oldest origin first (n)."""
    stem = Path(name).stem
    files = [p for p in (Path(root) / folder_rel("registers")).glob(f"{stem}_*.csv")
             if exclude is None or exclude not in str(p)]
    return sorted(files, key=lambda p: _order(stem, p))


def results_path(root: Path, name: str) -> Path:
    """A table of the results folder of config/execution/paths.csv (the tables of the last full run)."""
    return Path(root) / folder_rel("results") / name


def latest_job_file(root: Path, name: str, exclude=None):
    f = job_files(root, name, exclude)
    return f[-1] if f else None
