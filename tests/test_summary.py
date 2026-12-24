import inspect

import pandas as pd

from alinvest_codal import cli, summary


def _strict(monkeypatch, module, name, result):
    signature = inspect.signature(getattr(module, name))

    def fake(*args, **kwargs):
        signature.bind(*args, **kwargs)
        return result()

    monkeypatch.setattr(module, name, fake)


def _fake(monkeypatch, net=2000.0):
    prices = pd.DataFrame({"date": [pd.Timestamp("2026-12-21")], "adj_close": [1000.0]})
    table = pd.DataFrame({"label": ["درآمدهای عملیاتی", "سود(زیان) خالص"], "ttm": [8000.0, net]})
    result = type("T", (), {"table": table, "period_end": "1405/06/31"})()
    balance = type("R", (), {"row_code_df": pd.DataFrame(
        {1: ["جمع دارایی‌ها", "جمع بدهی‌ها"], 2: ["100", "40"]})})()
    _strict(monkeypatch, summary.tsetmc, "get_price_history", lambda: prices)
    _strict(monkeypatch, summary.ttm, "ttm_income", lambda: result)
    _strict(monkeypatch, summary.tsetmc, "get_instrument_info",
            lambda: {"total_shares": 10_000_000.0, "sector_pe": 7.0})
    _strict(monkeypatch, summary.api, "balance_sheet", lambda: [balance])
    _strict(monkeypatch, summary.dividends, "get_dividends",
            lambda: pd.DataFrame([{"dps_after_tax": 50.0, "fiscal_year_end": "1404/12/29"}]))
    _strict(monkeypatch, summary.tsetmc, "get_client_type_history", lambda: pd.DataFrame())
    _strict(monkeypatch, summary.tablou, "tablou_series_snapshot",
            lambda: {"buyer_power_ratio": 1.5, "net_real_value": 10.0})


def test_summary_numbers(monkeypatch):
    _fake(monkeypatch)
    data = summary.symbol_summary("فولاد")
    assert not data.errors
    assert (data.eps_ttm, data.pe_ttm, data.net_margin_pct) == (200.0, 5.0, 25.0)
    assert (data.debt_to_assets_pct, data.dividend_yield_pct) == (40.0, 5.0)


def test_loss_has_no_pe(monkeypatch):
    _fake(monkeypatch, net=-2000.0)
    assert summary.symbol_summary("فولاد").pe_ttm is None


def test_one_failure_does_not_hide_the_rest(monkeypatch, capsys):
    _fake(monkeypatch)

    def down():
        raise OSError("down")

    _strict(monkeypatch, summary.api, "balance_sheet", down)
    assert cli.main(["summary", "فولاد"]) == 0
    out = capsys.readouterr().out
    assert "balance" in out and "P/E" in out
