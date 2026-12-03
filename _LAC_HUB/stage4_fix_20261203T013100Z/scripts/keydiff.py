"""Key-by-key comparison of two GMPL data files of one model with the suite's parser (gates.gmpl): every parameter,
explicit values and declared defaults (an absent key reads as the file's default). Used by the step 1 and step 6 gates.
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

sys.path.insert(0, str(M.ROOT))
from gates import gmpl  # noqa: E402

_DIMS = {}


def dims_of(model_path):
    if model_path not in _DIMS:
        _DIMS[model_path] = gmpl.model_dims(str(M.ROOT / model_path / "OSeMOSYS_Model.txt"))
    return _DIMS[model_path]


def read(path, model_path):
    return gmpl.read_data(str(path), dims_of(model_path))


def diff(a, b, tol=1e-9):
    """[(param, key, value a, value b)] of every key whose value differs (relative tol), defaults applied; also
    sets that differ as ('set:<name>', (), a, b)."""
    out = []
    for s in set(a.sets) | set(b.sets):
        if list(a.sets.get(s, [])) != list(b.sets.get(s, [])):
            out.append((f"set:{s}", (), a.sets.get(s), b.sets.get(s)))
    for name in set(a.params) | set(b.params):
        pa, pb = a.params.get(name), b.params.get(name)
        da = pa.default if pa is not None else None
        db = pb.default if pb is not None else None
        if da != db:
            out.append((name, ("default",), da, db))
        keys = set(pa.values if pa else {}) | set(pb.values if pb else {})
        for k in keys:
            x = pa.values.get(k, da) if pa else db
            y = pb.values.get(k, db) if pb else da
            if x is None or y is None:
                if x != y:
                    out.append((name, k, x, y))
                continue
            if isinstance(x, str) or isinstance(y, str):
                if x != y:
                    out.append((name, k, x, y))
                continue
            if abs(x - y) > tol * max(abs(x), abs(y), 1e-12):
                out.append((name, k, x, y))
    return out
