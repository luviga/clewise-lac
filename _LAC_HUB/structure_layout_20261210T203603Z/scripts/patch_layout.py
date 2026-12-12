"""Step 2 code edits of the layout: the import bootstrap of the moved modules, the root of each module, and every
folder name of the stage outputs, the corrections and the country folders read through lac_tables (paths table).
Each replacement must match exactly once (or the given count). Usage: python -I patch_layout.py"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P = 'clewise/pipeline/'
BOOT2 = ("import sys as _sys, os as _os  # noqa: E401\n"
         "_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))"
         "  # the repository root\n"
         "import clewise  # noqa: E402,F401  (puts clewise/pipeline, results and workbooks on the import path)\n")
BOOT1 = BOOT2.replace("_os.path.dirname(_os.path.dirname(_os.path.dirname(", "_os.path.dirname(_os.path.dirname(") \
    .replace("_os.path.abspath(__file__)))))", "_os.path.abspath(__file__))))")
LTI = "import lac_tables as LT\n"
AREA = 'LT.folder_rel("areas")'

E = {
    P + 'stage0_capacity_check.py': [
        (LTI, BOOT2 + LTI),
        ('STAGE0_OUTPUT_DIR = "./_STAGE0_OUTPUT"', 'STAGE0_OUTPUT_DIR = LT.folder_rel("stage0_output")'),
        ('b1_dir = root / country / model_dir / "B1_Output_Params"',
         f'b1_dir = root / {AREA} / country / model_dir / "B1_Output_Params"'),
    ],
    P + 'stage0_clean.py': [
        (LTI, BOOT2 + LTI),
        ('OUTPUT_DIR = "_STAGE0_OUTPUT"', 'OUTPUT_DIR = LT.folder_rel("stage0_output")'),
        ('exec_dir = root / country / model_dir / "Executables"',
         f'exec_dir = root / {AREA} / country / model_dir / "Executables"'),
        ('        p = root / fname\n', '        p = Path(__file__).resolve().parent / fname  # beside stage0_run.py, which writes them\n'),
    ],
    P + 'stage0_collect_outputs.py': [
        (LTI, BOOT2 + LTI),
        ('OUTPUT_DIR = "./_STAGE0_OUTPUT"', 'OUTPUT_DIR = LT.folder_rel("stage0_output")'),
        ('        cdir = root / cname\n', f'        cdir = root / {AREA} / cname\n'),
        ('thr = S4.thresholds(Path(__file__).resolve().parent)', 'thr = S4.thresholds(LT.ROOT)'),
    ],
    P + 'stage0_recommend_shares.py': [
        (LTI, BOOT2 + LTI),
        ('STAGE0_OUTPUT_DIR = "./_STAGE0_OUTPUT"', 'STAGE0_OUTPUT_DIR = LT.folder_rel("stage0_output")'),
        ('b1_dir = root / country / model_dir / "B1_Output_Params"',
         f'b1_dir = root / {AREA} / country / model_dir / "B1_Output_Params"'),
    ],
    P + 'stage0_run.py': [
        (LTI, BOOT2 + LTI),
        ('OUTPUT_DIR = "./_STAGE0_OUTPUT"', 'OUTPUT_DIR = LT.folder_rel("stage0_output")'),
        ('        country_dir = root / country_name\n', f'        country_dir = root / {AREA} / country_name\n'),
        ('            (root / name).write_bytes(text.encode("ascii"))\n            print(f"[Wrote] {root / name}")',
         '            (Path(__file__).resolve().parent / name).write_bytes(text.encode("ascii"))  # beside this script\n'
         '            print(f"[Wrote] {name}")'),
    ],
    P + 'stage1_share_analyzer_v16.py': [
        (LTI, BOOT2 + LTI),
        ('STAGE0_DIR      = "./_STAGE0_OUTPUT"', 'STAGE0_DIR      = LT.folder_rel("stage0_output")'),
        ('OUTPUT_DIR      = "./_STAGE1_OUTPUT"', 'OUTPUT_DIR      = LT.folder_rel("stage1_output")'),
        ('b1_dir = root / country / model_dir / "B1_Output_Params"',
         f'b1_dir = root / {AREA} / country / model_dir / "B1_Output_Params"', 2),
    ],
    P + 'stage2_apply_v2.py': [
        (LTI, BOOT2 + LTI),
        ('default=Path("_STAGE1_OUTPUT") / "CONTROLLER_NEW_SCENARIOS.xlsx")',
         'default=Path(LT.folder_rel("stage1_output")) / "CONTROLLER_NEW_SCENARIOS.xlsx")'),
        ('p.add_argument("--overrides-dir", type=Path, default=Path("_STAGE2_INPUTS"))',
         'p.add_argument("--overrides-dir", type=Path, default=Path(LT.folder_rel("stage2_corrections")))'),
        ('default=Path("_STAGE2_OUTPUT") / "CONTROLLER_NEW_SCENARIOS.xlsx")',
         'default=Path(LT.folder_rel("stage2_output")) / "CONTROLLER_NEW_SCENARIOS.xlsx")'),
        ('default=Path("_STAGE0_OUTPUT") / "STAGE0_DENOMINATORS.xlsx",',
         'default=Path(LT.folder_rel("stage0_output")) / "STAGE0_DENOMINATORS.xlsx",'),
        ('b1_dir = root / country / model_dir / "B1_Output_Params"',
         f'b1_dir = root / {AREA} / country / model_dir / "B1_Output_Params"'),
        ('args.root.resolve() / c / COUNTRY_MODEL_DIR[c] / "B1_Output_Params"',
         f'args.root.resolve() / {AREA} / c / COUNTRY_MODEL_DIR[c] / "B1_Output_Params"'),
    ],
    P + 'stage3_apply.py': [
        (LTI, BOOT2 + LTI),
        ('exe = root / country / cfg["model_dir"] / "Executables"',
         f'exe = root / {AREA} / country / cfg["model_dir"] / "Executables"'),
        ('b1 = root / country / cfg["model_dir"] / "B1_Output_Params" / base',
         f'b1 = root / {AREA} / country / cfg["model_dir"] / "B1_Output_Params" / base'),
        ('NHY.fossil_capacity_factor_floor(country, b1, techs, root / "_STAGE0_OUTPUT")',
         'NHY.fossil_capacity_factor_floor(country, b1, techs, root / LT.folder_rel("stage0_output"))'),
        ('(default: {root}/_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx)',
         '(default: the Stage 2 controller of config/execution/paths.csv)'),
        ('else root / "_STAGE2_OUTPUT" / "CONTROLLER_NEW_SCENARIOS.xlsx"',
         'else root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"'),
        ('exe_dir = root / country / cfg["model_dir"] / "Executables"',
         f'exe_dir = root / {AREA} / country / cfg["model_dir"] / "Executables"'),
        ('model_dir = root / country / cfg["model_dir"]\n', f'model_dir = root / {AREA} / country / cfg["model_dir"]\n'),
    ],
    P + 'stage3_emission_cap.py': [
        (LTI, BOOT2 + LTI),
        ('out = root / "_STAGE3_RESULTS" / "EMISSION_CAPS.csv"',
         'out = root / LT.folder_rel("stage3_output") / "EMISSION_CAPS.csv"'),
    ],
    P + 'stage3_results.py': [
        (LTI, BOOT2 + LTI),
        ('parser.add_argument("--output", default="_STAGE3_RESULTS/stage3_results.xlsx",',
         'parser.add_argument("--output", default=LT.folder_rel("stage3_output") + "/stage3_results.xlsx",'),
        ('(default: {root}/_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx)',
         '(default: the Stage 2 controller of config/execution/paths.csv)'),
        ('else root / "_STAGE2_OUTPUT" / "CONTROLLER_NEW_SCENARIOS.xlsx"',
         'else root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"'),
        ('exe_dir = root / country / cfg["model_dir"] / "Executables" / f"{scenario}_FINAL_0"',
         f'exe_dir = root / {AREA} / country / cfg["model_dir"] / "Executables" / f"{{scenario}}_FINAL_0"'),
    ],
    P + 'stage4_apply.py': [
        ('sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with -I: the repository root holds lac_tables.py\n',
         BOOT2),
        ('ROOT = Path(__file__).resolve().parent\n', 'ROOT = LT.ROOT\n'),
        ('    from gates import config as GC\n    from gates import gmpl\n    from gates.view import View\n',
         '    from clewise.gates import config as GC\n    from clewise.gates import gmpl\n    from clewise.gates.view import View\n'),
        ('        from gates import gmpl\n', '        from clewise.gates import gmpl\n'),
        ('    ex = root / m["path"] / "Executables"\n', f'    ex = root / {AREA} / m["path"] / "Executables"\n'),
        ('    return root / m["path"] / "Executables" / f / f"{f}.txt"',
         f'    return root / {AREA} / m["path"] / "Executables" / f / f"{{f}}.txt"'),
        ('    return root / m["path"] / "Executables" / f"{b}_0" / f"{b}_0.txt"',
         f'    return root / {AREA} / m["path"] / "Executables" / f"{{b}}_0" / f"{{b}}_0.txt"'),
        ('dims = gmpl.model_dims(str(root / m["path"] / "OSeMOSYS_Model.txt"))',
         f'dims = gmpl.model_dims(str(root / {AREA} / m["path"] / "OSeMOSYS_Model.txt"))'),
        ('    p = root / "_STAGE2_OUTPUT" / "CONTROLLER_NEW_SCENARIOS.xlsx"',
         '    p = root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"'),
    ],
    P + 'stage4_run.py': [
        ('sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with -I: the repository root holds lac_tables.py\n',
         BOOT2),
        ('ROOT = Path(__file__).resolve().parent\n', 'ROOT = LT.ROOT\n'),
        ("    return root / m['path'] / LT.country(m['country'])['osemosys_file']",
         "    return root / LT.folder_rel('areas') / m['path'] / LT.country(m['country'])['osemosys_file']"),
    ],
    P + 'scenario_rules.py': [
        (LTI, BOOT2 + LTI),
        ("ex = root / Path(*LT.model_path(c).split('/')) / 'Executables'",
         "ex = root / LT.folder_rel('areas') / Path(*LT.model_path(c).split('/')) / 'Executables'"),
        ("    out = root / '_STAGE0_OUTPUT' / 'SCENARIO_RULES_LOG.csv'",
         "    out = root / LT.folder_rel('stage0_output') / 'SCENARIO_RULES_LOG.csv'"),
    ],
    P + 'normal_hydrology.py': [
        ('sys.path.insert(0, str(Path(__file__).resolve().parent))\n', BOOT2),
        ('ROOT = Path(__file__).resolve().parent\n', 'ROOT = LT.ROOT\n'),
        ('p = Path(s0_dir or ROOT / "_STAGE0_OUTPUT") / "STAGE0_SHARES.csv"',
         'p = Path(s0_dir or LT.folder("stage0_output")) / "STAGE0_SHARES.csv"'),
    ],
    P + 'renewable_targets.py': [
        ("import lac_tables as LT\n", BOOT2 + "import lac_tables as LT\n"),
        ("    p = Path(root) / '_STAGE1_OUTPUT' / FILE_NAME", "    p = Path(root) / LT.folder_rel('stage1_output') / FILE_NAME"),
    ],
    P + 'solve.py': [
        ('ROOT = Path(__file__).resolve().parent\n', 'ROOT = Path(__file__).resolve().parents[2]  # the repository root\n'),
    ],
    'clewise/results/results_tables.py': [
        ('sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with -I: the repository root holds lac_tables.py\n',
         BOOT2),
        ('ROOT = Path(__file__).resolve().parent\n', 'ROOT = LT.ROOT\n'),
    ],
    'clewise/gates/run.py': [
        ('ROOT = Path(__file__).resolve().parents[1]\n', 'ROOT = Path(__file__).resolve().parents[2]\n'),
    ],
    'clewise/gates/targets.py': [
        ('Path(__file__).resolve().parents[1]  # tables', 'Path(__file__).resolve().parents[2]  # tables'),
    ],
    'clewise/gates/models_table.py': [
        ('    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n    from gates import config as C\n',
         '    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))\n    from clewise.gates import config as C\n'),
        ('ROOT = Path(__file__).resolve().parents[1]\n', 'ROOT = Path(__file__).resolve().parents[2]\n'),
    ],
    'clewise/gates/__main__.py': [
        ('    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n    from gates.run import main\n',
         '    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))\n    from clewise.gates.run import main\n'),
    ],
    'clewise/gates/results.py': [
        ('    import lac_tables as LT\n    import normal_hydrology as NHY\n',
         '    import clewise  # noqa: F401  (puts clewise/pipeline on the import path)\n'
         '    import lac_tables as LT\n    import normal_hydrology as NHY\n'),
        ('    p = root / "_STAGE2_OUTPUT" / "CONTROLLER_NEW_SCENARIOS.xlsx"',
         '    p = root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"'),
        ('sorted((root / "_STAGE2_INPUTS").glob("*.csv"))', 'sorted((root / LT.folder_rel("stage2_corrections")).glob("*.csv"))'),
        ('                               root / "_STAGE0_OUTPUT", tab)', '                               root / LT.folder_rel("stage0_output"), tab)'),
        ('eg = root / "_STAGE0_OUTPUT" / c / f"EMPIRICAL_GEN__{c}__{base}_S0.csv"',
         'eg = root / LT.folder_rel("stage0_output") / c / f"EMPIRICAL_GEN__{c}__{base}_S0.csv"'),
        ('root / c / mdir[c]["model_dir"] / "B1_Output_Params" / base',
         'root / LT.folder_rel("areas") / c / mdir[c]["model_dir"] / "B1_Output_Params" / base'),
    ],
    'tests/stage0_test.py': [
        ('sys.path.insert(0, str(Path(__file__).parent))\n', BOOT1),
    ],
    'tests/stage1_test_v16.py': [
        ("import normal_hydrology as NHY", BOOT1 + "import normal_hydrology as NHY"),
        ('OUTPUT_DIR     = "./_STAGE1_OUTPUT"', 'OUTPUT_DIR     = LT.folder_rel("stage1_output")'),
        ('STAGE0_DIR     = "./_STAGE0_OUTPUT"', 'STAGE0_DIR     = LT.folder_rel("stage0_output")'),
        ('V10_SCRIPT = Path(__file__).parent / "stage1_share_analyzer_v16.py"',
         'V10_SCRIPT = LT.ROOT / "clewise" / "pipeline" / "stage1_share_analyzer_v16.py"'),
        ('targets = RT.load(Path(OUTPUT_DIR).resolve().parent)', 'targets = RT.load(LT.ROOT)'),
    ],
    'tests/stage2_test_v2.py': [
        (LTI.rstrip('\n'), BOOT1 + LTI.rstrip('\n')),
        ('default=Path("_STAGE2_OUTPUT") / "CONTROLLER_NEW_SCENARIOS.xlsx")',
         'default=Path(LT.folder_rel("stage2_output")) / "CONTROLLER_NEW_SCENARIOS.xlsx")'),
        ('default=Path("_STAGE1_OUTPUT") / "CONTROLLER_NEW_SCENARIOS.xlsx")',
         'default=Path(LT.folder_rel("stage1_output")) / "CONTROLLER_NEW_SCENARIOS.xlsx")'),
        ('p.add_argument("--overrides-dir", type=Path, default=Path("_STAGE2_INPUTS"))',
         'p.add_argument("--overrides-dir", type=Path, default=Path(LT.folder_rel("stage2_corrections")))'),
        ('default=Path("_STAGE0_OUTPUT") / "STAGE0_DENOMINATORS.xlsx")',
         'default=Path(LT.folder_rel("stage0_output")) / "STAGE0_DENOMINATORS.xlsx")'),
    ],
    'tests/stage3_test.py': [
        (LTI.rstrip('\n'), BOOT1 + LTI.rstrip('\n')),
        ('else root / "_STAGE2_OUTPUT" / "CONTROLLER_NEW_SCENARIOS.xlsx"',
         'else root / LT.folder_rel("stage2_output") / "CONTROLLER_NEW_SCENARIOS.xlsx"'),
        ('        model_dir = root / country / cfg["model_dir"]\n',
         '        model_dir = root / LT.folder_rel("areas") / country / cfg["model_dir"]\n'),
    ],
    'tests/test_gates.py': [
        ('HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE))\n',
         'HERE = Path(__file__).resolve().parents[1]  # the repository root\nsys.path.insert(0, str(HERE))\n'
         'import clewise  # noqa: E402,F401\n'),
        ('from gates', 'from clewise.gates', 23),
    ],
    'tests/test_solve.py': [
        ('HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE))\n',
         'HERE = Path(__file__).resolve().parents[1]  # the repository root\nsys.path.insert(0, str(HERE))\n'
         'import clewise  # noqa: E402,F401\n'),
    ],
    'tests/test_stage4.py': [
        ('HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE))\n',
         'HERE = Path(__file__).resolve().parents[1]  # the repository root\nsys.path.insert(0, str(HERE))\n'
         'import clewise  # noqa: E402,F401\n'),
    ],
    'tests/test_ao_safe_save.py': [
        ('sys.path.insert(0, str(Path(__file__).resolve().parent))\n',
         'sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the repository root\n'
         'import clewise  # noqa: E402,F401\n'),
    ],
    'tests/test_ao_cost_repair_manager.py': [
        ('sys.path.insert(0, str(Path(__file__).resolve().parent))\n',
         'sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the repository root\n'
         'import clewise  # noqa: E402,F401\n'),
    ],
}

for rel, reps in E.items():
    p = ROOT / rel
    s = p.read_bytes().decode('utf-8')
    for r in reps:
        a, b = r[0], r[1]
        n = r[2] if len(r) > 2 else 1
        c = s.count(a)
        if c != n:
            raise SystemExit(f'{rel}: {c} matches (want {n}) of {a!r}')
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))
    print('patched', rel, len(reps))
