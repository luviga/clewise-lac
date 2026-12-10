"""
Stage 3 Apply — Patch .txt data files with Stage 2 lower/upper limits.

For each (country, scenario):
  1. Copy  Executables/{scenario}_0/  →  Executables/{scenario}_FINAL_0/
  2. Rename internal .txt:  {scenario}_0.txt  →  {scenario}_FINAL_0.txt
  3. Patch TotalTechnologyAnnualActivityLowerLimit  (PP-prefix techs, years ≥ 2025)
  4. Patch TotalTechnologyAnnualActivityUpperLimit  (PP-prefix techs, years ≥ 2025)
  5. Insert ReserveMargin = 1.15 block  (if not already present)
  6. Never touch originals, non-PP techs, or years ≤ 2024.
  7. Rule K (LAC_RUN_FIX4, normal_hydrology.fossil_capacity_factor_floor): the CapacityFactor of the fossil plants under
     the rule, every year after anchor_year, takes the value after the rule (the same values in every scenario).

Usage (Windows Anaconda cmd):
    py stage3_apply.py --root C:/path/to/MODELS_LAC_4
    py stage3_apply.py --root C:/path/to/MODELS_LAC_4 --dry-run
    py stage3_apply.py --root C:/path/to/MODELS_LAC_4 --countries CostaRica Jamaica
    py stage3_apply.py --root . --clean
    py stage3_apply.py --root . --hold-base-builds   (after the BAU FINAL files are solved, before NDC and LTS)

Rule 8 of stage4_apply.py, hold_base (decision F1 of 7 December 2026): with --hold-base-builds, the FINAL file of every
scenario other than the base keeps the solved new capacity of the base FINAL run through scenario_start_year (maximum
and minimum investment of every technology); the solved BAU FINAL output must be on disk.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT
import scenario_rules as SR

# =====================================================================
# CONFIGURATION (values and names from the tables read by lac_tables.py)
# =====================================================================

SCENARIOS = LT.scenarios()
PP_PREFIXES = tuple(LT.techs("power_plant_prefix"))
FIRST_PATCH_YEAR = LT.controller("first_patch_year", "3")
RESERVE_MARGIN = LT.controller("reserve_margin", "3")
UPPER_UNCAPPED = LT.controller("upper_limit_sentinel", "3")  # controller sentinel for "no cap"
LOWER_TO_UPPER_FACTOR = LT.controller("lower_to_upper_factor", "3")
# LAC_RUN_FIX2 step 5 (check X9): a plant whose output costs nothing in the year (no VariableCost above 0, no input
# fuel) gets upper = lower x this smaller factor: the solver is indifferent to its output and may otherwise run it to
# its upper limit and leave the electricity unused
FREE_UPPER_FACTOR = LT.controller("free_output_upper_factor", "3")  # tight cap = lower * factor when controller says uncapped but lower > 0
# Scenarios with an energy emission cap (inputs/scenarios/scenario_values.csv, lever
# energy_emission_reduction_vs_bau): from cap_start_year their power plant share pins are released (upper limits
# open, except the locked plants of Stage 1: biomass, biogas, bagasse, geothermal); frozen output and committed builds
# keep their lower limits (Stage 2 sheet FLOOR_LOWER)
CAP_LEVER = "energy_emission_reduction_vs_bau"
CAP_START_YEAR = LT.controller("cap_start_year", "3")
CAP_SCENARIOS = {(r["country"], r["scenario"]) for r in LT._value_rows() if r["lever"] == CAP_LEVER}

COUNTRY_CONFIG = LT.country_table("model_dir")


def hold_base_builds(root, countries, scenarios):
    """Rule 8 of stage4_apply.py on the FINAL files (decision F1 of 7 December 2026): every scenario other than the
    base keeps the solved new capacity of the base FINAL run through scenario_start_year. Returns the exit code (1 when
    a solved base output is missing)."""
    import stage4_apply as S4
    base = LT.scenario("base")
    bad = 0
    for country in countries:
        cfg = COUNTRY_CONFIG.get(country)
        if cfg is None:
            continue
        exe = root / LT.folder_rel("areas") / country / cfg["model_dir"] / "Executables"
        out = exe / f"{base}_FINAL_0" / f"{base}_FINAL_0_output.txt"
        if not out.exists():
            print(f"[ERROR] {country}: no solved {base} FINAL output; solve {base} FINAL first")
            bad += 1
            continue
        newcap = S4.base_new_capacity(out)
        for scenario in scenarios:
            if scenario == base:
                continue
            f = exe / f"{scenario}_FINAL_0" / f"{scenario}_FINAL_0.txt"
            if not f.exists():
                print(f"[SKIP] {country}/{scenario}: no FINAL file")
                continue
            df = S4.DataFile(f)
            rows = S4.hold_base(df, newcap, root=root)
            df.write(f)
            ch = sum(1 for p, k, v, n in rows if v is None or abs(n - v) > 1e-12)
            print(f"{country}/{scenario}: rule 8, {len(rows)} build limit cells up to the start year from the solved "
                  f"{base} FINAL output, {ch} changed")
    return 1 if bad else 0


def free_output_plants(content):
    """{(tech, year)} of the technologies whose output costs nothing in the year: no VariableCost above 0 in any mode
    and no InputActivityRatio above 0 (the block defaults counted). Read from the data file text."""
    bl = SR.blocks(content)
    costly = set()
    for par in ("VariableCost", "InputActivityRatio"):
        if par not in bl:
            continue
        start, end, default = bl[par]
        if default > 0:
            return None  # every technology carries a cost or an input by default
        for sl, years, rows in SR.parse_block(content[start:end]):
            tech = sl.strip("[]:").split(",")[1] if sl else None
            for key, vals in rows.items():
                t = tech or key
                for y, v in zip(years, vals):
                    if float(v) > 0:
                        costly.add((t, y))
    return costly


def capacity_target_techs(country, scenario):
    """Power plants that carry a published capacity target in the scenario (technology_types.csv group
    capacity_target_plant, value = the lever of inputs/scenarios/scenario_values.csv that holds the target). They are
    not orphans of the controller in that scenario: their compiled activity limits stay, so the capacity the target
    builds can run."""
    return {t for t, lever in LT.tech_map("capacity_target_plant", country).items()
            if scenario in LT.scenario_values(lever, country)}


def keeps_locked_upper(country):
    """Decision (b): in a released scenario the locked plants (biomass, biogas, bagasse, geothermal) keep their
    controller upper limit after cap_start_year when the country's stage_controller.csv row says yes."""
    return str(LT.controller("locked_upper_after_release", "3", country)).strip().lower() == "yes"


