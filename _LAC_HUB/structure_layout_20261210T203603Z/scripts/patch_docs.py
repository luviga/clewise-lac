"""Step 2 rule 6: every path and command the documents of docs/ name is made true in the new layout (the full
rewrite belongs to the docs cleanup job). Prints every line changed. Usage: python -I patch_docs.py"""
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PIPE = ['stage0_run', 'stage0_clean', 'stage0_collect_outputs', 'stage0_capacity_check', 'stage0_recommend_shares',
        'stage1_share_analyzer_v16', 'stage2_apply_v2', 'stage3_apply', 'stage3_emission_cap', 'stage3_results',
        'stage4_apply', 'stage4_run', 'scenario_rules', 'normal_hydrology', 'renewable_targets', 'solve']
TESTS = ['test_gates', 'test_stage4', 'test_solve', 'test_ao_safe_save', 'test_ao_cost_repair_manager', 'stage0_test',
         'stage1_test_v16', 'stage2_test_v2', 'stage3_test']
TOOLS = ['stage1_clean', 'stage2_post_clean', 'stage2_demand_verify', 'snapshot_stage', 'pre_copy_clean',
         'clean_repo_apply', 'clean_repo_identify', 'clean_repo_outputs', 'clean_repo_scenarios',
         'cleanup_audit_models_lac_4', 'compare_bau_pre2027', 'compare_upstream', 'consolidate_a2_cost_audit',
         'consolidate_b1_cost_audit', 'ecuador_non_energy_cost_repair_manager', 'folder_size_analyzer',
         'scan_large_files']
COUNTRIES = ['CostaRica', 'DominicanRepublic', 'Ecuador', 'Guatemala', 'Honduras', 'Jamaica']

subs = [
    (r'(py(?: -I)? )gates/models_table\.py', r'\1clewise/gates/models_table.py'),
    (r'py -I -m gates(?![/\w])', 'py -I run.py check'), (r'py -m gates(?![/\w])', 'py -I run.py check'),
    (r'py -I gates(?![/\w])', 'py -I run.py check'), (r'python -I -m gates(?![/\w])', 'py -I run.py check'),
    (r'(?<![\w/])_STAGE0_OUTPUT', 'results/stages/stage0'), (r'(?<![\w/])_STAGE1_OUTPUT', 'results/stages/stage1'),
    (r'(?<![\w/])_STAGE2_OUTPUT', 'results/stages/stage2'), (r'(?<![\w/])_STAGE3_RESULTS', 'results/stages/stage3'),
    (r'(?<![\w/])_STAGE2_INPUTS', 'inputs/stage2_corrections'),
    (r'(?<![\w/\\])_COST_REPAIR_OUTPUT', 'tools/legacy/_COST_REPAIR_OUTPUT'),
    (r'(?<![\w/\\])_COST_AUDIT_OUTPUT', 'tools/legacy/_COST_AUDIT_OUTPUT'),
    (r'(?<![\w/])(stage0_run_all\.(?:bat|sh)|stage3_run_all\.bat)', r'clewise/pipeline/\1'),
    (r'(py(?: -I)? )results_tables\.py', r'\1clewise/results/results_tables.py'),
    (r'(py(?: -I)? )(ao_cost_repair_manager)\.py', r'\1clewise/workbooks/\2.py'),
    (r'py -m unittest test_ao_cost_repair_manager\.py', 'py tests/test_ao_cost_repair_manager.py'),
]
for n in PIPE:
    subs.append((rf'(py(?: -I)? ){n}\.py', rf'\1clewise/pipeline/{n}.py'))
for n in TESTS:
    subs.append((rf'(py(?: -I)? ){n}\.py', rf'py tests/{n}.py'))
for n in TOOLS:
    subs.append((rf'(py(?: -I)? ){n}\.py', rf'\1tools/{n}.py'))
subs.append((rf'(?<![\w/\\.])((?:{"|".join(COUNTRIES)})[/\\][A-Za-z_]+)', r'areas/\1'))

for f in sorted((ROOT / 'docs').glob('*.md')):
    raw = f.read_bytes().decode('utf-8')
    eol = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(eol)
    n = 0
    for i, ln in enumerate(lines):
        new = ln
        for a, b in subs:
            new = re.sub(a, b, new)
        if new != ln:
            n += 1
            lines[i] = new
            print(f'{f.name}:{i + 1}: {new[:160]}')
    f.write_bytes(eol.join(lines).encode('utf-8'))
    print(f'== {f.name}: {n} lines changed')
