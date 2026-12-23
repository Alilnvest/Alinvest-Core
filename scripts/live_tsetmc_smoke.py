#!/usr/bin/env python3
"""تست زندهٔ ماژول TSETMC نسخهٔ ۲.۰ — اجرا روی اینترنت ایران:

    python3 scripts/live_tsetmc_smoke.py [--symbol فولاد]

هر بخش نتیجه را چاپ می‌کند؛ خطای یک بخش مانع بخش‌های بعدی نمی‌شود.
"""
from __future__ import annotations

import argparse
import sys
import traceback

sys.path.insert(0, "src")

from alinvest_codal import screening, tablou, technical, tsetmc  # noqa: E402


def step(title, fn):
    print("\n" + "=" * 70)
    print(title)
    try:
        result = fn()
        print("  OK ->", result)
        return result
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        print("  FAILED (ادامه می‌دهیم...)")
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", default="فولاد")
    args = ap.parse_args()
    sym = args.symbol

    info = step(f"resolve_symbol({sym})", lambda: tsetmc.resolve_symbol(sym))
    step("last_trade_day()", lambda: tsetmc.last_trade_day())
    step("get_instrument_info()", lambda: tsetmc.get_instrument_info(sym))
    hist = step("get_price_history() -> آخرین ۳ ردیف", lambda: tsetmc.get_price_history(sym).tail(3))
    if hist is not None:
        step("technical.analyze()", lambda: technical.analyze(tsetmc.get_price_history(sym)))
    step("get_index_history(شاخص کل) -> آخرین ۳ ردیف",
         lambda: tsetmc.get_index_history("شاخص کل").tail(3))
    step("get_orderbook() -> سرستون‌ها و ۳ ردیف اول",
         lambda: tsetmc.get_orderbook(sym).head(3))
    step("get_trade_details(15m) -> ۳ ردیف اول",
         lambda: tsetmc.get_trade_details(sym, timeframe="15m").head(3))
    step("get_shareholders() -> ۳ ردیف اول", lambda: tsetmc.get_shareholders(sym).head(3))
    ct = step("get_client_types()", lambda: tsetmc.get_client_types(sym))
    if ct is not None:
        step("tablou.buying_power()", lambda: tablou.buying_power(ct).iloc[0].to_dict())
    watch = step("get_market_watch() -> تعداد نمادها", lambda: len(tsetmc.get_market_watch()))
    step("get_key_stats() -> تعداد نمادها", lambda: len(tsetmc.get_key_stats()))
    if watch:
        step("scan_market(max_pe=8) -> خلاصه", lambda: screening.summarize_scan(screening.scan_market(max_pe=8)))
    print("\nتمام شد.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
