"""Step 1.1: write config/gates/no_limit_values.csv, one row per model, limit parameter and value that a runner or
compiler declares as "no limit".

Sources, all read from tracked files:
  * each model's B1_Default_Param.xlsx, sheet Default_Values (the B1 runner writes these values as the `default` of
    every data file block; the runner line that reads the workbook is named): the declared default of each limit
    parameter. For an upper-type limit (maximum capacity, maximum investment, activity upper limits, emission limit)
    the default is the runner's "no limit" value; for a lower-type limit, residual capacity and the renewable target
    the default 0 means no limit. Every such row has is_default = yes.
  * config/scenarios/rules/stage_controller.csv row uncapped_value (read by stage3_apply.py): the value Stage 3 writes
    for a limit it leaves open (TotalAnnualMaxCapacity of power plants with --uncap-pp-maxcap; activity upper limits
    of released plants), for the models Stage 3 patches. is_default = no.
Only parameters of limit_parameters (config/gates/thresholds.csv) are written.
Usage: python -I build_no_limit_values.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

import openpyxl

ROOT = M.ROOT


def read(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def num_text(v):
    f = float(v)
    return str(int(f)) if f == int(f) else repr(f)


def main():
    thr = {r["key"]: r["value"] for r in read(ROOT / "config" / "gates" / "thresholds.csv")}
    limits = thr["limit_parameters"].split("|")
    models = read(ROOT / "config" / "gates" / "models.csv")
    rows = []
    for m in models:
        wb_path = ROOT / m["path"] / "B1_Default_Param.xlsx"
        runner = ROOT / m["path"] / m["b1_runner"]
        read_line, first_mention = "", ""
        for i, line in enumerate(open(runner, encoding="utf-8", errors="replace"), 1):
            if "B1_Default_Param" in line and not first_mention:
                first_mention = f"{m['b1_runner']} line {i}: {line.strip()}"
            if "read_excel" in line and "B1_Default_Param" in line:
                read_line = f"{m['b1_runner']} line {i}: {line.strip()}"
                break
        read_line = read_line or first_mention
        text = open(runner, encoding="utf-8", errors="replace").read()
        if "params['default_val_params']" in text:
            # the runner writes the defaults of its yaml (config_main_files/MOMF_B1_exp_manager.yaml, one folder up)
            ypath = ROOT / m["path"]
            ypath = (ypath.parent if (ypath.parent / "config_main_files").exists() else ypath) / "config_main_files" \
                / "MOMF_B1_exp_manager.yaml"
            rel = ypath.relative_to(ROOT).as_posix()
            ln = next(i for i, line in enumerate(open(runner, encoding="utf-8", errors="replace"), 1)
                      if "MOMF_B1_exp_manager.yaml" in line and "load_and_process_yaml" in line)
            lines = open(ypath, encoding="utf-8").read().splitlines()
            start = next(i for i, line in enumerate(lines) if line.startswith("default_val_params"))
            for i in range(start + 1, len(lines)):
                s = lines[i].split("#")[0].strip().rstrip(",")
                if s.startswith("}"):
                    break
                if ":" not in s:
                    continue
                k, v = (x.strip() for x in s.split(":", 1))
                if k in limits:
                    rows.append(dict(model=m["model"], parameter=k, value=num_text(v), is_default="yes",
                                     declared_in=f"{rel} line {i + 1} (default_val_params)",
                                     line_text=lines[i].strip(),
                                     read_by=f"{m['b1_runner']} line {ln}: params['default_val_params'] of this yaml"))
            continue
        wb = openpyxl.load_workbook(wb_path, read_only=True, data_only=True)
        ws = wb["Default_Values"]
        for i, r in enumerate(ws.iter_rows(values_only=True), 1):
            if not r or r[0] not in limits or r[1] is None:
                continue
            rows.append(dict(model=m["model"], parameter=r[0], value=num_text(r[1]), is_default="yes",
                             declared_in=f"{m['path']}/B1_Default_Param.xlsx sheet Default_Values row {i}",
                             line_text=f"{r[0]} | {r[1]}", read_by=read_line))
        wb.close()
    ctl = [r for r in read(ROOT / "config" / "scenarios" / "rules" / "stage_controller.csv")]
    k = next(i for i, r in enumerate(ctl) if r["name"] == "uncapped_value")
    row = ctl[k]
    line_no = k + 2
    stage3_lines = []
    for i, line in enumerate(open(ROOT / "stage3_apply.py", encoding="utf-8"), 1):
        if 'controller("uncapped_value"' in line:
            stage3_lines.append((i, line.strip()))
    for m in models:
        if m["stage3"] != "yes":
            continue
        for par, ln in (("TotalAnnualMaxCapacity", next(x for x in stage3_lines if "uncap_maxcap" in x[1])),
                        ("TotalTechnologyAnnualActivityUpperLimit", next(x for x in stage3_lines if "return" in x[1]))):
            rows.append(dict(model=m["model"], parameter=par, value=num_text(row["value"]), is_default="no",
                             declared_in=f"config/scenarios/rules/stage_controller.csv row {line_no} (uncapped_value)",
                             line_text=f"{row['stage']},{row['name']},{row['country']},{row['value']},{row['unit']}",
                             read_by=f"stage3_apply.py line {ln[0]}: {ln[1]}"))
    out = ROOT / "config" / "gates" / "no_limit_values.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["model", "parameter", "value", "is_default", "declared_in", "line_text",
                                           "read_by"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("rows", len(rows), "->", out)


if __name__ == "__main__":
    main()
