"""رابط خط فرمان — ``alinvest-core``.

دستورها:
- ``history SYMBOL``: سابقهٔ قیمت (با تعدیل اختیاری) به CSV یا چاپ خلاصه
- ``watch``: دیده‌بان بازار JSON و فیلترهای صف خرید/فروش/جهش تیک
- ``overview``: نمای کلی بازار و شاخص‌های زنده
- ``money-flow SYMBOL``: پول هوشمند و قدرت خریدار روی تاریخچهٔ حقیقی/حقوقی
- ``events SYMBOL``: تقویم رویدادهای شرکتی (افزایش سرمایه و سود نقدی)
- ``quality SYMBOL``: گزارش کیفیت دادهٔ سابقهٔ قیمت
- ``warehouse-save SYMBOL`` / ``warehouse-load SYMBOL``: انبار دادهٔ محلی
- ``backtest SYMBOL``: بک‌تست ساده روی سیگنال پول هوشمند

همهٔ دستورها روی شبکهٔ ایران به TSETMC وصل می‌شوند؛ خروجی پیش‌فرض خلاصهٔ
خوانا است و با ``--csv PATH`` دادهٔ کامل در فایل ذخیره می‌شود.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any


def _print_frame(df: Any, limit: int = 15) -> None:
    if df is None or len(df) == 0:
        print("داده‌ای نیست.")
        return
    head = df.tail(limit) if len(df) > limit else df
    print(head.to_string(index=False))


def _save_csv(df: Any, path: str | None) -> None:
    if path and df is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
        print(f"ذخیره شد: {path} ({len(df)} ردیف)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="alinvest-core",
                                     description="Alinvest-Core — ابزار خط فرمان بازار و کدال")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("history", help="سابقهٔ قیمت یک نماد")
    p.add_argument("symbol")
    p.add_argument("--adjust", choices=["none", "gap", "capital", "full"], default="none")
    p.add_argument("--csv", default=None)
    p.add_argument("--limit", type=int, default=15)

    sub.add_parser("watch", help="دیده‌بان بازار و فیلترهای صف")
    p = sub.add_parser("overview", help="نمای کلی بازار و شاخص‌های زنده")

    p = sub.add_parser("money-flow", help="پول هوشمند و قدرت خریدار یک نماد")
    p.add_argument("symbol")
    p.add_argument("--csv", default=None)

    p = sub.add_parser("events", help="تقویم رویدادهای شرکتی یک نماد")
    p.add_argument("symbol")
    p.add_argument("--csv", default=None)

    p = sub.add_parser("quality", help="گزارش کیفیت دادهٔ سابقهٔ قیمت")
    p.add_argument("symbol")

    p = sub.add_parser("warehouse-save", help="ذخیرهٔ سابقهٔ قیمت در انبار دادهٔ محلی")
    p.add_argument("symbol")
    p.add_argument("--root", default="./alinvest-data")
    p.add_argument("--adjust", choices=["none", "gap", "capital"], default="none")

    p = sub.add_parser("warehouse-load", help="خواندن سابقه از انبار دادهٔ محلی")
    p.add_argument("symbol")
    p.add_argument("--root", default="./alinvest-data")
    p.add_argument("--limit", type=int, default=15)

    p = sub.add_parser("backtest", help="بک‌تست سیگنال پول هوشمند یک نماد")
    p.add_argument("symbol")
    p.add_argument("--capital", type=float, default=100_000_000.0)
    p.add_argument("--fee-pct", type=float, default=0.0035)

    p = sub.add_parser("download", help="دانلود یکجای چند نماد (با انبار داده)")
    p.add_argument("symbols", nargs="+")
    p.add_argument("--root", default="./alinvest-data")
    p.add_argument("--adjust", choices=["none", "gap", "capital"], default="none")

    p = sub.add_parser("candles", help="کندل‌های دقیقه‌ای یک نماد")
    p.add_argument("symbol")
    p.add_argument("--timeframe", default="5m")
    p.add_argument("--csv", default=None)

    p = sub.add_parser("report", help="گزارش HTML از اسکن بازار")
    p.add_argument("--out", default="report.html")
    p.add_argument("--max-pe", type=float, default=None)

    p = sub.add_parser("doctor", help="بررسی سلامت کدال و TSETMC")
    p.add_argument("symbol", nargs="?", default="فولاد")

    p = sub.add_parser("summary", help="خلاصهٔ یک‌صفحه‌ای نماد")
    p.add_argument("symbol")
    p.add_argument("--consolidated", action="store_true")

    sub.add_parser("version", help="نمایش نسخهٔ کتابخانه")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from . import _version

    if args.command == "doctor":
        from . import doctor
        return doctor.report(doctor.run(args.symbol))

    if args.command == "summary":
        from .summary import format_summary, symbol_summary
        print(format_summary(symbol_summary(args.symbol, consolidated=args.consolidated)))
        return 0

    if args.command == "download":
        from .bulk import download_symbols
        from .warehouse import DataWarehouse
        wh = DataWarehouse(args.root)
        def _progress(sym, done, total):
            print(f"[{done}/{total}] {sym}", flush=True)
        report = download_symbols(list(args.symbols), adjust=args.adjust, warehouse=wh, on_progress=_progress)
        print("موفق:", report.succeeded)
        print("ناموفق:", report.failed)
        print("کل ردیف‌ها:", sum(report.rows.values()))
        return 0

    if args.command == "candles":
        from .intraday import get_intraday_candles
        candles = get_intraday_candles(args.symbol, timeframe=args.timeframe)
        _print_frame(candles, limit=20)
        _save_csv(candles, args.csv)
        return 0

    if args.command == "report":
        from .reporting import export_report_html
        from .screening import scan_market, summarize_scan
        scan = scan_market(max_pe=args.max_pe)
        path = export_report_html({"نتیجه اسکن": scan}, args.out,
                                  title="گزارش اسکن بازار", summary=summarize_scan(scan))
        print(f"گزارش ساخته شد: {path}")
        return 0

    if args.command == "version":
        print(_version.__version__)
        return 0

    from . import tsetmc as ts

    if args.command == "history":
        adjust = args.adjust
        if adjust == "full":
            from .adjust import apply_full_adjustment
            hist = ts.get_price_history(args.symbol)
            hist = apply_full_adjustment(
                hist,
                share_changes=ts.get_share_changes(args.symbol),
                dps=_safe_dps(args.symbol),
            )
        else:
            hist = ts.get_price_history(args.symbol, adjust=adjust)
        _print_frame(hist, limit=args.limit)
        _save_csv(hist, args.csv)
        return 0

    if args.command == "watch":
        from .screening import filter_buy_queue, filter_positive_tick_surge, filter_sell_queue
        watch = ts.get_market_watch_json()
        print(f"کل بازار: {len(watch)} نماد")
        print("\nصف خرید قفل‌شده:")
        _print_frame(filter_buy_queue(watch), limit=20)
        print("\nصف فروش قفل‌شده:")
        _print_frame(filter_sell_queue(watch), limit=20)
        print("\nجهش تیک مثبت (≥۱٫۵٪):")
        _print_frame(filter_positive_tick_surge(watch), limit=20)
        return 0

    if args.command == "overview":
        print(ts.get_market_overview())
        _print_frame(ts.get_indices_live(), limit=20)
        return 0

    if args.command == "money-flow":
        from .tablou import compute_money_flow_series, tablou_series_snapshot
        clients = ts.get_client_type_history(args.symbol)
        prices = ts.get_price_history(args.symbol)
        flow = compute_money_flow_series(clients, prices)
        print(tablou_series_snapshot(clients, prices))
        _print_frame(flow, limit=20)
        _save_csv(flow, args.csv)
        return 0

    if args.command == "events":
        from .events import build_event_calendar
        calendar = build_event_calendar(args.symbol, fetch=True)
        _print_frame(calendar, limit=50)
        _save_csv(calendar, args.csv)
        return 0

    if args.command == "quality":
        from .quality import freshness_report, quality_score, validate_history
        hist = ts.get_price_history(args.symbol)
        print(validate_history(hist))
        print("امتیاز کیفیت:", quality_score(hist))
        print("تازگی:", freshness_report(hist))
        return 0

    if args.command == "warehouse-save":
        from .warehouse import DataWarehouse
        wh = DataWarehouse(args.root)
        print(wh.update_from_tsetmc(args.symbol, adjust=args.adjust))
        return 0

    if args.command == "warehouse-load":
        from .warehouse import DataWarehouse
        wh = DataWarehouse(args.root)
        _print_frame(wh.load(args.symbol), limit=args.limit)
        return 0

    if args.command == "backtest":
        from .backtest import BacktestConfig, run_backtest, signals_from_money_flow
        from .tablou import compute_money_flow_series
        clients = ts.get_client_type_history(args.symbol)
        prices = ts.get_price_history(args.symbol)
        flow = compute_money_flow_series(clients, prices)
        merged = prices.merge(flow, on="date", how="left", suffixes=("", "_flow"))
        signals = signals_from_money_flow(merged)
        result = run_backtest(merged, signals,
                              config=BacktestConfig(initial_capital=args.capital, fee_pct=args.fee_pct),
                              price_col="open")
        print(result.stats)
        _print_frame(result.trades, limit=30)
        return 0

    return 0


def _safe_dps(symbol: str) -> Any:
    from . import tsetmc as ts
    try:
        return ts.get_dps(symbol)
    except Exception as exc:
        if exc.__class__.__name__ == "CodalNotFoundError" or "404" in str(exc):
            import pandas as pd
            return pd.DataFrame(columns=["date", "dps_after_tax"])
        raise


if __name__ == "__main__":
    sys.exit(main())
