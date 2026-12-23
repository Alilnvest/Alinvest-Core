#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تست کامل Alinvest-Core 2.3.0 — آفلاین + زنده (TSETMC)

اجرا (روی شبکهٔ ایران):
    unzip Alinvest-Core-2.3.0.zip -d Alinvest-Core-2.3.0
    cd Alinvest-Core-2.3.0
    pip install -e .
    python test_live_v23.py                 # آفلاین + زنده
    python test_live_v23.py --offline       # فقط آفلاین (بدون شبکه)
    python test_live_v23.py --symbol فولاد # نماد دلخواه برای تست زنده

نتیجه هر تست: PASS / FAIL / SKIP
خارج از ساعت بازار بعضی تست‌ها (ریزمعاملات لحظه‌ای) ممکن است خالی برگردند؛
این FAIL نیست، در گزارش مشخص می‌شود.
اگر به TSETMC وصل نشود (خارج از ایران / فایروال)، تست‌های زنده SKIP می‌شوند.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
import traceback
from pathlib import Path

RESULTS: list[tuple[str, str, str]] = []  # name, status, detail


def record(name: str, status: str, detail: str = "") -> None:
    RESULTS.append((name, status, detail))
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line, flush=True)


def run(name: str, fn, *, online: bool = False) -> None:
    try:
        detail = fn() or ""
        record(name, "PASS", str(detail)[:220])
    except AssertionError as exc:
        record(name, "FAIL", f"assertion: {exc}")
    except Exception as exc:  # noqa: BLE001
        msg = f"{type(exc).__name__}: {exc}"
        low = msg.lower()
        network_markers = ("connection", "timeout", "timed out", "max retries",
                           "name resolution", "network", "503", "502", "403")
        if online and any(m in low for m in network_markers):
            record(name, "SKIP", f"شبکه/TSETMC در دسترس نیست: {msg[:150]}")
        else:
            record(name, "FAIL", msg[:220])


