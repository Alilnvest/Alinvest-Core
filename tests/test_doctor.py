import datetime
import inspect

import pandas as pd

from alinvest import cli, doctor


def _strict(monkeypatch, module, name, result):
    """جعل با همان امضای تابع واقعی، تا آرگومان اشتباه در تست دیده شود."""
    signature = inspect.signature(getattr(module, name))

    def fake(*args, **kwargs):
        signature.bind(*args, **kwargs)
        return result()

    monkeypatch.setattr(module, name, fake)


def _fake(monkeypatch, live_codes=None, high=100.0):
    info = type("Info", (), {"inscode": "1"})()
    today = pd.Timestamp(datetime.date.today())
    codes = list(doctor.tsetmc.INDEX_IDS.values()) if live_codes is None else live_codes
    _strict(monkeypatch, doctor.search, "search_letters", lambda: iter([1]))
    _strict(monkeypatch, doctor.discovery, "find_companies", lambda: [1])
    _strict(monkeypatch, doctor.discovery, "financial_years", lambda: ["1404/12/29"])
    _strict(monkeypatch, doctor.tsetmc, "resolve_symbol", lambda: info)
    _strict(monkeypatch, doctor.tsetmc, "get_price_history", lambda: pd.DataFrame({"date": [today]}))
    _strict(monkeypatch, doctor.tsetmc, "get_market_watch_json",
            lambda: pd.DataFrame({"volume": [1]}))
    _strict(monkeypatch, doctor.tsetmc, "get_indices_live", lambda: pd.DataFrame({"inscode": codes}))
    _strict(monkeypatch, doctor.tsetmc, "get_index_b2_history",
            lambda: pd.DataFrame({"close": [100.0], "high": [high], "low": [high]}))


def test_all_ok(monkeypatch):
    _fake(monkeypatch)
    assert cli.main(["doctor"]) == 0


def test_wrong_index_id_fails(monkeypatch):
    _fake(monkeypatch, live_codes=["999"])
    checks = doctor.run()
    assert sum(c.status == "FAIL" for c in checks) == len(doctor.tsetmc.INDEX_IDS)
    assert doctor.report(checks) == 1


def test_inconsistent_high_low_is_only_a_warning(monkeypatch):
    _fake(monkeypatch, high=10.0)
    checks = doctor.run()
    assert any(c.status == "WARN" for c in checks) and doctor.report(checks) == 0


def test_network_error_does_not_stop_other_checks(monkeypatch):
    _fake(monkeypatch)

    def down(*a, **k):
        raise OSError("down")

    monkeypatch.setattr(doctor.discovery, "find_companies", down)
    checks = doctor.run()
    assert [c.status for c in checks].count("FAIL") == 1 and checks[-1].status == "OK"