def build_rate_limits(country):
    """Decision (i): {technology: GW} of config/scenarios/rules/build_rate_limits.csv, the largest single-year
    capacity addition of the technology's group in the regulator record (MW / capacity_mw_per_gw); written as
    TotalAnnualMaxCapacityInvestment of every technology of the group from cap_start_year in a released scenario."""
    import csv as _csv
    out = {}
    f = LT.ROOT / "config" / "scenarios" / "rules" / "build_rate_limits.csv"
    if not f.exists():
        return out
    with open(f, encoding="utf-8", newline="") as fh:
        for r in _csv.DictReader(fh):
            if r["country"] != country or not str(r["largest_addition_mw"]).strip():
                continue
            gw = float(r["largest_addition_mw"]) / LT.controller("capacity_mw_per_gw", "1")
            for t in str(r["technologies"]).split("|"):
                if t.strip():
                    out[t.strip()] = gw
    return out

CONTROLLER_LOWER_SHEET = "CURRENT_LOWER"
CONTROLLER_UPPER_SHEET = "CURRENT_UPPER"
CONTROLLER_TECHMAP_SHEET = "TECH_MAP"


def is_pp_tech(name):
    return str(name).strip().upper().startswith(PP_PREFIXES)


# Locked plants: the non-hydro renewables other than solar and wind (biomass, biogas, bagasse, geothermal), which
# Stage 1 holds at their BAU share. Their upper limit stays at the controller value in the released years of an
# energy emission cap scenario.
LOCKED_RENEWABLE_TOKENS = tuple(LT.techs("renewable_token"))
LOCKED_EXCLUDED_TOKENS = tuple(LT.techs("solar_wind_token")) + tuple(LT.techs("hydro_token"))


def is_locked_tech(name):
    t = str(name).strip().upper()
    return any(k in t for k in LOCKED_RENEWABLE_TOKENS) and not any(k in t for k in LOCKED_EXCLUDED_TOKENS)


# Variable renewable tech identifiers — these do NOT provide firm reserve capacity
VARIABLE_RE_KEYS = ("SPV", "PVD", "PVT", "PVS", "WND", "WNO")


def is_variable_re(name):
    """Return True if tech is variable renewable (solar/wind) — no RM credit."""
    t = str(name).strip().upper()
    return any(k in t for k in VARIABLE_RE_KEYS)


# =====================================================================
# CONTROLLER LOADER
# =====================================================================

def load_controller(xlsx_path):
    """Return (lower_df, upper_df, fossil_techs_set)."""
    lower = pd.read_excel(xlsx_path, sheet_name=CONTROLLER_LOWER_SHEET)
    upper = pd.read_excel(xlsx_path, sheet_name=CONTROLLER_UPPER_SHEET)
    tech_map = pd.read_excel(xlsx_path, sheet_name=CONTROLLER_TECHMAP_SHEET)
    fossil_techs = set(tech_map[tech_map["Group"] == "FOSSIL"]["Tech"])
    return lower, upper, fossil_techs


def load_floor(xlsx_path):
    """{(country, scenario): {tech: {year: PJ}}} of the Stage 2 sheet FLOOR_LOWER (empty when absent)."""
    try:
        df = pd.read_excel(xlsx_path, sheet_name="FLOOR_LOWER")
    except ValueError:
        return {}
    yr_cols = [c for c in df.columns if isinstance(c, (int, float))]
    out = {}
    for _, row in df.iterrows():
        out.setdefault((row["Country"], row["Scenario"]), {})[row["Tech"]] = {int(y): float(row[y]) for y in yr_cols}
    return out


def controller_slice(df, country, scenario):
    """Return dict  {tech: {year_int: value, ...}}  for a (country, scenario).
    LTS equals NDC through lts_equals_ndc_until (stage controller, rule of 30 November 2026): for the LTS scenario
    the values of those years are the NDC values of the same technology (the controller rows of the two scenarios
    rest on separate Stage 0 solves and differ before that year)."""
    sub = df[(df["Country"] == country) & (df["Scenario"] == scenario)]
    yr_cols = [c for c in sub.columns if isinstance(c, (int, float))]
    out = {}
    for _, row in sub.iterrows():
        tech = row["Tech"]
        out[tech] = {int(y): float(row[y]) for y in yr_cols}
    if scenario == LT.scenario("lts"):
        until = int(LT.controller("lts_equals_ndc_until", "1"))
        ndc = controller_slice(df, country, LT.scenario("ndc"))
        for tech, vals in out.items():
            for y in vals:
                if y <= until and y in ndc.get(tech, {}):
                    vals[y] = ndc[tech][y]
    return out


