import os, sys
try:
    _argv = " ".join(sys.argv) if getattr(sys, "argv", None) else open("/proc/self/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
    if os.environ.get("DIAG_PYSPY_OUT") and os.environ.get("DIAG_PYSPY_MATCH", "run_live2_real.py") in _argv:
        import multiprocessing as _mp
        os.environ["DIAG_REAL_PY"] = sys.executable
        _mp.set_executable(os.environ["DIAG_PYSPY_WRAPPER"])
except Exception:
    pass
try:
    import importlib.util as _u
    _p = "/usr/lib/python3.10/sitecustomize.py"
    if os.path.exists(_p):
        _s = _u.spec_from_file_location("_sys_sitecustomize", _p)
        _m = _u.module_from_spec(_s)
        _s.loader.exec_module(_m)
except Exception:
    pass
