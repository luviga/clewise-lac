"""Remove the clone's absolute path prefix from the job tables that quote glpsol output, so no machine path is
tracked. Usage: python -I strip_paths.py <file> ..."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

prefixes = [str(M.ROOT) + "\\", str(M.ROOT).replace("\\", "/") + "/"]
for f in sys.argv[1:]:
    s = open(f, encoding="utf-8", newline="").read()
    n = 0
    for p in prefixes:
        n += s.count(p)
        s = s.replace(p, "")
    open(f, "w", encoding="utf-8", newline="").write(s)
    print(f, n, "removed")
