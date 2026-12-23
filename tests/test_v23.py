"""تست‌های آفلاین نسخهٔ ۲.۳ — دانلود یکجا، کندل دقیقه‌ای، پرتفوی، رویداد کدال، Piotroski/Altman، گزارش."""
from __future__ import annotations

from types import SimpleNamespace

import pandas as pd
import pytest


def _daily(n: int = 40, start_price: float = 100.0, step: float = 1.0, halt_at: int | None = None) -> pd.DataFrame:
    dates = pd.date_range("2026-01-01", periods=n, freq="D")
    closes = [start_price + i * step for i in range(n)]
    volumes = [1000.0] * n
    if halt_at is not None:
        volumes[halt_at] = 0.0
    return pd.DataFrame({
        "date": dates, "open": closes, "high": [c + 2 for c in closes], "low": [c - 2 for c in closes],
        "close": closes, "adj_close": closes, "yesterday": [closes[0]] + closes[:-1],
        "volume": volumes, "value": [c * v for c, v in zip(closes, volumes)], "count": [10] * n,
    })


# --------------------------------------------------------------------------- #
# ۱) دانلود یکجا                                                              #
# --------------------------------------------------------------------------- #
def test_download_symbols_partial_failure_and_warehouse(tmp_path, monkeypatch):
    import alinvest_codal.tsetmc as ts
    from alinvest_codal.bulk import download_symbols
    from alinvest_codal.warehouse import DataWarehouse

    def fake_history(symbol, **kw):
        if symbol == "خراب":
            raise RuntimeError("شبکه قطع شد")
        return _daily(5)

    monkeypatch.setattr(ts, "get_price_history", fake_history)
    seen = []
    wh = DataWarehouse(tmp_path)
    report = download_symbols(["فولاد", "خراب", "شپنا"], warehouse=wh,
                              on_progress=lambda s, d, t: seen.append((s, d, t)))
    assert report.succeeded == ["فولاد", "شپنا"]
    assert len(report.failed) == 1 and report.failed[0]["symbol"] == "خراب"
    assert report.rows["فولاد"] == 5
    assert len(seen) == 3
    assert len(wh.load("فولاد")) == 5
    assert wh.load_all(["فولاد", "شپنا"]).keys() == {"فولاد", "شپنا"}


# --------------------------------------------------------------------------- #
# ۲) کندل دقیقه‌ای                                                           #
# --------------------------------------------------------------------------- #
def test_ticks_to_candles():
    from alinvest_codal.intraday import ticks_to_candles

    ticks = pd.DataFrame({
        "datetime": pd.to_datetime([
            "2026-01-01 09:00:10", "2026-01-01 09:02:00", "2026-01-01 09:04:30",
            "2026-01-01 09:06:00", "2026-01-01 09:11:00",
        ]),
        "price": [100.0, 105, 102, 110, 108],
        "volume": [10.0, 20, 30, 40, 50],
        "count": [1, 1, 1, 1, 1],
    })
    candles = ticks_to_candles(ticks, timeframe="5m")
    assert len(candles) == 3
    first = candles.iloc[0]
    assert first["open"] == 100.0 and first["high"] == 105.0 and first["low"] == 100.0 and first["close"] == 102.0
    assert first["volume"] == 60.0
    assert candles.iloc[1]["close"] == 110.0
    assert ticks_to_candles(None).empty
    assert ticks_to_candles(ticks.iloc[0:0]).empty
    with pytest.raises(ValueError):
        ticks_to_candles(ticks, timeframe="3m")