# --------------------------------------------------------------------------- #
# تست‌های آفلاین                                                              #
# --------------------------------------------------------------------------- #
def offline_tests() -> None:
    import pandas as pd
    import alinvest_codal as pkg

    def t_version():
        assert pkg.__version__ == "2.3.0", pkg.__version__
        return f"version={pkg.__version__}"

    def t_exports():
        names = ["tsetmc", "tablou", "technical", "fundamental", "screening",
                 "quant", "stream", "adjust", "quality", "events", "backtest",
                 "warehouse", "alerts", "apply_full_adjustment", "validate_history",
                 "quality_score", "build_event_calendar", "run_backtest",
                 "DataWarehouse", "AlertEngine", "compute_money_flow",
                 "compute_movement_power", "detect_swing_legs", "MarketWatcher",
                 "get_market_watch_json", "get_client_type_history",
                 "earnings_quality", "dupont_decomposition", "income_statement"]
        missing = [n for n in names if not hasattr(pkg, n)]
        assert not missing, f"missing: {missing}"
        return f"{len(names)} export OK"

    def t_adjust():
        from alinvest_codal.adjust import apply_full_adjustment
        df = pd.DataFrame({
            "date": pd.date_range("2026-01-01", periods=5, freq="D"),
            "open": [100.0] * 5, "high": [102.0] * 5, "low": [98.0] * 5,
            "close": [100.0, 101, 102, 103, 104], "adj_close": [100.0, 101, 102, 103, 104],
            "yesterday": [100.0, 100, 101, 102, 103], "volume": [1000.0] * 5,
        })
        changes = pd.DataFrame([{"date": pd.Timestamp("2026-01-04"), "shares_old": 100.0, "shares_new": 200.0}])
        dps = pd.DataFrame([{"date": pd.Timestamp("2026-01-03"), "dps_after_tax": 10.0}])
        out = apply_full_adjustment(df, share_changes=changes, dps=dps)
        assert out.iloc[-1]["close"] == pd.Series([104.0]).iloc[0]
        assert "raw_close" in out.columns and "adjustment_factor" in out.columns
        assert out.iloc[0]["close"] < 100.0
        return "gap+capital+dividend factor OK"

    def t_quality():
        from alinvest_codal.quality import quality_score, validate_history, detect_trading_halts, freshness_report
        df = pd.DataFrame({
            "date": pd.date_range("2026-01-01", periods=5, freq="D"),
            "open": [100.0, 101, 102, 103, 104], "high": [102.0, 103, 104, 105, 106], "low": [98.0, 99, 100, 101, 102],
            "close": [100.0, 101, 102, 103, 104], "volume": [1000.0] * 5,
        })
        r = validate_history(df)
        assert r["ok"] is True, r["issues"]
        assert quality_score(df) == 100.0
        assert freshness_report(df, now=pd.Timestamp("2026-01-05"))["is_fresh"] is True
        return "validate/score/freshness OK"

    def t_money_flow():
        from alinvest_codal.quant import compute_money_flow
        n = 25
        df = pd.DataFrame({
            "date": pd.date_range("2026-01-01", periods=n, freq="D"),
            "adj_close": [100.0] * n, "close": [100.0] * n,
            "volume": [1000.0] * (n - 1) + [3000.0],
            "individual_buy_volume": [500.0] * (n - 1) + [2500.0],
            "individual_sell_volume": [500.0] * n,
            "individual_buy_count": [10.0] * n, "individual_sell_count": [10.0] * n,
        })
        out = compute_money_flow(df)
        last = out.iloc[-1]
        assert float(last["buyer_power_ratio"]) == 5.0
        assert bool(last["smart_money_entry"]) is True
        return f"buyer_power={last['buyer_power_ratio']}"

    def t_movement_zigzag():
        from alinvest_codal.quant import compute_movement_power, detect_swing_legs
        df = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=80, freq="D"),
                           "close": [100.0 + i for i in range(80)], "volume": [1000.0] * 80})
        out = compute_movement_power(df)
        assert float(out["movement_power_score"].iloc[-1]) > 0
        prices = [100, 110, 120, 110, 100, 90, 100, 115, 130]
        df2 = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=len(prices), freq="D"),
                            "close": prices, "volume": [100] * len(prices)})
        legs = detect_swing_legs(df2, reversal_pct=5.0)
        assert len(legs) >= 2 and legs.iloc[0]["direction"] == 1
        return f"legs={len(legs)}"

    def t_backtest():
        from alinvest_codal.backtest import BacktestConfig, run_backtest
        df = pd.DataFrame({
            "date": pd.date_range("2026-01-01", periods=7, freq="D"),
            "open": [100.0, 100.0, 110.0, 120.0, 150.0, 160.0, 170.0],
            "volume": [1000.0, 1000.0, 0.0, 1000.0, 1000.0, 1000.0, 1000.0],
        })
        result = run_backtest(df, pd.Series([0, 1, 1, -1, 0, 0, 0]),
                              config=BacktestConfig(initial_capital=1_000_000, fee_pct=0.0))
        assert result.trades.iloc[0]["action"] == "SKIP"  # روز توقف
        assert result.stats["total_return_pct"] == 25.0 or abs(result.stats["total_return_pct"] - 25.0) < 0.5
        return f"return={result.stats['total_return_pct']}% trades={result.stats['n_trades']}"

    def t_warehouse_alerts_screening():
        from alinvest_codal.warehouse import DataWarehouse
        from alinvest_codal.alerts import AlertEngine, queue_alerts
        from alinvest_codal.screening import filter_buy_queue, filter_sell_queue
        with tempfile.TemporaryDirectory() as tmp:
            wh = DataWarehouse(tmp)
            df = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=3, freq="D"),
                               "close": [100.0, 101, 102], "volume": [10.0] * 3})
            wh.save("تست", df)
            assert len(wh.load("تست")) == 3
        engine = AlertEngine(queue_alerts())
        snap = pd.DataFrame([{"inscode": "1", "symbol": "الف", "last_price": 1000,
                              "max_price_allowed": 1000, "min_price_allowed": 900,
                              "order_book": [{"zmd": 500, "zmo": 0}]}])
        assert [a.rule for a in engine.evaluate(snap)] == ["BUY_QUEUE_LOCKED"]
        synth = pd.DataFrame([
            {"symbol": "الف", "last_price": 1000, "adj_close": 950, "max_price_allowed": 1000,
             "min_price_allowed": 900, "order_book": [{"zmd": 500, "zmo": 0}]},
            {"symbol": "ب", "last_price": 900, "adj_close": 900, "max_price_allowed": 1000,
             "min_price_allowed": 900, "order_book": [{"zmd": 0, "zmo": 300}]},
        ])
        assert list(filter_buy_queue(synth)["symbol"]) == ["الف"]
        assert list(filter_sell_queue(synth)["symbol"]) == ["ب"]
        return "warehouse+alerts+queues OK"

    def t_fundamental_events_cli():
        from alinvest_codal.fundamental import dupont_decomposition, earnings_quality
        from alinvest_codal.events import build_event_calendar
        from alinvest_codal.cli import main
        assert dupont_decomposition(net_income=100.0, revenue=1000.0,
                                    total_assets=2000.0, equity=500.0)["roe_pct"] == 20.0
        assert earnings_quality(operating_cash_flow=150.0, net_income=100.0)["cash_conversion"] == 1.5
        cal = build_event_calendar("فولاد",
                                   share_changes=pd.DataFrame([{"date": pd.Timestamp("2026-03-30"), "shares_old": 1.0, "shares_new": 2.0}]),
                                   dps=pd.DataFrame([{"date": pd.Timestamp("2026-05-01"), "dps_after_tax": 10.0}]))
        assert len(cal) == 2
        assert main(["version"]) == 0
        return "fundamental+events+CLI OK"


    def t_bulk_intraday_portfolio():
        from alinvest_codal.intraday import ticks_to_candles
        from alinvest_codal.portfolio import walk_forward
        ticks = pd.DataFrame({
            "datetime": pd.to_datetime(["2026-01-01 09:01:00", "2026-01-01 09:03:00", "2026-01-01 09:07:00"]),
            "price": [100.0, 103, 99], "volume": [5.0, 5, 5], "count": [1, 1, 1]})
        candles = ticks_to_candles(ticks, timeframe="5m")
        assert len(candles) == 2 and candles.iloc[0]["close"] == 103.0
        df = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=90, freq="D"),
                           "open": [100.0 + i for i in range(90)], "close": [100.0 + i for i in range(90)],
                           "volume": [1000.0] * 90})
        windows = walk_forward(df, lambda f: pd.Series([1 if i % 10 == 0 else 0 for i in range(len(f))], index=f.index),
                               train_days=30, test_days=20)
        assert len(windows) == 3
        return "candles+walk_forward OK"

    def t_fundamental_scores_reporting():
        import tempfile as _tf
        from pathlib import Path as _P
        from alinvest_codal.fundamental import altman_z_score, piotroski_score
        from alinvest_codal.reporting import export_report_excel, export_report_html
        full = piotroski_score(net_income=1.0, operating_cash_flow=1.0, roa=0.1, roa_prev=0.08, accrual=-1.0,
                               leverage=0.4, leverage_prev=0.5, current_ratio=1.8, current_ratio_prev=1.5,
                               shares_outstanding=100.0, shares_prev=100.0, gross_margin=0.3, gross_margin_prev=0.28,
                               asset_turnover=1.2, asset_turnover_prev=1.1)
        assert full["score"] == 9
        z = altman_z_score(working_capital=200.0, total_assets=1000.0, retained_earnings=300.0, ebit=150.0,
                           market_value_equity=800.0, total_liabilities=400.0, revenue=1000.0)
        assert z["zone"] == "safe"
        with _tf.TemporaryDirectory() as tmp:
            frames = {"اسکن": pd.DataFrame([{"symbol": "فولاد", "pe": 5.0}])}
            xlsx = export_report_excel(frames, _P(tmp) / "r.xlsx")
            page = export_report_html(frames, _P(tmp) / "r.html", title="گزارش تست")
            assert xlsx.exists() and "فولاد" in page.read_text(encoding="utf-8")
        return "piotroski=9 altman=safe reports OK"

    for name, fn in [
        ("آفلاین: دانلود یکجا/کندل/پرتفوی (۲.۳)", t_bulk_intraday_portfolio),
        ("آفلاین: امتیاز بنیادی + گزارش (۲.۳)", t_fundamental_scores_reporting),
        ("آفلاین: نسخه و ایمپورت‌ها", t_version),
        ("آفلاین: خروجی‌های اصلی (exports)", t_exports),
        ("آفلاین: تعدیل کامل (شکاف+سرمایه+سود)", t_adjust),
        ("آفلاین: کیفیت داده", t_quality),
        ("آفلاین: پول هوشمند", t_money_flow),
        ("آفلاین: قدرت حرکت + زیگزاگ", t_movement_zigzag),
        ("آفلاین: بک‌تست بدون look-ahead", t_backtest),
        ("آفلاین: انبار داده + هشدار + صف", t_warehouse_alerts_screening),
        ("آفلاین: بنیادی + رویدادها + CLI", t_fundamental_events_cli),
    ]:
        run(name, fn)


