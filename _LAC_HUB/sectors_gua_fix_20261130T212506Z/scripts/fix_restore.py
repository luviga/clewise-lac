"""Restore the run side files a compile rewrote without a content change, with gua_restore.py of the original job
(table of restored files: work/restored_files.csv of this job). Usage: python -I fix_restore.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import fix_env  # noqa: E402,F401
import gua_restore  # noqa: E402,F401
