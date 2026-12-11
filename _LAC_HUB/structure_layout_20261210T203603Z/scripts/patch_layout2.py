"""Step 2 code edits, part 2: the check suite and the result tables read the folders of config/execution/paths.csv
(the area folder of the country folders, the stage outputs). Usage: python -I patch_layout2.py"""
from pathlib import Path

R = Path(__file__).resolve().parents[3]


def patch(rel, reps):
    p = R / rel
    s = p.read_bytes().decode('utf-8')
    for r in reps:
        a, b = r[0], r[1]
        n = r[2] if len(r) > 2 else 1
        if s.count(a) != n:
            raise SystemExit(f'{rel}: {s.count(a)} matches of {a!r}')
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))
    print('patched', rel, len(reps))


patch('clewise/gates/config.py', [
    ("def thresholds(root: Path) -> dict:",
     '@lru_cache(maxsize=None)\n'
     'def _paths():\n'
     '    """{key: folder} of config/execution/paths.csv of this repository (the folder layout, the same for any root)."""\n'
     '    f = Path(__file__).resolve().parents[2] / "config" / "execution" / "paths.csv"\n'
     '    return {r["key"]: r["path"] for r in read_csv(f)}\n\n\n'
     'def folder_rel(key: str) -> str:\n'
     '    """A folder of config/execution/paths.csv, relative to the root, with forward slashes."""\n'
     '    return _paths()[key]\n\n\n'
     'def area(root: Path) -> Path:\n'
     '    """The folder of the country folders under a root: model paths of config/gates/models.csv are relative to it."""\n'
     '    return Path(root) / folder_rel("areas")\n\n\n'
     'def thresholds(root: Path) -> dict:'),
    ("import re\nfrom pathlib import Path\n", "import re\nfrom functools import lru_cache\nfrom pathlib import Path\n"),
])
patch('clewise/gates/standard.py', [
    ('    f = root / "_STAGE1_OUTPUT" / "RENEWABLE_TARGETS.csv"',
     '    f = root / C.folder_rel("stage1_output") / "RENEWABLE_TARGETS.csv"'),
    ('message=f"_STAGE1_OUTPUT/RENEWABLE_TARGETS.csv value outside',
     'message=f"{C.folder_rel(\'stage1_output\')}/RENEWABLE_TARGETS.csv value outside'),
    ('    for ctl in ("_STAGE1_OUTPUT", "_STAGE2_OUTPUT"):',
     '    for ctl in (C.folder_rel("stage1_output"), C.folder_rel("stage2_output")):'),
    ('    caps = root / "_STAGE3_RESULTS" / "EMISSION_CAPS.csv"',
     '    caps = root / C.folder_rel("stage3_output") / "EMISSION_CAPS.csv"'),
    ('"stage3_emission_cap.py cap (_STAGE3_RESULTS/EMISSION_CAPS.csv)"',
     'f"stage3_emission_cap.py cap ({C.folder_rel(\'stage3_output\')}/EMISSION_CAPS.csv)"'),
    ('"stage3_apply.py controller rule (_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx)"',
     'f"stage3_apply.py controller rule ({C.folder_rel(\'stage2_output\')}/CONTROLLER_NEW_SCENARIOS.xlsx)"'),
])
patch('clewise/gates/run.py', [
    ('--data-dir reads the data files from a copy of the model folders (same relative paths) instead of the repository;',
     '--data-dir reads the data files from a folder that holds a copy of the country folders (the model paths of\n'
     '         config/gates/models.csv below it, such as the area folder of another clone) instead of this repository;'),
    ('    folder = root / m["path"] / "B1_Output_Params" / scen',
     '    folder = C.area(root) / m["path"] / "B1_Output_Params" / scen'),
    ('    dims = gmpl.model_dims(str(root / m["path"] / "OSeMOSYS_Model.txt"))',
     '    dims = gmpl.model_dims(str(C.area(root) / m["path"] / "OSeMOSYS_Model.txt"))'),
    ('        if point == "b1" and not (root / m["path"] / "B1_Output_Params" / s).exists():',
     '        if point == "b1" and not (C.area(root) / m["path"] / "B1_Output_Params" / s).exists():'),
    ('        data_dir = Path(a.data_dir) if a.data_dir else root\n',
     '        data_dir = Path(a.data_dir) if a.data_dir else C.area(root)\n'),
])
patch('clewise/gates/models_table.py', [
    ('    for mf in sorted(root.rglob("OSeMOSYS_Model.txt")):\n        rel = mf.parent.relative_to(root).as_posix()',
     '    for mf in sorted(C.area(root).rglob("OSeMOSYS_Model.txt")):\n'
     '        rel = mf.parent.relative_to(C.area(root)).as_posix()'),
])
patch('clewise/results/results_tables.py', [
    ("output=o.relative_to(root).as_posix()", "output=o.relative_to(root / LT.folder_rel('areas')).as_posix()"),
])
patch('tests/test_gates.py', [
    ('        (t / "_STAGE1_OUTPUT").mkdir()\n        (t / "_STAGE1_OUTPUT" / "RENEWABLE_TARGETS.csv").write_text(',
     '        from clewise.gates import config as GCF\n'
     '        (t / GCF.folder_rel("stage1_output")).mkdir(parents=True)\n'
     '        (t / GCF.folder_rel("stage1_output") / "RENEWABLE_TARGETS.csv").write_text('),
])
