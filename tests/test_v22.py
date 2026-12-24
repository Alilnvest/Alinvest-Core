"""تست‌های آفلاین نسخهٔ ۲.۲ — تعدیل کامل، کیفیت داده، بک‌تست، انبار داده، هشدار، CLI."""
from __future__ import annotations

import pandas as pd
import pytest


def _history(n: int = 10, start: str = "2026-01-01") -> pd.DataFrame:
    dates = pd.date_range(start, periods=n, freq="D")
    closes = [100.0 + i for i in range(n)]
    return pd.DataFrame({
        "date": dates,
        "open": closes, "high": [c + 2 for c in closes], "low": [c - 2 for c in closes],
        "close": closes, "adj_close": closes,
        "yesterday": [closes[0]] + closes[:-1],
        "volume": [1000.0] * n, "value": [c * 1000 for c in closes], "count": [10] * n,
    })


# --------------------------------------------------------------------------- #
# تعدیل کامل                                                                  #
# --------------------------------------------------------------------------- #
def test_apply_full_adjustment_capital_and_dividend():
    from alinvest_codal.adjust import adjustment_factors, apply_full_adjustment

    df = _history(6)
    changes = pd.DataFrame([{"date": pd.Timestamp("2026-01-05"), "shares_old": 100.0, "shares_new": 200.0}])
    dps = pd.DataFrame([{"date": pd.Timestamp("2026-01-04"), "dps_after_tax": 10.0}])

    factors = adjustment_factors(df, share_changes=changes, dps=dps)
    # قبل از ۰۴-۰۱: عامل سرمایه ۰٫۵ و عامل سود (۱ − ۱۰/۱۰۲)؛ بعد از رویدادها ۱
    assert factors.iloc[-1]["capital_factor"] == pytest.approx(1.0)
    assert factors.iloc[-1]["dividend_factor"] == pytest.approx(1.0)
    assert factors.iloc[0]["capital_factor"] == pytest.approx(0.5)
    assert factors.iloc[0]["dividend_factor"] == pytest.approx(1 - 10 / 102)

    out = apply_full_adjustment(df, share_changes=changes, dps=dps)
    assert out.iloc[0]["raw_close"] == 100.0
    assert out.iloc[0]["close"] == pytest.approx(100.0 * 0.5 * (1 - 10 / 102))
    assert out.iloc[-1]["close"] == pytest.approx(105.0)


def test_apply_full_adjustment_no_events_gap_only():
    from alinvest_codal.adjust import apply_full_adjustment

    df = _history(4)
    df.loc[2, "yesterday"] = 50.0  # شکاف در روز سوم
    out = apply_full_adjustment(df)
    assert out.iloc[0]["close"] < 100.0
    assert out.iloc[-1]["close"] == pytest.approx(103.0)


# --------------------------------------------------------------------------- #
# کیفیت داده                                                                  #
# --------------------------------------------------------------------------- #
def test_validate_history_and_score():
    from alinvest_codal.quality import quality_score, validate_history

    good = _history(5)
    report = validate_history(good)
    assert report["ok"] is True
    assert quality_score(good) == pytest.approx(100.0)

    bad = good.copy()
    bad.loc[1, "date"] = bad.loc[0, "date"]  # تاریخ تکراری
    bad.loc[2, "close"] = -5  # قیمت منفی
    report2 = validate_history(bad)
    assert report2["ok"] is False
    assert report2["duplicate_dates"] == 1
    assert quality_score(bad) < 100.0
    assert validate_history(None)["ok"] is False


def test_flag_anomalies_halts_freshness():
    from alinvest_codal.quality import detect_trading_halts, flag_price_anomalies, freshness_report

    df = _history(8)
    df.loc[5, "close"] = 150.0  # بازده روزانهٔ بزرگ
    df.loc[5, "volume"] = 0.0
    flagged = flag_price_anomalies(df, gap_threshold_pct=10.0)
    assert bool(flagged.iloc[5]["is_gap"]) is True

    halt_df = _history(10)
    halt_df.loc[3:6, "volume"] = 0.0
    halt_df.loc[3:6, "close"] = 103.0
    halts = detect_trading_halts(halt_df, min_consecutive=3)
    assert len(halts) >= 1
    assert halts.iloc[0]["bars"] >= 3

    fresh = freshness_report(_history(3), now=pd.Timestamp("2026-01-03"))
    assert fresh["is_fresh"] is True
    assert fresh["lag_days"] == 0
    assert freshness_report(None)["is_fresh"] is False