def capacity_factor_floor(root, country, cfg, lower_df):
    """Rule K (LAC_RUN_FIX4): {(tech, time slice, year): CapacityFactor after the rule} of
    normal_hydrology.fossil_capacity_factor_floor for the plants of the base scenario in the controller, from the
    B1_Output_Params folder of the base scenario and the Stage 0 output of the run; {} when the rule is off."""
    import normal_hydrology as NHY
    base = LT.scenario("base")
    techs = sorted(controller_slice(lower_df, country, base))
    b1 = root / LT.folder_rel("areas") / country / cfg["model_dir"] / "B1_Output_Params" / base
    return NHY.fossil_capacity_factor_floor(country, b1, techs, root / LT.folder_rel("stage0_output"))


def write_capacity_factor_floor(path, floor):
    """Sets the CapacityFactor cells of a written data file to the values of floor ({(tech, time slice, year): value})
    where they differ. Returns the number of cells changed."""
    import stage4_apply as S4
    if not floor:
        return 0
    df = S4.DataFile(path)
    cells = df.cells("CapacityFactor")
    n = 0
    for (t, sl, y), v in sorted(floor.items()):
        key = (df.region, t, sl, str(y))
        if key in cells and abs(cells[key][2] - v) > 1e-12:
            df.set("CapacityFactor", key, v, cells)
            n += 1
    if n:
        df.write(path)
    return n


def start_year_rule(content, base_txt, model_dir, scenario):
    """Start year (decision D1 of 6 December 2026): every value of a year up to scenario_start_year (stage controller)
    of a scenario other than the base takes the value of the base FINAL file, except the keys of
    config/scenarios/rules/start_year_exceptions.csv (scenario_rules.apply_history). Returns (content, log rows)."""
    with open(base_txt, "r", encoding="utf-8", errors="replace", newline="") as f:
        base = f.read().replace("\r\n", "\n")
    exc = LT.start_year_exceptions(LT.model_of_folder(model_dir))
    keep = lambda par, toks, y: any(  # noqa: E731
        r["scenario"] == scenario and r["parameter"] == par and int(r["first_year"]) <= y <= int(r["last_year"])
        and all(not r[c] or r[c] in toks for c in ("technology", "fuel", "emission")) for r in exc)
    return SR.apply_history(content, base, int(LT.controller("scenario_start_year")), keep=keep)


# =====================================================================
# TXT PARSER / PATCHER
# =====================================================================

def parse_block_bounds(content, param_name):
    """Find start/end offsets of a `param ... ;` block. Returns (start, end) or None."""
    pat = rf"param\s+{re.escape(param_name)}\s+default\s+[\d.\-]+\s*:"
    m = re.search(pat, content)
    if not m:
        return None
    start = m.start()
    semi = content.find("\n;\n", start)
    if semi == -1:
        semi = content.find("\n;", start)
    if semi == -1:
        return None
    end = semi + 2  # include the ; and trailing newline
    return start, end


def parse_year_header(line):
    """Parse a line like '2021 2022 ... 2050 :=' → list of int years."""
    parts = line.replace(":=", "").strip().split()
    years = []
    for p in parts:
        try:
            y = int(p)
            if LT.controller("year_header_min") <= y <= LT.controller("year_header_max", "3"):
                years.append(y)
        except ValueError:
            continue
    return years


def parse_region_code(content):
    """Extract region code from 'set REGION := XX ;'."""
    m = re.search(r"set REGION\s*:=\s*(\S+)\s*;", content)
    return m.group(1) if m else None


def format_val(v):
    """Format a float for .txt output: 4 decimals, strip trailing zeros."""
    if v == int(v) and abs(v) < 1e12:
        return str(int(v))
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s


