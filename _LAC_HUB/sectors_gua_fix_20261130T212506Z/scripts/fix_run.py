"""Compile (and for GUA_AFOLU solve) the Guatemala sector models with their own scripts, through gua_run.py of the
original job, with this job's machine paths (fix_env.py). Usage: python -I fix_run.py <root> <log dir> [--check] [model ...]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import sys  # noqa: E402

import gua_run  # noqa: E402

gua_run.main(sys.argv[1:])