def test_get_intraday_candles_via_mock(monkeypatch):
    import alinvest_codal.tsetmc as ts
    from alinvest_codal.intraday import get_intraday_candles

    ticks = pd.DataFrame({
        "datetime": pd.to_datetime(["2026-01-01 09:01:00", "2026-01-01 09:03:00", "2026-01-01 09:07:00"]),
        "price": [100.0, 103, 99], "volume": [5.0, 5, 5], "count": [1, 1, 1],
        "source": ["tsetmc"] * 3, "fetched_at": ["x"] * 3,
    })
    monkeypatch.setattr(ts, "get_trade_details", lambda symbol, **kw: ticks)
    candles = get_intraday_candles("فولاد", timeframe="5m")
    assert len(candles) == 2
    assert candles.iloc[0]["close"] == 103.0


# --------------------------------------------------------------------------- #
# ۳) بک‌تست پرتفوی و walk-forward                                             #
# --------------------------------------------------------------------------- #
def test_portfolio_backtest_equal_weight():
    from alinvest_codal.backtest import BacktestConfig
    from alinvest_codal.portfolio import run_portfolio_backtest

    prices = {"الف": _daily(10, 100.0, 10.0), "ب": _daily(10, 50.0, 5.0)}
    signals = {"الف": pd.Series([1] + [0] * 9), "ب": pd.Series([1] + [0] * 9)}
    result = run_portfolio_backtest(prices, signals,
                                    config=BacktestConfig(initial_capital=1_000_000, fee_pct=0.0))
    buys = result.trades[result.trades["action"] == "BUY"]
    assert len(buys) == 2
    # خرید در بازشدن روز دوم انجام می‌شود (بدون look-ahead)
    assert set(buys["date"]) == {pd.Timestamp("2026-01-02")}
    assert result.stats["total_return_pct"] > 0
    assert result.stats["n_symbols"] == 2


def test_portfolio_sell_and_halt_skip():
    from alinvest_codal.backtest import BacktestConfig
    from alinvest_codal.portfolio import run_portfolio_backtest

    prices = {"الف": _daily(10, 100.0, 10.0, halt_at=4)}
    signals = {"الف": pd.Series([1, 0, 0, -1, 0, 0, 0, 0, 0, 0])}
    # سیگنال فروش روز چهارم در بازشدن روز پنجم (توقف) اجرا نمی‌شود؛ روز ششم هم
    # سیگنال صفر است پس موقعیت می‌ماند — فقط SKIP ثبت شود، خطا ندهد.
    result = run_portfolio_backtest(prices, signals,
                                    config=BacktestConfig(initial_capital=1_000_000, fee_pct=0.0))
    assert "SKIP" in list(result.trades["action"])


def test_walk_forward_windows():
    from alinvest_codal.portfolio import walk_forward

    df = _daily(90, 100.0, 1.0)

    def signal_fn(frame):
        return pd.Series([1 if i % 10 == 0 else 0 for i in range(len(frame))], index=frame.index)

    windows = walk_forward(df, signal_fn, train_days=30, test_days=20)
    assert len(windows) == 3
    assert list(windows.columns) == ["window", "test_start", "test_end", "total_return_pct",
                                     "sharpe_ratio", "max_drawdown_pct", "n_trades"]
    assert walk_forward(df.iloc[0:0], signal_fn).empty


# --------------------------------------------------------------------------- #
# ۴) رویدادهای کدال + Piotroski/Altman                                        #
# --------------------------------------------------------------------------- #
def test_codal_events_classification():
    from alinvest_codal.events import codal_events

    letters = [
        SimpleNamespace(title="پیشنهاد افزایش سرمایه از محل مطالبات", publish_date_time="2026-03-01 10:00:00", sent_date_time=""),
        SimpleNamespace(title="آگهی دعوت مجمع عمومی عادی سالیانه", publish_date_time="2026-04-01 09:00:00", sent_date_time=""),
        SimpleNamespace(title="اطلاعیه توقف نماد معاملاتی", publish_date_time="2026-05-01 08:00:00", sent_date_time=""),
        SimpleNamespace(title="گزارش فعالیت ماهانه", publish_date_time="2026-06-01 08:00:00", sent_date_time=""),
    ]
    cal = codal_events("فولاد", letters=letters)
    assert list(cal["event_type"]) == ["capital_increase_codal", "general_meeting", "trading_halt", "codal_notice"]
    assert codal_events("فولاد", letters=[]).empty