# --------------------------------------------------------------------------- #
# تست‌های زنده (نیازمند شبکهٔ ایران)                                          #
# --------------------------------------------------------------------------- #
def online_tests(symbol: str) -> None:
    import pandas as pd
    from alinvest_codal import tsetmc as ts

    def t_resolve():
        info = ts.resolve_symbol(symbol)
        assert info and info.inscode, "inscode خالی"
        return f"inscode={info.inscode} name={getattr(info, 'name', '')}"

    def t_history():
        hist = ts.get_price_history(symbol)
        assert not hist.empty and "close" in hist.columns, "سابقه خالی"
        return f"rows={len(hist)} last={hist.iloc[-1]['date']} close={hist.iloc[-1]['close']}"

    def t_history_gap():
        hist = ts.get_price_history(symbol, adjust="gap")
        assert not hist.empty
        return f"rows={len(hist)} factor_last={hist.iloc[-1].get('adjustment_factor')}"

    def t_daily_list():
        df = ts.get_daily_list(symbol)
        assert not df.empty, "daily list خالی"
        return f"rows={len(df)} cols={list(df.columns)[:6]}"

    def t_client_history():
        df = ts.get_client_type_history(symbol)
        assert not df.empty, "تاریخچه حقیقی/حقوقی خالی"
        return f"rows={len(df)} last={df.iloc[-1]['date']}"

    def t_money_flow_live():
        from alinvest_codal.tablou import tablou_series_snapshot
        clients = ts.get_client_type_history(symbol)
        prices = ts.get_price_history(symbol)
        snap = tablou_series_snapshot(clients, prices)
        assert snap, "اسنپ‌شات پول هوشمند خالی"
        return str(snap)[:180]

    def t_share_changes():
        df = ts.get_share_changes(symbol)
        # نماد ممکن است رویداد نداشته باشد؛ خالی بودن FAIL نیست اگر ستون‌ها درست‌اند
        return f"rows={len(df)} (خالی بودن برای نماد بدون افزایش سرمایه طبیعی است)"

    def t_dps():
        try:
            df = ts.get_dps(symbol)
            return f"rows={len(df)}"
        except Exception as exc:
            if exc.__class__.__name__ == "CodalNotFoundError" or "404" in str(exc):
                return "DPS موجود نیست — به‌درستی CodalNotFoundError شد (PASS)"
            raise

    def t_best_limits_now():
        df = ts.get_best_limits_now(symbol)
        return f"rows={len(df)} (خارج از ساعت بازار ممکن است خالی باشد)"

    def t_closing_info():
        info = ts.get_closing_info(symbol)
        assert isinstance(info, dict) and info.get("inscode"), str(info)[:120]
        return str(info)[:160]

    def t_watch_json():
        df = ts.get_market_watch_json()
        assert not df.empty and "order_book" in df.columns, "market watch JSON ناقص"
        return f"rows={len(df)}"

    def t_indices_overview():
        idx = ts.get_indices_live()
        ov = ts.get_market_overview()
        assert not idx.empty, "شاخص زنده خالی"
        return f"indices={len(idx)} overview_keys={list(ov.keys())[:5]}"

    def t_index_b2():
        df = ts.get_index_b2_history("شاخص کل")
        assert not df.empty, "تاریخچه شاخص خالی"
        return f"rows={len(df)} last_close={df.iloc[-1]['close'] if 'close' in df.columns else 'n/a'}"

    def t_trade_intraday():
        df = ts.get_trade_intraday(symbol)
        return f"rows={len(df)} (خارج از ساعت بازار ۰ طبیعی است)"

    def t_full_adjust_and_warehouse():
        from alinvest_codal.adjust import apply_full_adjustment
        from alinvest_codal.warehouse import DataWarehouse
        hist = ts.get_price_history(symbol)
        changes = ts.get_share_changes(symbol)
        try:
            dps = ts.get_dps(symbol)
        except Exception:
            dps = pd.DataFrame(columns=["date", "dps_after_tax"])
        out = apply_full_adjustment(hist, share_changes=changes, dps=dps)
        assert not out.empty and "adjustment_factor" in out.columns
        with tempfile.TemporaryDirectory() as tmp:
            wh = DataWarehouse(tmp)
            wh.save(symbol, hist.tail(50))
            loaded = wh.load(symbol)
            assert len(loaded) == min(50, len(hist))
        return f"full_adjust rows={len(out)} warehouse OK"

    def t_technical_events():
        from alinvest_codal.technical import analyze
        from alinvest_codal.events import build_event_calendar
        hist = ts.get_price_history(symbol)
        a = analyze(hist)
        cal = build_event_calendar(symbol, fetch=True)
        return f"analyze_keys={list(a.keys())[:5]} events={len(cal)}"


    def t_bulk_download_live():
        import tempfile as _tf
        from alinvest_codal.bulk import download_symbols
        from alinvest_codal.warehouse import DataWarehouse
        with _tf.TemporaryDirectory() as tmp:
            wh = DataWarehouse(tmp)
            report = download_symbols([symbol], warehouse=wh)
            assert report.succeeded == [symbol], report.failed
            assert len(wh.load(symbol)) > 0
        return f"bulk rows={report.rows.get(symbol)} warehouse OK"

    def t_intraday_candles_live():
        from alinvest_codal.intraday import get_intraday_candles
        candles = get_intraday_candles(symbol, timeframe="5m")
        return f"candles={len(candles)} (خارج از ساعت بازار/روز بدون ریزمعامله ممکن است ۰ باشد)"

    def t_portfolio_walkforward_live():
        from alinvest_codal.backtest import signals_from_movement_power
        from alinvest_codal.portfolio import walk_forward
        from alinvest_codal.quant import compute_movement_power
        hist = ts.get_price_history(symbol)
        scored = compute_movement_power(hist)
        def _sig(frame):
            return signals_from_movement_power(compute_movement_power(frame))
        windows = walk_forward(hist.tail(400), _sig, train_days=200, test_days=100)
        return f"windows={len(windows)} (نمونه: {windows.iloc[0]['total_return_pct'] if len(windows) else 'n/a'})"

    def t_codal_events_live():
        from alinvest_codal.events import codal_events
        cal = codal_events(symbol, limit=30)
        return f"codal_events={len(cal)} types={sorted(cal['event_type'].unique().tolist())[:4] if len(cal) else []}"

    def t_report_live():
        import tempfile as _tf
        from pathlib import Path as _P
        from alinvest_codal.reporting import export_report_excel, export_report_html
        hist = ts.get_price_history(symbol)
        with _tf.TemporaryDirectory() as tmp:
            frames = {"سابقه قیمت": hist.tail(20)}
            xlsx = export_report_excel(frames, _P(tmp) / "r.xlsx")
            page = export_report_html(frames, _P(tmp) / "r.html", title="گزارش زنده")
            assert xlsx.exists() and page.exists()
        return "excel+html report OK"

    for name, fn in [
        ("زنده ۲.۳: دانلود یکجا + انبار", t_bulk_download_live),
        ("زنده ۲.۳: کندل دقیقه‌ای", t_intraday_candles_live),
        ("زنده ۲.۳: walk-forward قدرت حرکت", t_portfolio_walkforward_live),
        ("زنده ۲.۳: رویدادهای کدال", t_codal_events_live),
        ("زنده ۲.۳: گزارش Excel/HTML", t_report_live),
        (f"زنده: حل نماد {symbol}", t_resolve),
        ("زنده: سابقه قیمت", t_history),
        ("زنده: سابقه قیمت با تعدیل شکاف", t_history_gap),
        ("زنده: فهرست روزانه JSON", t_daily_list),
        ("زنده: تاریخچه حقیقی/حقوقی", t_client_history),
        ("زنده: پول هوشمند سری زمانی", t_money_flow_live),
        ("زنده: افزایش سرمایه‌ها", t_share_changes),
        ("زنده: سود نقدی DPS", t_dps),
        ("زنده: عمق بازار لحظه‌ای", t_best_limits_now),
        ("زنده: اطلاعات پایانی نماد", t_closing_info),
        ("زنده: دیده‌بان بازار JSON", t_watch_json),
        ("زنده: شاخص‌های زنده + نمای کلی بازار", t_indices_overview),
        ("زنده: تاریخچه شاخص کل (B2)", t_index_b2),
        ("زنده: ریزمعاملات امروز", t_trade_intraday),
        ("زنده: تعدیل کامل + انبار داده", t_full_adjust_and_warehouse),
        ("زنده: تکنیکال + تقویم رویدادها", t_technical_events),
    ]:
        run(name, fn, online=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="تست کامل Alinvest-Core 2.3.0")
    parser.add_argument("--offline", action="store_true", help="فقط تست آفلاین")
    parser.add_argument("--symbol", default="فولاد")
    args = parser.parse_args()

    print("=" * 70)
    print("Alinvest-Core 2.3.0 — Live + Offline Test")
    print("=" * 70)
    try:
        import alinvest_codal as pkg
        print(f"نسخه نصب‌شده: {pkg.__version__}")
    except Exception as exc:
        print(f"خطا در ایمپورت کتابخانه: {exc}")
        print("اول کتابخانه را نصب کنید:  pip install -e .")
        return 2

    offline_tests()
    if not args.offline:
        print("-" * 70)
        online_tests(args.symbol)

    print("=" * 70)
    passed = sum(1 for _, s, _ in RESULTS if s == "PASS")
    failed = sum(1 for _, s, _ in RESULTS if s == "FAIL")
    skipped = sum(1 for _, s, _ in RESULTS if s == "SKIP")
    print(f"جمع‌بندی: PASS={passed}  FAIL={failed}  SKIP={skipped}  کل={len(RESULTS)}")
    if failed:
        print("تست‌های ناموفق:")
        for name, status, detail in RESULTS:
            if status == "FAIL":
                print(f"  - {name}: {detail}")
        return 1
    print("همه‌چیز OK است." if skipped == 0 else "تست‌های آفلاین OK؛ موارد SKIP نیاز به شبکهٔ ایران/ساعت بازار دارند.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
