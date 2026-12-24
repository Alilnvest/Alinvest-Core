import types

import alinvest_codal as cp


def test_every_public_name_resolves_once():
    assert len(cp.__all__) == len(set(cp.__all__))
    assert all(hasattr(cp, name) for name in cp.__all__)


def test_every_module_export_is_available_on_its_domain():
    for name in ("tablou", "technical", "fundamental", "screening", "tsetmc", "backtest"):
        module = getattr(cp, name)
        assert isinstance(module, types.ModuleType)
        assert all(hasattr(module, item) for item in module.__all__)


def test_main_analysis_functions_are_top_level():
    for module in (cp.tablou, cp.fundamental, cp.screening, cp.backtest, cp.quality):
        assert all(getattr(cp, item) is getattr(module, item) for item in module.__all__)


def test_identity():
    assert cp.DISTRIBUTION_NAME == "Alinvest-Core"