def test_piotroski_and_altman():
    from alinvest_codal.fundamental import altman_z_score, piotroski_score

    full = piotroski_score(net_income=100.0, operating_cash_flow=120.0, roa=0.10, roa_prev=0.08,
                           accrual=-5.0, leverage=0.4, leverage_prev=0.5, current_ratio=1.8,
                           current_ratio_prev=1.5, shares_outstanding=100.0, shares_prev=100.0,
                           gross_margin=0.30, gross_margin_prev=0.28, asset_turnover=1.2, asset_turnover_prev=1.1)
    assert full["score"] == 9
    assert full["missing"] == []

    partial = piotroski_score(net_income=100.0)
    assert partial["score"] == 1
    assert len(partial["missing"]) == 8

    safe = altman_z_score(working_capital=200.0, total_assets=1000.0, retained_earnings=300.0,
                          ebit=150.0, market_value_equity=800.0, total_liabilities=400.0, revenue=1000.0)
    assert safe["zone"] == "safe"
    assert safe["z_score"] > 2.99

    missing = altman_z_score(total_assets=1000.0)
    assert missing["z_score"] is None


# --------------------------------------------------------------------------- #
# ۵ و ۶) گزارش‌ساز + CLI + سازگاری کلی                                        #
# --------------------------------------------------------------------------- #
def test_reporting_excel_and_html(tmp_path):
    from alinvest_codal.reporting import export_report_excel, export_report_html

    frames = {"اسکن": pd.DataFrame([{"symbol": "فولاد", "pe": 5.0}, {"symbol": "شپنا", "pe": 7.0}]),
              "خلاصه": pd.DataFrame([{"metric": "تعداد", "value": 2}])}
    xlsx = export_report_excel(frames, tmp_path / "report.xlsx", title="گزارش تست")
    assert xlsx.exists()
    read_back = pd.read_excel(xlsx, sheet_name="اسکن")
    assert len(read_back) == 2

    page = export_report_html(frames, tmp_path / "report.html", title="گزارش تست",
                              summary={"تعداد نماد": 2})
    text = page.read_text(encoding="utf-8")
    assert "فولاد" in text and "تعداد نماد" in text and "<table" in text


def test_cli_v23_commands(capsys, monkeypatch):
    import alinvest_codal.cli as cli
    from alinvest_codal.intraday import CANDLE_COLUMNS

    assert cli.main(["version"]) == 0
    assert capsys.readouterr().out.strip() == "2.3.1"

    fake_candles = pd.DataFrame(columns=CANDLE_COLUMNS)
    monkeypatch.setattr("alinvest_codal.intraday.get_intraday_candles", lambda *a, **k: fake_candles)
    assert cli.main(["candles", "فولاد", "--timeframe", "5m"]) == 0

    parser = cli.build_parser()
    args = parser.parse_args(["download", "فولاد", "شپنا", "--adjust", "gap"])
    assert args.command == "download" and args.symbols == ["فولاد", "شپنا"]
    args2 = parser.parse_args(["report", "--out", "r.html"])
    assert args2.command == "report"


def test_package_v23_exports():
    import alinvest_codal as pkg

    assert pkg.__version__ == "2.3.1"
    for name in ("bulk", "intraday", "portfolio", "reporting",
                 "download_symbols", "download_market", "BulkDownloadReport",
                 "ticks_to_candles", "get_intraday_candles",
                 "run_portfolio_backtest", "walk_forward", "PortfolioResult",
                 "export_report_excel", "export_report_html",
                 "codal_events", "piotroski_score", "altman_z_score",
                 "apply_full_adjustment", "run_backtest", "MarketWatcher",
                 "compute_money_flow", "income_statement", "tsetmc"):
        assert hasattr(pkg, name), name
