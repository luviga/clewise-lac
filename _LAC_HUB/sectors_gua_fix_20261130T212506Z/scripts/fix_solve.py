"""Solve the compiled data files of the Guatemala sector models with gua_solve.py of the original job (status,
objective and yearly AnnualEmissions of every label; solver output deleted once read), with this job's machine paths.
Usage: python -I fix_solve.py <root> <status.csv> <emissions.csv> [--scen ...] [model ...]"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import sys  # noqa: E402

import gua_solve  # noqa: E402

gua_solve.main(sys.argv[1:])
