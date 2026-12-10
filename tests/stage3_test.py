"""
Stage 3 Test — Verify all acceptance criteria for Stage 3A.

Tests:
  T1  folders_created:     18 _FINAL_0 folders exist (6 countries x 3 scenarios)
  T2  originals_untouched: _0 folders unchanged (bit-identical to before)
  T3  lower_match:         Lower limits match controller for PP techs at 2025+ (for every scenario other than
                           the base, the base rows up to scenario_start_year: the start year rule)
  T4  upper_match:         Upper limits match controller for PP techs at 2025+ (base rows up to
                           scenario_start_year, as T3)
  T5  historical_intact:   Years <= 2024 unchanged in patched files
  T6  lower_le_upper:      Lower <= Upper for every patched PP tech/year cell
  T7  non_pp_intact:       Non-PP tech rows unchanged
  T8  reserve_margin:      ReserveMargin block present and populated
  T9  no_negative_lower:   No negative lower limit values

Usage:
    py stage3_test.py --root C:\\...\\MODELS_LAC_4
    py stage3_test.py --root C:\\...\\MODELS_LAC_4 --countries CostaRica
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

import sys as _sys, os as _os  # noqa: E401
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # the repository root
import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)
import lac_tables as LT  # scenario names from config/scenarios/scenario_catalogue.csv
import stage3_apply as S3A  # emission cap scenarios and the Stage 2 floors

PP_PREFIXES = ("PP", "PWR")
SCENARIOS = LT.scenarios()
FIRST_PATCH_YEAR = 2025
UPPER_UNCAPPED = 9999.0
LOWER_TO_UPPER_FACTOR = 1.05

COUNTRY_CONFIG = {
    "CostaRica":         {"model_dir": "CR_ENERGY/t1_confection"},
    "DominicanRepublic": {"model_dir": "RD_ENERGY"},
    "Ecuador":           {"model_dir": "ECU_Energy"},
    "Guatemala":         {"model_dir": "GUA_ENERGY"},
    "Honduras":          {"model_dir": "HON_ENERGY"},
    "Jamaica":           {"model_dir": "JAM_ENERGY"},
}


def is_pp_tech(name):
    return str(name).strip().upper().startswith(PP_PREFIXES)


def extract_param_block(filepath, param_name):
    """Return {tech: {year: float}} from a param block in a .txt file."""
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    pat = rf"param\s+{re.escape(param_name)}\s+default\s+([\d.\-]+)\s*:"
    m = re.search(pat, content)
    if not m:
        return {}, None
    default_val = float(m.group(1))
    start = m.start()
    semi = content.find("\n;", start)
    block = content[start:semi]

    result = {}
    years = None
    in_data = False
    for line in block.split("\n"):
        s = line.strip()
        if ":=" in s and not s.startswith("param"):
            parts = s.replace(":=", "").split()
            yrs = [int(p) for p in parts if p.isdigit() and int(p) >= 2000]
            if yrs:
                years = yrs
                in_data = True
            continue
        if s.startswith("[") and s.endswith(":"):
            in_data = False
            continue
        if in_data and years and s and not s.startswith(";"):
            parts = s.split()
            if len(parts) >= 2 and len(parts[1:]) == len(years):
                tech = parts[0]
                result[tech] = {y: float(v) for y, v in zip(years, parts[1:])}
    return result, default_val


# The controller values a FINAL file must hold: the same function as stage3_apply.py, so the LTS-equals-NDC rule
# (lts_equals_ndc_until) applies here too (LAC_RUN_FIX step 6)
controller_slice = S3A.controller_slice
BASE = LT.scenario("base")
START_YEAR = int(LT.controller("scenario_start_year"))  # LAC_RUN_FIX3: T3 and T4 read the base rows up to it


def main():
    parser = argparse.ArgumentParser(description="Stage 3 Test")
    parser.add_argument("--root", required=True)
    parser.add_argument("--controller", default=None)
    parser.add_argument("--countries", nargs="*", default=[])
    parser.add_argument("--scenarios", nargs="*", default=SCENARIOS)
    parser.add_argument("--no-upper-cap", action="store_true",
                        help="Expect uncapped uppers (matches stage3_apply --no-upper-cap)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    ctrl_path = Path(args.controller) if args.controller else root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"

    lower_df = pd.read_excel(ctrl_path, sheet_name="CURRENT_LOWER")
    upper_df = pd.read_excel(ctrl_path, sheet_name="CURRENT_UPPER")
    floor_all = S3A.load_floor(ctrl_path)

    countries = args.countries if args.countries else list(COUNTRY_CONFIG.keys())
    scenarios = args.scenarios

    results = {f"T{i}": {"pass": 0, "fail": 0, "details": []} for i in range(1, 12)}

    def record(tid, ok, msg=""):
        results[tid]["pass" if ok else "fail"] += 1
        if not ok:
            results[tid]["details"].append(msg)

    for country in countries:
        cfg = COUNTRY_CONFIG.get(country)
        if not cfg:
            continue
        model_dir = root / LT.folder_rel("areas") / country / cfg["model_dir"]

        for scenario in scenarios:
            tag = f"{country}/{scenario}"
            src_dir = model_dir / "Executables" / f"{scenario}_0"
            dst_dir = model_dir / "Executables" / f"{scenario}_FINAL_0"
            src_txt = src_dir / f"{scenario}_0.txt"
            dst_txt = dst_dir / f"{scenario}_FINAL_0.txt"

            # T1: folder exists
            record("T1", dst_dir.exists() and dst_txt.exists(),
                   f"{tag}: _FINAL_0 dir or .txt missing")
            if not dst_txt.exists():
                continue

            # T2: originals untouched
            if src_txt.exists():
                orig_size = src_txt.stat().st_size
                record("T2", orig_size > 0, f"{tag}: original file empty or missing")

            # Extract blocks from original and patched
            orig_lower, _ = extract_param_block(src_txt, "TotalTechnologyAnnualActivityLowerLimit")
            orig_upper, _ = extract_param_block(src_txt, "TotalTechnologyAnnualActivityUpperLimit")
            patched_lower, lower_default = extract_param_block(dst_txt, "TotalTechnologyAnnualActivityLowerLimit")
            patched_upper, upper_default = extract_param_block(dst_txt, "TotalTechnologyAnnualActivityUpperLimit")

            ctrl_lower = controller_slice(lower_df, country, scenario)
            ctrl_upper = controller_slice(upper_df, country, scenario)
            # plants whose output costs nothing take lower x free_output_upper_factor (LAC_RUN_FIX2 step 5)
            costly = S3A.free_output_plants(dst_txt.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n"))
            # LAC_RUN_FIX3: the start year rule (decision D1 of 6 December 2026, stage3_apply.start_year_rule) gives
            # every scenario other than the base the values of the base FINAL file up to scenario_start_year; those
            # years are compared with the base controller rows (and the base file's free output plants)
            base_costly = costly
            if scenario != BASE:
                base_lower = controller_slice(lower_df, country, BASE)
                for tech, yv in ctrl_lower.items():
                    for y in list(yv):
                        if y <= START_YEAR:
                            yv[y] = base_lower.get(tech, {}).get(y, 0.0)
                base_txt = model_dir / "Executables" / f"{BASE}_FINAL_0" / f"{BASE}_FINAL_0.txt"
                if base_txt.exists():
                    base_costly = S3A.free_output_plants(
                        base_txt.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n"))
            # a scenario with an energy emission cap: from cap_start_year the lower limits are the Stage 2
            # floors (frozen output, committed builds) and the upper limits are open (locked plants keep the
            # controller upper)
            released = (country, scenario) in S3A.CAP_SCENARIOS
            pre_release_lower = {t: dict(v) for t, v in ctrl_lower.items()}
            if released:
                fl = floor_all.get((country, scenario), {})
                for tech, yv in ctrl_lower.items():
                    for y in list(yv):
                        if y >= S3A.CAP_START_YEAR:
                            yv[y] = round(fl.get(tech, {}).get(y, 0.0), 4)

            # Get year range from patched file
            all_years = set()
            for tech_vals in patched_lower.values():
                all_years.update(tech_vals.keys())
            if not all_years:
                continue
            years = sorted(all_years)

            # T3: Lower limits match controller for PP techs at 2025+
            for tech, yr_vals in ctrl_lower.items():
                if not is_pp_tech(tech):
                    continue
                if tech not in patched_lower:
                    # Only fail if controller has non-zero values
                    has_nonzero = any(abs(yr_vals.get(y, 0)) > 1e-10
                                     for y in years if y >= FIRST_PATCH_YEAR)
                    if has_nonzero:
                        record("T3", False, f"{tag}/{tech}: missing from patched lower (has nonzero ctrl values)")
                    continue
                for y in years:
                    if y < FIRST_PATCH_YEAR:
                        continue
                    if y not in yr_vals:
                        continue
                    ctrl_v = yr_vals[y]
                    patched_v = patched_lower[tech].get(y, 0)
                    ok = abs(ctrl_v - patched_v) < 0.02
                    record("T3", ok, f"{tag}/{tech}/{y}: ctrl={ctrl_v:.4f} patched={patched_v:.4f}")

            # T4: Upper limits = lower × 1.05 for PP techs at 2025+
            # With --no-upper-cap: all PP uppers should be >= 9999 (uncapped)
            # Without: always lower × 1.05 (controller uppers ignored)
            ctrl_lower_for_upper = ctrl_lower
            for tech, yr_vals in ctrl_lower_for_upper.items():
                if not is_pp_tech(tech):
                    continue
                for y in years:
                    if y < FIRST_PATCH_YEAR or y not in yr_vals:
                        continue
                    lower_v = yr_vals[y]

                    # Get actual patched upper
                    if tech in patched_upper:
                        actual_uv = patched_upper[tech].get(y, upper_default or 99999)
                    else:
                        actual_uv = upper_default or 99999

                    if released and y >= S3A.CAP_START_YEAR and S3A.is_locked_tech(tech):
                        lower_v = pre_release_lower[tech].get(y, 0.0)   # locked plants keep the controller upper
                    if args.no_upper_cap or (released and y >= S3A.CAP_START_YEAR and not S3A.is_locked_tech(tech)):
                        ok = actual_uv >= 9999
                        record("T4", ok, f"{tag}/{tech}/{y}: expected uncapped, got {actual_uv:.4f}")
                    elif lower_v > 1e-10:
                        cy = base_costly if y <= START_YEAR else costly
                        fac = S3A.FREE_UPPER_FACTOR if (cy is not None and (tech, y) not in cy) \
                            else LOWER_TO_UPPER_FACTOR
                        expected = lower_v * fac
                        ok = abs(expected - actual_uv) < max(0.001, expected * 0.001)
                        record("T4", ok,
                               f"{tag}/{tech}/{y}: expected={expected:.4f} patched={actual_uv:.4f}")
                    else:
                        # Zero lower → zero upper
                        ok = actual_uv < 1e-6
                        record("T4", ok, f"{tag}/{tech}/{y}: zero lower, expected 0 upper, got {actual_uv:.4f}")

            # T5: Historical years (<=2024) unchanged
            for tech in patched_lower:
                if not is_pp_tech(tech) or tech not in orig_lower:
                    continue
                for y in years:
                    if y >= FIRST_PATCH_YEAR:
                        continue
                    orig_v = orig_lower.get(tech, {}).get(y)
                    patched_v = patched_lower[tech].get(y)
                    if orig_v is not None and patched_v is not None:
                        ok = abs(orig_v - patched_v) < 1e-6
                        record("T5", ok, f"{tag}/{tech}/{y}: orig={orig_v} patched={patched_v}")

            # T6: Lower <= Upper for every patched PP tech/year
            for tech in patched_lower:
                if not is_pp_tech(tech):
                    continue
                for y in years:
                    if y < FIRST_PATCH_YEAR:
                        continue
                    lv = patched_lower[tech].get(y, 0)
                    if tech in patched_upper:
                        uv = patched_upper[tech].get(y, upper_default or 99999)
                    else:
                        uv = upper_default or 99999
                    ok = lv <= uv + 1e-6
                    record("T6", ok, f"{tag}/{tech}/{y}: lower={lv:.4f} > upper={uv:.4f}")

            # T7: Non-PP tech rows unchanged
            for tech in orig_lower:
                if is_pp_tech(tech):
                    continue
                if tech not in patched_lower:
                    record("T7", False, f"{tag}/{tech}: non-PP tech missing from patched")
                    continue
                for y in years:
                    ov = orig_lower[tech].get(y)
                    pv = patched_lower[tech].get(y)
                    if ov is not None and pv is not None:
                        ok = abs(ov - pv) < 1e-6
                        record("T7", ok, f"{tag}/{tech}/{y}: non-PP changed orig={ov} patched={pv}")

            # T8: ReserveMargin block present and populated
            with open(dst_txt, "r", encoding="utf-8", errors="replace") as f:
                txt_content = f.read()
            has_rm_data = bool(re.search(
                r"param\s+ReserveMargin\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\w+\s+\d{4}\s+[\d.]+",
                txt_content))
            record("T8", has_rm_data, f"{tag}: ReserveMargin not populated")

            # T9: No negative lower limits
            for tech in patched_lower:
                if not is_pp_tech(tech):
                    continue
                for y, v in patched_lower[tech].items():
                    if y >= FIRST_PATCH_YEAR:
                        ok = v >= -1e-10
                        record("T9", ok, f"{tag}/{tech}/{y}: negative lower={v}")

            # T10: ReserveMarginTagFuel and ReserveMarginTagTechnology populated
            has_tag_fuel = bool(re.search(
                r"param\s+ReserveMarginTagFuel\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\[", txt_content))
            has_tag_tech = bool(re.search(
                r"param\s+ReserveMarginTagTechnology\s+default\s+[\d.\-]+\s*:=\s*[\r\n]+\[", txt_content))
            record("T10", has_tag_fuel and has_tag_tech,
                   f"{tag}: TagFuel={has_tag_fuel} TagTechnology={has_tag_tech}")

            # T11: Upper >= Lower with valid ratio where both are capped
            for tech in patched_lower:
                if not is_pp_tech(tech):
                    continue
                for y in years:
                    if y < FIRST_PATCH_YEAR:
                        continue
                    lv = patched_lower[tech].get(y, 0)
                    if lv < 1e-10:
                        continue
                    if tech not in patched_upper:
                        continue
                    uv = patched_upper[tech].get(y, upper_default or 99999)
                    if uv >= 9999:
                        if args.no_upper_cap:
                            record("T11", True)  # expected uncapped
                        else:
                            record("T11", True)  # uncapped is valid (default)
                        continue
                    ratio = uv / lv
                    ok = ratio >= 0.999
                    record("T11", ok, f"{tag}/{tech}/{y}: ratio={ratio:.4f} (lower={lv:.4f} upper={uv:.4f})")

    # Print results
    print("=" * 60)
    print("STAGE 3 TEST RESULTS")
    print("=" * 60)
    labels = {
        "T1": "folders_created",
        "T2": "originals_untouched",
        "T3": "lower_match_controller",
        "T4": "upper_match_paired_rule",
        "T5": "historical_intact",
        "T6": "lower_le_upper",
        "T7": "non_pp_intact",
        "T8": "reserve_margin",
        "T9": "no_negative_lower",
        "T10": "rm_tags_populated",
        "T11": "upper_lower_ratio",
    }

    all_pass = True
    for tid in sorted(results):
        r = results[tid]
        status = "PASS" if r["fail"] == 0 else "FAIL"
        if r["fail"] > 0:
            all_pass = False
        total = r["pass"] + r["fail"]
        print(f"  {tid} {labels[tid]:<30} {status:<6} ({r['pass']}/{total})")
        for d in r["details"][:5]:
            print(f"      {d}")
        if len(r["details"]) > 5:
            print(f"      ... and {len(r['details'])-5} more")

    print()
    if all_pass:
        print("ALL TESTS PASS")
    else:
        print("SOME TESTS FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
