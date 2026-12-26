"""نام سازگاری: ``alinvest_codal`` همان ``alinvest`` است.

کد تازه: ``import alinvest``. هر دو نام **همان** ماژول‌ها را برمی‌گردانند.
"""
import importlib
import importlib.abc
import importlib.util
import sys

import alinvest as _alinvest

_OWN_FILES = {"alinvest_codal.__main__", "alinvest_codal.mcp_server"}


class _Alias(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path=None, target=None):
        if not name.startswith("alinvest_codal.") or name in _OWN_FILES:
            return None
        real = "alinvest" + name[len("alinvest_codal"):]
        if importlib.util.find_spec(real) is None:
            return None
        return importlib.util.spec_from_loader(name, self)

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        name = module.__name__
        sys.modules[name] = importlib.import_module("alinvest" + name[len("alinvest_codal"):])


if not any(type(finder).__name__ == "_Alias" for finder in sys.meta_path):
    sys.meta_path.insert(0, _Alias())

globals().update({k: v for k, v in vars(_alinvest).items() if not k.startswith("__")})
__all__ = list(_alinvest.__all__)
__version__ = _alinvest.__version__
