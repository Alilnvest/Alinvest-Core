"""کندل‌های درون‌روزی (دقیقه‌ای) از ریزمعاملات TSETMC.

ریزمعاملات (tick) با ``tsetmc.get_trade_details``/``get_trade_intraday``
گرفته و اینجا به کندل OHLCV با بازهٔ دلخواه (۱، ۵، ۱۵، ۳۰ دقیقه یا ۱ ساعت)
تجمیع می‌شوند. برخلاف سابقهٔ روزانه، دادهٔ درون‌روزی فقط برای روزهای
اخیر در دسترس است و خارج از ساعت بازار ریزمعاملات امروز ممکن است خالی
باشد — در این حالت DataFrame خالی با ستون‌های استاندارد برمی‌گردد،
دادهٔ ساختگی ساخته نمی‌شود.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

__all__ = ["ticks_to_candles", "get_intraday_candles", "CANDLE_COLUMNS"]

CANDLE_COLUMNS = ["datetime", "open", "high", "low", "close", "volume", "count", "source", "fetched_at"]

_FREQ = {"30s": "30s", "1m": "1min", "5m": "5min", "10m": "10min",
         "15m": "15min", "30m": "30min", "1h": "1h"}


def ticks_to_candles(ticks: pd.DataFrame | None, *, timeframe: str = "5m") -> pd.DataFrame:
    """تجمیع ریزمعاملات (ستون‌های datetime/price/volume/count) به کندل OHLCV.

    ``timeframe`` یکی از ``30s, 1m, 5m, 10m, 15m, 30m, 1h`` است. بازه‌های
    خالی (بدون معامله) در خروجی نمی‌آیند.
    """
    if timeframe not in _FREQ:
        raise ValueError(f"timeframe نامعتبر: {timeframe!r} (مجاز: {sorted(_FREQ)})")
    if ticks is None or ticks.empty or "datetime" not in ticks.columns or "price" not in ticks.columns:
        return pd.DataFrame(columns=CANDLE_COLUMNS)
    work = ticks.copy()
    work["datetime"] = pd.to_datetime(work["datetime"], errors="coerce")
    work = work.dropna(subset=["datetime"])
    if work.empty:
        return pd.DataFrame(columns=CANDLE_COLUMNS)
    work = work.sort_values("datetime", kind="mergesort")
    price = pd.to_numeric(work["price"], errors="coerce")
    work = work[price.notna() & (price > 0)]
    if work.empty:
        return pd.DataFrame(columns=CANDLE_COLUMNS)
    grouped = work.set_index("datetime").resample(_FREQ[timeframe])
    out = pd.DataFrame({
        "open": grouped["price"].first(),
        "high": grouped["price"].max(),
        "low": grouped["price"].min(),
        "close": grouped["price"].last(),
        "volume": grouped["volume"].sum() if "volume" in work.columns else pd.Series(0.0, index=grouped.size().index),
        "count": grouped["count"].sum() if "count" in work.columns else grouped.size(),
    })
    out = out.dropna(subset=["open"]).reset_index()
    if "source" in work.columns:
        out["source"] = str(work["source"].iloc[-1])
    if "fetched_at" in work.columns:
        out["fetched_at"] = str(work["fetched_at"].iloc[-1])
    return out[CANDLE_COLUMNS] if set(CANDLE_COLUMNS) <= set(out.columns) else out


def get_intraday_candles(symbol: str, *, date: Any = None, timeframe: str = "5m",
                         use_cache: bool = True) -> pd.DataFrame:
    """کندل‌های دقیقه‌ای یک نماد برای یک روز معاملاتی.

    ریزمعاملات روز با ``get_trade_details`` گرفته و با ``ticks_to_candles``
    تجمیع می‌شوند. اگر ``date`` داده نشود، آخرین روز معاملاتی‌ای که
    ریزمعامله دارد استفاده می‌شود (walk-back داخلی get_trade_details).
    """
    from . import tsetmc as _ts

    ticks = _ts.get_trade_details(symbol, date=date, use_cache=use_cache)
    return ticks_to_candles(ticks, timeframe=timeframe)
