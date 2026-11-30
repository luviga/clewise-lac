"""The #20 check suite at the b1 point on GUA_IPPU and GUA_WASTE from a scratch root, through gua_suite.py of the
original job (scratch root and results in this job's temporary folder; the models table of the scratch root is
rebuilt from each model's B1_Scenario_Config.xlsx). Usage: python -I fix_suite.py <name> <model root>"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import gua_suite  # noqa: E402,F401
