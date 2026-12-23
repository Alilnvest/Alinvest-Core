import pandas as pd
import pytest

from alinvest_codal import ttm
from alinvest_codal.adjust import apply_full_adjustment
from alinvest_codal.backtest import run_backtest
from alinvest_codal.exceptions import DataSourceError
from alinvest_codal.frames import cells_to_dataframe
from alinvest_codal.fundamental import leverage_ratio, profitability_margins
from alinvest_codal.models import FinancialReport


def test_gap_already_contains_capital_increase():
    d = pd.DataFrame({"date": pd.to_datetime(["2026-01-01", "2026-01-02"]),
                      "adj_close": [200.0, 100.0], "close": [200.0, 100.0], "yesterday": [200.0, 100.0]})
    ev = pd.DataFrame([{"date": pd.Timestamp("2026-01-02"), "shares_old": 1.0, "shares_new": 2.0}])
    assert apply_full_adjustment(d, share_changes=ev)["close"].iloc[0] == 100.0


def test_margins_from_codal_frame():
    df = pd.DataFrame({1: ["درآمدهاي عملياتي", "سود(زيان) ناخالص", "سود(زيان) خالص"],
                       2: ["1,000", "400", "250"], 3: ["800", "300", "100"]})
    result = profitability_margins(df)
    assert (result["gross_margin_pct"], result["net_margin_pct"]) == (40.0, 25.0)


def test_missing_price_is_not_a_crash():
    df = pd.DataFrame({"date": range(4), "open": [10, 10, float("nan"), 10]})
    assert run_backtest(df, pd.Series([1, 0, 0, 0])).stats["max_drawdown_pct"] > -1


def _report(number, end, months, columns, hidden=()):
    cells = []
    for seq, (period, value) in enumerate(columns, start=2):
        cells.append({"rowCode": 0, "rowSequence": 1, "columnSequence": seq, "value": period,
                      "cellGroupName": "Header", "periodEndToDate": period,
                      "isVisible": period not in hidden})
        cells.append({"rowCode": 3, "rowSequence": 2, "columnSequence": seq, "value": value})
    cells.append({"rowCode": 3, "rowSequence": 2, "columnSequence": 1, "value": "درآمدهای عملیاتی"})
    raw = {"period": months, "sheets": [{"tables": [{"cells": cells}]}]}
    return FinancialReport(
        tracing_no=number, symbol="وبملت", company_name="x", title="t", sent_date_time=None,
        publish_date_time=None, is_audited=True, is_consolidated=False,
        period_end_to_date=end, year_end_to_date=None,
        row_code_df=cells_to_dataframe(cells), raw=raw)


def test_ttm_falls_back_to_annual_report(monkeypatch):
    interim = _report(1, "1405/06/31", 6,
                      [("1405/06/31", "600"), ("1404/06/31", "400"), ("1404/12/29", "0")])
    annual = _report(2, "1404/12/29", 12, [("1404/12/29", "1,000")])
    with pytest.raises(DataSourceError):
        ttm.compute_ttm(interim)
    monkeypatch.setattr(ttm, "_income_statement", lambda *a, **k: [interim])
    monkeypatch.setattr(ttm, "find_annual_report", lambda *a, **k: annual)
    result = ttm.ttm_income("وبملت")
    assert list(result.table["ttm"]) == [1200] and result.annual_tracing_no == 2


def test_leverage_uses_totals_not_current_rows():
    df = pd.DataFrame({1: ["جمع دارايي‌هاي جاري", "جمع بدهي‌هاي جاري", "جمع بدهي‌ها",
                           "جمع دارايي‌ها", "جمع حقوق مالکانه"],
                       2: ["5195934452", "3530635813", "4042743349", "7791006795", "3748263446"]})
    result = leverage_ratio(df)
    assert result["total_assets"] == 7791006795
    assert result["total_liabilities"] == 4042743349
    assert result["total_equity"] == 3748263446
    assert result["debt_to_assets_pct"] == 51.89


def test_bank_revenue_label():
    df = pd.DataFrame({1: ["درآمد عملیاتی", "سود(زیان) عملیاتی"], 2: ["200", "100"]})
    assert profitability_margins(df)["operating_margin_pct"] == 50.0