def patch_block(content, param_name, ctrl_dict, first_patch_year, log,
                default_val=0.0, uncap_sentinel=None,
                paired_lower=None, lower_to_upper_factor=None):
    """
    Patch a single param block in the .txt content.

    ctrl_dict: {tech: {year: value}} from controller.
    default_val: the 'default X' in the param declaration (0 for lower, 99999 for upper).
    uncap_sentinel: if set, controller values >= this are treated as "use default".
    paired_lower: when patching upper, pass the lower dict here. For techs/years where
                  controller upper >= uncap_sentinel but lower > 0, upper is computed
                  as lower * lower_to_upper_factor (tight cap). For zero lowers, leaves
                  uncapped.
    lower_to_upper_factor: multiplier for tight cap computation (e.g., 1.05).

    Returns new content string and number of values changed.
    """

    def effective_upper(tech, year, ctrl_v):
        """Compute the actual upper value to write, given pairing rule."""
        # If we're patching upper and controller says uncapped, check paired lower
        if paired_lower is not None and uncap_sentinel is not None and ctrl_v >= uncap_sentinel:
            lower_v = paired_lower.get(tech, {}).get(year, 0.0)
            if lower_v > LT.controller("change_tolerance"):
                return lower_v * lower_to_upper_factor, True  # tight cap
            return None, False  # leave uncapped (no row needed)
        if uncap_sentinel is not None and ctrl_v >= uncap_sentinel:
            return None, False
        return ctrl_v, True
    bounds = parse_block_bounds(content, param_name)
    if bounds is None:
        log.append(f"  [WARN] '{param_name}' block not found")
        return content, 0

    start, end = bounds
    block = content[start:end]
    lines = block.split("\n")

    new_lines = []
    year_header = None
    in_data = False
    changes = 0
    seen_techs = set()

    for line in lines:
        stripped = line.rstrip()
        bare = stripped.strip()

        # Year header line (contains := but not param declaration)
        if ":=" in bare and not bare.startswith("param"):
            years = parse_year_header(bare)
            if years and years[0] >= LT.controller("year_header_min"):
                year_header = years
                in_data = True
            new_lines.append(stripped)
            continue

        # Region header [XX,*,*]:
        if bare.startswith("[") and bare.endswith(":"):
            in_data = False
            new_lines.append(stripped)
            continue

        # Semicolon terminator
        if bare == ";":
            # Before closing, add any controller techs not yet seen
            if year_header:
                for tech, yr_vals in sorted(ctrl_dict.items()):
                    if tech in seen_techs:
                        continue
                    if not is_pp_tech(tech):
                        continue
                    # Check if this tech has any non-default values in patch range
                    needs_row = False
                    for y in year_header:
                        if y >= first_patch_year and y in yr_vals:
                            ctrl_v = yr_vals[y]
                            if paired_lower is not None:
                                eff, has_cap = effective_upper(tech, y, ctrl_v)
                                if has_cap and abs(eff - default_val) > LT.controller("change_tolerance"):
                                    needs_row = True
                                    break
                            else:
                                if uncap_sentinel and ctrl_v >= uncap_sentinel:
                                    continue
                                if abs(ctrl_v - default_val) > LT.controller("change_tolerance"):
                                    needs_row = True
                                    break
                    if not needs_row:
                        continue
                    # Build new row: default_val for years < first_patch_year,
                    # effective values for years >= first_patch_year
                    vals = []
                    for y in year_header:
                        if y < first_patch_year:
                            vals.append(format_val(default_val))
                        elif y in yr_vals:
                            ctrl_v = yr_vals[y]
                            if paired_lower is not None:
                                eff, has_cap = effective_upper(tech, y, ctrl_v)
                                if has_cap:
                                    vals.append(format_val(eff))
                                    changes += 1
                                else:
                                    vals.append(format_val(default_val))
                            elif uncap_sentinel and ctrl_v >= uncap_sentinel:
                                vals.append(format_val(default_val))
                            else:
                                vals.append(format_val(ctrl_v))
                                changes += 1
                        else:
                            vals.append(format_val(default_val))
                    new_line = tech + " " + " ".join(vals) + " "
                    new_lines.append(new_line)
                    seen_techs.add(tech)
                    log.append(f"    + Added {tech} to {param_name}")
            new_lines.append(stripped)
            continue

        # Data row: TECHNAME val val val ...
        if in_data and year_header and bare and not bare.startswith(";"):
            parts = bare.split()
            if len(parts) >= 2:
                tech_name = parts[0]
                values = parts[1:]

                if is_pp_tech(tech_name) and tech_name in ctrl_dict and len(values) == len(year_header):
                    seen_techs.add(tech_name)
                    yr_vals = ctrl_dict[tech_name]
                    new_values = list(values)
                    for i, y in enumerate(year_header):
                        if y >= first_patch_year and y in yr_vals:
                            ctrl_v = yr_vals[y]
                            if paired_lower is not None:
                                eff, has_cap = effective_upper(tech_name, y, ctrl_v)
                                new_v = eff if has_cap else LT.controller("uncapped_value", "3")
                            elif uncap_sentinel and ctrl_v >= uncap_sentinel:
                                new_v = LT.controller("uncapped_value", "3")
                            else:
                                new_v = ctrl_v
                            try:
                                old_v = float(values[i])
                            except ValueError:
                                continue
                            if abs(new_v - old_v) > LT.controller("change_tolerance"):
                                new_values[i] = format_val(new_v)
                                changes += 1
                    new_line = tech_name + " " + " ".join(new_values) + " "
                    new_lines.append(new_line)
                    continue

        new_lines.append(stripped)

    new_block = "\n".join(new_lines)
    new_content = content[:start] + new_block + content[end:]
    return new_content, changes


def parse_output_activity_ratio(content):
    """
    Parse OutputActivityRatio block to find which technologies produce which fuels.
    Returns dict {tech: set(fuels)}.
    Format expected:  [REGION,TECH,FUEL,*,*]:
    """
    m = re.search(r"param\s+OutputActivityRatio\s+default\s+[\d.\-]+\s*:", content)
    if not m:
        return {}
    start = m.start()
    semi = content.find("\n;\n", start)
    if semi == -1:
        semi = content.find("\n;", start)
    if semi == -1:
        return {}
    block = content[start:semi]

    tech_fuel = {}
    for line in block.split("\n"):
        s = line.strip()
        bm = re.match(r"\[(\w+),(\w+),(\w+),\*,\*\]:", s)
        if bm:
            region, tech, fuel = bm.group(1), bm.group(2), bm.group(3)
            tech_fuel.setdefault(tech, set()).add(fuel)
    return tech_fuel


def find_generation_fuel_and_techs(content):
    """
    Identify the E1-level electricity fuel and the PP/PWR generators producing it.
    Returns (fuel_name, sorted_list_of_techs) or (None, []) if not found.
    """
    tech_fuel = parse_output_activity_ratio(content)
    # Find candidate E1 generation fuels: start with 'E1' and contain 'ELE'
    candidate_fuels = set()
    for fuels in tech_fuel.values():
        for f in fuels:
            up = f.upper()
            if up.startswith("E1") and LT.fuel("electricity_fuel_token") in up:
                candidate_fuels.add(f)
    if not candidate_fuels:
        return None, []
    # Pick the fuel with the most PP/PWR producers
    best_fuel, best_techs = None, []
    for f in candidate_fuels:
        techs = sorted(t for t, fs in tech_fuel.items()
                       if f in fs and is_pp_tech(t))
        if len(techs) > len(best_techs):
            best_fuel, best_techs = f, techs
    return best_fuel, best_techs