# --------------------------------------------------------------------------- #
# تقویم رویدادها                                                              #
# --------------------------------------------------------------------------- #
def test_build_event_calendar():
    from alinvest_codal.events import build_event_calendar, events_between

    changes = pd.DataFrame([{"date": pd.Timestamp("2026-03-30"), "shares_old": 150.0, "shares_new": 193.5}])
    dps = pd.DataFrame([{"date": pd.Timestamp("2026-05-01"), "dps_after_tax": 200.0}])
    cal = build_event_calendar("فولاد", share_changes=changes, dps=dps)
    assert len(cal) == 2
    assert list(cal["event_type"]) == ["capital_increase", "cash_dividend"]
    window = events_between(cal, "2026-04-01", "2026-12-31")
    assert len(window) == 1
    assert build_event_calendar("فولاد").empty


# --------------------------------------------------------------------------- #
# بک‌تست                                                                      #
# --------------------------------------------------------------------------- #
def test_run_backtest_no_lookahead_and_skip_halt():
    from alinvest_codal.backtest import BacktestConfig, run_backtest

    n = 7
    df = pd.DataFrame({
        "date": pd.date_range("2026-01-01", periods=n, freq="D"),
        "open": [100.0, 100.0, 110.0, 120.0, 150.0, 160.0, 170.0],
        "close": [100.0, 110.0, 120.0, 120.0, 150.0, 160.0, 170.0],
        "volume": [1000.0, 1000.0, 0.0, 1000.0, 1000.0, 1000.0, 1000.0],  # روز سوم توقف
    })
    # سیگنال خرید روز دوم قرار است روز سوم (توقف) اجرا شود -> SKIP؛
    # سیگنال خرید روز سوم در بازشدن روز چهارم (۱۲۰) اجرا می‌شود؛
    # سیگنال فروش روز چهارم در بازشدن روز پنجم (۱۵۰) اجرا می‌شود.
    signals = pd.Series([0, 1, 1, -1, 0, 0, 0])
    result = run_backtest(df, signals, config=BacktestConfig(initial_capital=1_000_000, fee_pct=0.0))
    actions = list(result.trades["action"])
    assert actions[0] == "SKIP"
    buys = result.trades[result.trades["action"] == "BUY"]
    assert len(buys) == 1
    assert buys.iloc[0]["price"] == pytest.approx(120.0)
    assert buys.iloc[0]["date"] == df.iloc[3]["date"]
    sells = result.trades[result.trades["action"] == "SELL"]
    assert len(sells) == 1
    assert sells.iloc[0]["price"] == pytest.approx(150.0)
    assert result.stats["total_return_pct"] == pytest.approx(25.0, abs=0.5)
    assert result.stats["n_trades"] == 2


def test_signals_from_money_flow_and_movement():
    from alinvest_codal.backtest import signals_from_movement_power, signals_from_money_flow

    flow = pd.DataFrame({"smart_money_entry": [True, False, False],
                         "smart_money_exit": [False, False, True]})
    assert list(signals_from_money_flow(flow)) == [1, 0, -1]
    scored = pd.DataFrame({"movement_power_score": [50.0, 0.0, -50.0]})
    assert list(signals_from_movement_power(scored)) == [1, 0, -1]


