"""Give files back the CRLF line endings their tracked copy has (the patch scripts read text in universal-newline
mode and wrote LF). With --cr-blend, first insert the blend rule block into the Costa Rica runner (once).
Usage: py -I crlf_fix.py [--cr-blend] <file relative to the repository> ..."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import subprocess
import sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if '--cr-blend' in sys.argv:
    import importlib.util
    spec = importlib.util.spec_from_file_location('pb_src', str(M.JOB / 'scripts' / 'patch_blends.py'))
    src = (M.JOB / 'scripts' / 'patch_blends.py').read_text(encoding='utf-8')
    start = src.index("NEW_BLOCK = '''")
    end = src.index("'''", start + 15) + 3
    ns = {}
    exec(src[start:end], ns)
    block = ns['NEW_BLOCK'].replace("Blend_Shares[ scenario_list[s] ].setdefault",
                                    "Blend_Shares.setdefault( scenario_list[s], {} ).setdefault")
    f = M.ROOT / 'CostaRica/CR_ENERGY/t1_confection/B1_Base_Scenarios_Adj_Parallel_CostaRica.py'
    b = f.read_bytes().decode('utf-8').replace('\r\n', '\n')
    anchor = ("                        Blend_Shares[ scenario_list[s] ][  Gasoline_Techs[n] ].update( { Gasoline_Techs_"
              "Emissions[ Gasoline_Techs[n] ][n2]:biofuel_shares } )\n        '''\n")
    if 'BLOCK 10: biofuel blends' not in b:
        if b.count(anchor) != 1:
            raise SystemExit('Costa Rica anchor not found once')
        b = b.replace(anchor, anchor + block)
    f.write_bytes(b.replace('\n', '\r\n').encode('utf-8'))
    print('Costa Rica block in place')
for rel in args:
    head = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=M.ROOT, capture_output=True).stdout
    if b'\r\n' not in head:
        print('tracked copy is LF, left as is:', rel)
        continue
    p = M.ROOT / rel
    t = p.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
    p.write_bytes(t)
    print('CRLF:', rel)