def populate_tag_block(content, param_name, region, years, tags_dict, log,
                       index_kind):
    """
    Populate an empty `param X default 0 := ;` block for a tag-style parameter.

    tags_dict: {entity_name: value}  -- entity is a fuel (for TagFuel) or tech (for TagTechnology).
    index_kind: "fuel" or "technology" -- only used for log messages.

    Block format produced:
        param X default 0 :=
        [REGION,*,*]:
        <year-headers> :=
        ENT1 v v v ...
        ENT2 v v v ...
        ;
    """
    if not tags_dict:
        log.append(f"  [WARN] No entries for {param_name} — left empty")
        return content

    yr_str = " ".join(str(y) for y in years)
    rows = []
    for ent, val in sorted(tags_dict.items()):
        val_str = " ".join(format_val(val) for _ in years)
        rows.append(f"{ent} {val_str} ")
    rows_str = "\n".join(rows)

    new_block = (
        f"param {param_name} default 0 :=\n"
        f"[{region},*,*]:\n"
        f"{yr_str} :=\n"
        f"{rows_str}\n"
        f";"
    )

    empty_pat = rf"param\s+{re.escape(param_name)}\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\s*;"
    m = re.search(empty_pat, content)
    if m:
        content = content[:m.start()] + new_block + content[m.end():]
        log.append(f"  Populated {param_name}: {len(tags_dict)} {index_kind}(s) tagged")
        return content

    pop_pat = rf"param\s+{re.escape(param_name)}\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\["
    if re.search(pop_pat, content):
        log.append(f"  {param_name} already populated — skipped")
        return content

    end_pos = content.rfind("end;")
    if end_pos == -1:
        content += "\n" + new_block + "\n\nend;\n"
    else:
        content = content[:end_pos] + new_block + "\n\n" + content[end_pos:]
    log.append(f"  Inserted {param_name}: {len(tags_dict)} {index_kind}(s) tagged")
    return content


def find_all_pp_techs_in_txt(content):
    """
    Find ALL PP/PWR-prefix tech names appearing in any param block of the .txt file.
    Scans LowerLimit, UpperLimit, ResidualCapacity, and OutputActivityRatio blocks.
    Returns a sorted list of unique tech names.
    """
    all_techs = set()
    for param in ["TotalTechnologyAnnualActivityLowerLimit",
                  "TotalTechnologyAnnualActivityUpperLimit",
                  "ResidualCapacity",
                  "TotalAnnualMaxCapacity",
                  "OutputActivityRatio"]:
        bounds = parse_block_bounds(content, param)
        if not bounds:
            continue
        start, end = bounds
        block = content[start:end]
        in_data = False
        for line in block.split("\n"):
            s = line.strip()
            if ":=" in s and not s.startswith("param"):
                in_data = True
                continue
            if s.startswith("["):
                # Check bracket headers for tech names: [REGION,TECH,...]
                parts = s.strip("[]():").split(",")
                if len(parts) >= 2 and is_pp_tech(parts[1].strip()):
                    all_techs.add(parts[1].strip())
                continue
            if in_data and s and not s.startswith(";"):
                parts = s.split()
                if parts and is_pp_tech(parts[0]):
                    all_techs.add(parts[0])
    return sorted(all_techs)


def insert_reserve_margin(content, years, region, reserve_margin, log):
    """Populate the ReserveMargin param block with data.

    The block usually already exists as an empty stub:
        param ReserveMargin default 0 :=
        ;
    We replace it with a populated version. If missing entirely, we insert
    before 'end;'.
    """
    yr_val_lines = "\n".join(f"{region} {y} {format_val(reserve_margin)}" for y in years)
    new_block = (
        f"param ReserveMargin default 0 :=\n"
        f"{yr_val_lines}\n"
        f";"
    )

    # Try to find and replace the existing empty block
    empty_pat = r"param\s+ReserveMargin\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\s*;"
    m = re.search(empty_pat, content)
    if m:
        content = content[:m.start()] + new_block + content[m.end():]
        log.append(f"  Populated ReserveMargin = {reserve_margin} (replaced empty block)")
        return content

    # Check if there's already a populated block
    pop_pat = r"param\s+ReserveMargin\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\["
    if re.search(pop_pat, content):
        log.append("  ReserveMargin already populated — skipped")
        return content

    # Not found at all — insert before end;
    end_pos = content.rfind("end;")
    if end_pos == -1:
        log.append("  [WARN] 'end;' not found — appending ReserveMargin at EOF")
        content += "\n" + new_block + "\n\nend;\n"
    else:
        content = content[:end_pos] + new_block + "\n\n" + content[end_pos:]
    log.append(f"  Inserted ReserveMargin = {reserve_margin}")
    return content


# =====================================================================
# MAIN
# =====================================================================