# --------------------------------------------------------------------------- #
# انبار داده                                                                  #
# --------------------------------------------------------------------------- #
def test_warehouse_save_load_incremental(tmp_path):
    from alinvest_codal.warehouse import DataWarehouse, warehouse_available_formats

    assert "csv" in warehouse_available_formats()
    wh = DataWarehouse(tmp_path)
    df = _history(5)
    wh.save("فولاد", df)
    loaded = wh.load("فولاد")
    assert len(loaded) == 5
    # ذخیرهٔ افزایشی با یک ردیف هم‌تاریخ و یک ردیف جدید
    extra = _history(2, start="2026-01-05")
    extra.loc[0, "close"] = 999.0
    wh.save("فولاد", extra)
    loaded2 = wh.load("فولاد")
    assert len(loaded2) == 6
    assert loaded2.loc[loaded2["date"] == pd.Timestamp("2026-01-05"), "close"].iloc[0] == pytest.approx(999.0)
    assert wh.load("ناموجود").empty
    assert "فولاد" in wh.list_symbols()


# --------------------------------------------------------------------------- #
# هشدار                                                                      #
# --------------------------------------------------------------------------- #
def test_alert_engine_queue_lock_and_break():
    from alinvest_codal.alerts import AlertEngine, queue_alerts

    engine = AlertEngine(queue_alerts())
    snap1 = pd.DataFrame([{
        "inscode": "1", "symbol": "الف", "last_price": 1000, "adj_close": 990,
        "max_price_allowed": 1000, "min_price_allowed": 900,
        "order_book": [{"zmd": 500, "zmo": 0}],
    }])
    snap2 = pd.DataFrame([{
        "inscode": "1", "symbol": "الف", "last_price": 980, "adj_close": 990,
        "max_price_allowed": 1000, "min_price_allowed": 900,
        "order_book": [{"zmd": 0, "zmo": 0}],
    }])
    a1 = engine.evaluate(snap1)
    a2 = engine.evaluate(snap2)
    assert [a.rule for a in a1] == ["BUY_QUEUE_LOCKED"]
    assert [a.rule for a in a2] == ["BUY_QUEUE_BROKEN"]
    # قاعدهٔ once: ارزیابی دوبارهٔ همان اسنپ‌شات هشدار تکراری نمی‌دهد
    engine2 = AlertEngine(queue_alerts())
    assert len(engine2.evaluate(snap1)) == 1
    assert len(engine2.evaluate(snap1)) == 0


# --------------------------------------------------------------------------- #
# بنیادی جدید + CLI + سازگاری کلی                                            #
# --------------------------------------------------------------------------- #
def test_fundamental_v22():
    from alinvest_codal.fundamental import cash_flow_ratios, dupont_decomposition, earnings_quality

    eq = earnings_quality(operating_cash_flow=150.0, net_income=100.0, total_assets=1000.0, revenue=500.0)
    assert eq["cash_conversion"] == pytest.approx(1.5)
    assert eq["roa_pct"] == pytest.approx(10.0)
    assert earnings_quality()["cash_conversion"] is None

    cf = cash_flow_ratios(operating_cash_flow=200.0, total_debt=1000.0, interest_expense=50.0, capex=80.0)
    assert cf["free_cash_flow"] == pytest.approx(120.0)
    assert cf["debt_coverage"] == pytest.approx(0.2)

    dup = dupont_decomposition(net_income=100.0, revenue=1000.0, total_assets=2000.0, equity=500.0)
    assert dup["roe_pct"] == pytest.approx(20.0)


def test_cli_parser_and_version(capsys):
    from alinvest_codal.cli import build_parser, main

    parser = build_parser()
    args = parser.parse_args(["history", "فولاد", "--adjust", "gap"])
    assert args.command == "history" and args.adjust == "gap"
    assert main(["version"]) == 0
    out = capsys.readouterr().out.strip()
    assert out == "2.6.0"


def test_package_v22_exports():
    import alinvest_codal as pkg

    assert pkg.__version__ == "2.6.0"
    for name in ("adjust", "quality", "events", "backtest", "warehouse", "alerts",
                 "apply_full_adjustment", "validate_history", "quality_score",
                 "build_event_calendar", "run_backtest", "BacktestConfig",
                 "DataWarehouse", "AlertEngine", "queue_alerts",
                 "earnings_quality", "dupont_decomposition",
                 "compute_money_flow", "MarketWatcher", "get_market_watch_json",
                 "income_statement", "tsetmc", "quant", "stream"):
        assert hasattr(pkg, name), name