def main():
    parser = argparse.ArgumentParser(description="Stage 3: Patch .txt files with Stage 2 values")
    parser.add_argument("--root", required=True, help="MODELS_LAC_4 root directory")
    parser.add_argument("--controller", default=None,
                        help="Path to controller xlsx (default: the Stage 2 controller of config/execution/paths.csv)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done without writing")
    parser.add_argument("--countries", nargs="*", default=[], help="Subset of countries to process")
    parser.add_argument("--scenarios", nargs="*", default=SCENARIOS, help="Subset of scenarios")
    parser.add_argument("--no-reserve-margin", action="store_true", help="Skip ReserveMargin insertion")
    parser.add_argument("--no-upper-cap", action="store_true",
                        help="Skip UpperLimit patching (leave at default 99999)")
    parser.add_argument("--uncap-pp-maxcap", action="store_true",
                        help="Reset TotalAnnualMaxCapacity for PP techs to 99999")
    parser.add_argument("--reserve-margin", type=float, default=RESERVE_MARGIN)
    parser.add_argument("--clean", action="store_true",
                        help="Remove all existing _FINAL_0 folders before running")
    parser.add_argument("--hold-base-builds", action="store_true",
                        help="only rule 8 (F1): the FINAL files of the scenarios other than the base take the solved "
                             "base new capacity through scenario_start_year (the base FINAL output is read)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"ERROR: root dir not found: {root}")
        sys.exit(1)
    if args.hold_base_builds:
        sys.exit(hold_base_builds(root, args.countries or list(COUNTRY_CONFIG.keys()), args.scenarios))

    ctrl_path = Path(args.controller) if args.controller else root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"
    if not ctrl_path.exists():
        print(f"ERROR: controller not found: {ctrl_path}")
        sys.exit(1)

    countries = args.countries if args.countries else list(COUNTRY_CONFIG.keys())
    scenarios = args.scenarios

    # Clean pass: remove all _FINAL_0 folders first
    if args.clean:
        removed = 0
        for country in countries:
            cfg = COUNTRY_CONFIG.get(country)
            if not cfg:
                continue
            exe_dir = root / LT.folder_rel("areas") / country / cfg["model_dir"] / "Executables"
            if not exe_dir.exists():
                continue
            for scenario in scenarios:
                final_dir = exe_dir / f"{scenario}_FINAL_0"
                if final_dir.exists():
                    shutil.rmtree(final_dir)
                    removed += 1
        print(f"Cleaned {removed} existing _FINAL_0 folders")
        print()

    print(f"Stage 3 Apply")
    print(f"  Root:       {root}")
    print(f"  Controller: {ctrl_path}")
    print(f"  Dry-run:    {args.dry_run}")
    print()

    lower_df, upper_df, fossil_techs = load_controller(ctrl_path)
    floor_all = load_floor(ctrl_path)

    summary = []

    for country in countries:
        cfg = COUNTRY_CONFIG.get(country)
        if cfg is None:
            print(f"[SKIP] Unknown country: {country}")
            continue
        kfloor = capacity_factor_floor(root, country, cfg, lower_df)  # rule K (LAC_RUN_FIX4)

        for scenario in scenarios:
            log = []
            tag = f"{country}/{scenario}"
            log.append(f"--- {tag} ---")

            model_dir = root / LT.folder_rel("areas") / country / cfg["model_dir"]
            src_dir = model_dir / "Executables" / f"{scenario}_0"
            dst_dir = model_dir / "Executables" / f"{scenario}_FINAL_0"

            if not src_dir.exists():
                log.append(f"  [SKIP] Source dir not found: {src_dir}")
                summary.append((tag, "SKIP", 0, 0, log))
                continue

            src_txt = src_dir / f"{scenario}_0.txt"
            if not src_txt.exists():
                log.append(f"  [SKIP] Source .txt not found: {src_txt}")
                summary.append((tag, "SKIP", 0, 0, log))
                continue

            # Step 1: Copy folder
            if dst_dir.exists():
                log.append(f"  [WARN] Destination exists, removing: {dst_dir}")
                if not args.dry_run:
                    shutil.rmtree(dst_dir)

            log.append(f"  Copy {src_dir.name}/ → {dst_dir.name}/")
            if not args.dry_run:
                shutil.copytree(src_dir, dst_dir)

            # Step 2: Rename internal .txt
            dst_txt_old = dst_dir / f"{scenario}_0.txt"
            dst_txt = dst_dir / f"{scenario}_FINAL_0.txt"
            log.append(f"  Rename {dst_txt_old.name} → {dst_txt.name}")
            if not args.dry_run:
                if dst_txt_old.exists():
                    dst_txt_old.rename(dst_txt)

            if args.dry_run:
                summary.append((tag, "DRY-RUN", 0, 0, log))
                continue

            # Read .txt content
            # Read .txt content (preserve line endings)
            with open(dst_txt, "r", encoding="utf-8", errors="replace", newline="") as f:
                content = f.read()
            # Detect line ending style, then normalize to \n for processing
            line_ending = "\r\n" if "\r\n" in content else "\n"
            content = content.replace("\r\n", "\n")

            # Parse region and years from the file
            region = parse_region_code(content)
            if not region:
                log.append("  [ERROR] Could not parse REGION from .txt")
                summary.append((tag, "ERROR", 0, 0, log))
                continue

            # Parse years from LowerLimit block header
            bounds = parse_block_bounds(content, "TotalTechnologyAnnualActivityLowerLimit")
            if bounds:
                block_snippet = content[bounds[0]:bounds[0]+500]
                for bline in block_snippet.split("\n"):
                    if ":=" in bline and not bline.strip().startswith("param"):
                        txt_years = parse_year_header(bline)
                        if txt_years:
                            break
                else:
                    txt_years = list(range(LT.controller("fallback_years_start", "3"), LT.controller("fallback_years_stop", "3")))
            else:
                txt_years = list(range(LT.controller("fallback_years_start", "3"), LT.controller("fallback_years_stop", "3")))

            log.append(f"  Region: {region}, Years: {txt_years[0]}–{txt_years[-1]}")

            # Get controller data for this (country, scenario)
            ctrl_lower = controller_slice(lower_df, country, scenario)
            ctrl_upper = controller_slice(upper_df, country, scenario)
            released = (country, scenario) in CAP_SCENARIOS
            pre_release_lower = {t: dict(v) for t, v in ctrl_lower.items()}
            if released:
                fl = floor_all.get((country, scenario), {})
                for tech, yr_vals in ctrl_lower.items():
                    for y in list(yr_vals):
                        if y >= CAP_START_YEAR:
                            yr_vals[y] = round(fl.get(tech, {}).get(y, 0.0), LT.controller("limit_digits", "2"))
                log.append(f"  Share pins released from {CAP_START_YEAR} (energy emission cap scenario): lower = frozen "
                           f"output and committed builds, upper open (locked plants keep the controller upper)")
            log.append(f"  Controller techs: {len(ctrl_lower)} lower, {len(ctrl_upper)} upper")

            # Step 3: Patch LowerLimit
            content, n_lower = patch_block(
                content, "TotalTechnologyAnnualActivityLowerLimit",
                ctrl_lower, FIRST_PATCH_YEAR, log,
                default_val=0.0, uncap_sentinel=None
            )
            log.append(f"  Patched LowerLimit: {n_lower} values changed")

            # Find orphan PP techs (in model but not in controller) — needed for Steps 3b and 4.
            # Every country and scenario caps them at 0 from 2025.
            all_pp_in_txt = find_all_pp_techs_in_txt(content)
            ctrl_pp_techs = {t for t in ctrl_lower if is_pp_tech(t)}
            cap_target = capacity_target_techs(country, scenario)
            orphan_techs = [t for t in all_pp_in_txt if t not in ctrl_pp_techs and t not in cap_target]
            if cap_target & set(all_pp_in_txt):
                log.append(f"  Capacity-target plants kept out of the orphan rule: {', '.join(sorted(cap_target))}")
            if orphan_techs:
                log.append(f"  Found {len(orphan_techs)} orphan PP techs: {', '.join(orphan_techs)}")

            # Step 3b: Zero out orphan tech lower limits (in case originals had non-zero)
            if orphan_techs:
                orphan_lower = {t: {y: 0.0 for y in txt_years if y >= FIRST_PATCH_YEAR}
                                for t in orphan_techs}
                content, n_orphan_lower = patch_block(
                    content, "TotalTechnologyAnnualActivityLowerLimit",
                    orphan_lower, FIRST_PATCH_YEAR, log,
                    default_val=0.0, uncap_sentinel=None
                )
                if n_orphan_lower:
                    log.append(f"    Zeroed {n_orphan_lower} orphan lower limits")

            # Step 4: Patch UpperLimit
            if args.no_upper_cap:
                # Clear any pre-existing upper limits on PP techs so they don't
                # conflict with our new (potentially higher) lower limits.
                # Set all PP tech uppers to 99999 (uncapped).
                # BUT still zero out orphan techs.
                uncap_dict = {}
                for tech in ctrl_lower:
                    if is_pp_tech(tech):
                        uncap_dict[tech] = {y: LT.controller("uncapped_value", "3") for y in txt_years if y >= FIRST_PATCH_YEAR}
                for tech in orphan_techs:
                    uncap_dict[tech] = {y: 0.0 for y in txt_years if y >= FIRST_PATCH_YEAR}
                if orphan_techs:
                    log.append(f"    Capped {len(orphan_techs)} orphan PP techs to 0: {', '.join(sorted(orphan_techs))}")
                content, n_upper = patch_block(
                    content, "TotalTechnologyAnnualActivityUpperLimit",
                    uncap_dict, FIRST_PATCH_YEAR, log,
                    default_val=LT.controller("uncapped_value", "3"), uncap_sentinel=None
                )
                log.append(f"  UpperLimit: cleared {n_upper} PP tech caps to 99999 (--no-upper-cap)")
            else:
                # Always use lower × factor for upper limits (tight share control).
                # Zero lower → zero upper (prevent unconstrained techs from producing), in every country.
                zero_lower_upper = 0.0
                tight_upper = {}
                costly = free_output_plants(content)
                for tech, yr_vals in ctrl_lower.items():
                    if is_pp_tech(tech):
                        def _upper(y, v):
                            if released and y >= CAP_START_YEAR:
                                if not (is_locked_tech(tech) and keeps_locked_upper(country)):
                                    return LT.controller("uncapped_value", "3")
                                v = pre_release_lower[tech].get(y, 0.0)
                            fac = FREE_UPPER_FACTOR if (costly is not None and (tech, y) not in costly) \
                                else LOWER_TO_UPPER_FACTOR
                            return v * fac if v > LT.controller("change_tolerance") else zero_lower_upper
                        tight_upper[tech] = {y: _upper(y, v) for y, v in yr_vals.items()}

                # Also cap orphan PP techs (in model but not in controller) at zero
                for tech in orphan_techs:
                    tight_upper[tech] = {y: 0.0 for y in txt_years if y >= FIRST_PATCH_YEAR}
                if orphan_techs:
                    log.append(f"    Capped {len(orphan_techs)} orphan PP techs to 0: {', '.join(sorted(orphan_techs))}")

                content, n_upper = patch_block(
                    content, "TotalTechnologyAnnualActivityUpperLimit",
                    tight_upper, FIRST_PATCH_YEAR, log,
                    default_val=LT.controller("uncapped_value", "3"), uncap_sentinel=None
                )
                log.append(f"  Patched UpperLimit: {n_upper} values changed (lower x {LOWER_TO_UPPER_FACTOR}; plants whose "
                           f"output costs nothing: lower x {FREE_UPPER_FACTOR})")

            # Step 4b: Uncap TotalAnnualMaxCapacity for PP techs
            if args.uncap_pp_maxcap:
                uncap_maxcap = {}
                for tech in ctrl_lower:
                    if is_pp_tech(tech):
                        uncap_maxcap[tech] = {y: LT.controller("uncapped_value", "3") for y in txt_years if y >= FIRST_PATCH_YEAR}
                content, n_maxcap = patch_block(
                    content, "TotalAnnualMaxCapacity",
                    uncap_maxcap, FIRST_PATCH_YEAR, log,
                    default_val=LT.controller("uncapped_value", "3"), uncap_sentinel=None
                )
                log.append(f"  MaxCapacity: cleared {n_maxcap} PP tech caps to 99999 (--uncap-pp-maxcap)")

            # Step 4c: build rate limits of the released plants (decision i)
            if released:
                limits = build_rate_limits(country)
                present = set(all_pp_in_txt)
                inv_rows = {t: {y: gw for y in SR.years_of(content) if y >= CAP_START_YEAR}
                            for t, gw in limits.items() if t in present}
                if inv_rows:
                    content, n_inv = SR.set_rows(content, "TotalAnnualMaxCapacityInvestment", inv_rows,
                                                 SR.years_of(content), region)
                    log.append(f"  Build rate limits from {CAP_START_YEAR}: {n_inv} values on {len(inv_rows)} plants "
                               f"(build_rate_limits.csv)")

            # Step 5: ReserveMargin + tags
            if not args.no_reserve_margin:
                # ReserveMargin scalar (flat across years)
                content = insert_reserve_margin(
                    content, txt_years, region, args.reserve_margin, log
                )

                # Identify generation fuel and PP/PWR generators producing it
                gen_fuel, gen_techs = find_generation_fuel_and_techs(content)
                if gen_fuel is None:
                    log.append("  [WARN] Could not identify generation fuel — RM tags left empty")
                else:
                    log.append(f"  Generation fuel: {gen_fuel}; {len(gen_techs)} generators")

                    # ReserveMarginTagFuel: tag the generation fuel with 1
                    content = populate_tag_block(
                        content, "ReserveMarginTagFuel", region, txt_years,
                        {gen_fuel: 1}, log, "fuel"
                    )

                    # ReserveMarginTagTechnology: tag all firm generators with 1
                    # Only solar/wind (variable RE) excluded — hydro, geo, biomass, fossil all firm
                    firm_generators = [t for t in gen_techs if not is_variable_re(t)]
                    variable_generators = [t for t in gen_techs if is_variable_re(t)]
                    log.append(f"  RM tagging: {len(firm_generators)} firm, {len(variable_generators)} variable (excluded: {', '.join(variable_generators) if variable_generators else 'none'})")
                    content = populate_tag_block(
                        content, "ReserveMarginTagTechnology", region, txt_years,
                        {t: 1 for t in firm_generators}, log, "technology"
                    )

            # Start year rule (decision D1): through scenario_start_year this scenario equals the base FINAL file
            if scenario != LT.scenario("base"):
                base_txt = model_dir / "Executables" / f"{LT.scenario('base')}_FINAL_0" / f"{LT.scenario('base')}_FINAL_0.txt"
                if not base_txt.exists():
                    log.append(f"  [ERROR] start year rule: no base FINAL file {base_txt.name}")
                    summary.append((tag, "ERROR", n_lower, n_upper, log))
                    continue
                content, sy_log = start_year_rule(content, base_txt, model_dir, scenario)
                log.append(f"  Start year rule (through {LT.controller('scenario_start_year')}): "
                           f"{sum(r[2] for r in sy_log)} values set to the base FINAL file")

            # Write patched .txt
            # Write patched .txt (restore original line endings)
            if line_ending == "\r\n":
                content = content.replace("\n", "\r\n")
            with open(dst_txt, "w", encoding="utf-8", newline="") as f:
                f.write(content)
            # Rule K (LAC_RUN_FIX4): the capacity factors after the rule, the same values in every scenario
            n_cf = write_capacity_factor_floor(dst_txt, kfloor)
            if kfloor:
                log.append(f"  Rule K: {n_cf} CapacityFactor values set on "
                           f"{', '.join(sorted({k[0] for k in kfloor}))}")
            log.append(f"  Written: {dst_txt}")

            summary.append((tag, "OK", n_lower, n_upper, log))

    # Print summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for tag, status, nl, nu, log in summary:
        for line in log:
            print(line)
        print()

    print("-" * 60)
    print(f"{'Tag':<35} {'Status':<10} {'Lower':<10} {'Upper':<10}")
    print("-" * 60)
    for tag, status, nl, nu, _ in summary:
        print(f"{tag:<35} {status:<10} {nl:<10} {nu:<10}")

    ok_count = sum(1 for _, s, _, _, _ in summary if s == "OK")
    skip_count = sum(1 for _, s, _, _, _ in summary if s in ("SKIP", "DRY-RUN"))
    err_count = sum(1 for _, s, _, _, _ in summary if s == "ERROR")
    print(f"\nTotal: {ok_count} OK, {skip_count} skipped, {err_count} errors")


if __name__ == "__main__":
    main()
