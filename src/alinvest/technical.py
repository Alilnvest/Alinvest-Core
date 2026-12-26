"""تحلیل تکنیکال روی سابقهٔ قیمت (خروجی ``tsetmc.get_price_history``).

بدون وابستگی به TA-Lib (که روی Termux/ARM دردسرساز است)؛ همهٔ اندیکاتورها با
pandas خالص پیاده شده‌اند. ورودی باید ستون‌های ``open, high, low, close, volume``
و ``date`` داشته باشد. دادهٔ ناکافی هرگز صفرِ ساختگی تولید نمی‌کند؛ مقدار
ناموجود ``None``/``NaN`` می‌ماند.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

__all__ = [
    "sma", "ema", "rsi", "macd", "bollinger_bands", "atr",
    "stochastic", "adx", "trend_label", "support_resistance",
    "add_indicators", "analyze",
    "movement_power", "swing_legs",
]

_PRICE_COLS = ("open", "high", "low", "close")


def _series(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        raise ValueError(f"ستون «{col}» در دادهٔ ورودی نیست")
    return pd.to_numeric(df[col], errors="coerce")


def sma(df: pd.DataFrame, period: int = 20, col: str = "close") -> pd.Series:
    """میانگین متحرک سادهٔ ``period`` دوره‌ای روی ستون ``col``."""
    return _series(df, col).rolling(int(period), min_periods=1).mean()


def ema(df: pd.DataFrame, period: int = 12, col: str = "close") -> pd.Series:
    """میانگین متحرک نمایی با ضریب ``2/(period+1)`` (تنظیم استاندارد pandas)."""
    return _series(df, col).ewm(span=int(period), adjust=False, min_periods=1).mean()


def rsi(df: pd.DataFrame, period: int = 14, col: str = "close") -> pd.Series:
    """شاخص قدرت نسبی (RSI) به روش Wilder؛ خروجی در بازهٔ ۰ تا ۱۰۰."""
    close = _series(df, col)
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = gain.ewm(alpha=1.0 / int(period), adjust=False, min_periods=1).mean()
    avg_loss = loss.ewm(alpha=1.0 / int(period), adjust=False, min_periods=1).mean()
    with_gain = avg_gain.where(avg_loss != 0)
    rs = with_gain / avg_loss.replace(0.0, float("nan"))
    out = 100.0 - (100.0 / (1.0 + rs))
    out = out.where(avg_loss != 0, 100.0)
    out = out.where(~((avg_gain == 0) & (avg_loss == 0)))
    return out.astype(float)


def macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9,
         col: str = "close") -> pd.DataFrame:
    """MACD: خط MACD، خط سیگنال و هیستوگرام (EMA سریع − EMA کند)."""
    fast_ema = ema(df, fast, col)
    slow_ema = ema(df, slow, col)
    line = fast_ema - slow_ema
    sig = line.ewm(span=int(signal), adjust=False, min_periods=1).mean()
    return pd.DataFrame({"macd": line, "signal": sig, "histogram": line - sig},
                        index=df.index)


def bollinger_bands(df: pd.DataFrame, period: int = 20, mult: float = 2.0,
                    col: str = "close") -> pd.DataFrame:
    """باند بولینگر: میانگین + باند بالا/پایین (``mult`` انحراف معیار) و ``%b``."""
    mid = sma(df, period, col)
    std = _series(df, col).rolling(int(period), min_periods=1).std()
    upper = mid + float(mult) * std
    lower = mid - float(mult) * std
    width = (upper - lower).replace(0.0, float("nan"))
    pct_b = (_series(df, col) - lower) / width
    return pd.DataFrame({"middle": mid, "upper": upper, "lower": lower, "pct_b": pct_b},
                        index=df.index)


def _true_range(df: pd.DataFrame) -> pd.Series:
    high = _series(df, "high")
    low = _series(df, "low")
    prev_close = _series(df, "close").shift(1)
    tr = pd.concat([high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    return tr


def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """میانگین دامنهٔ واقعی (ATR) به روش Wilder."""
    return _true_range(df).ewm(alpha=1.0 / int(period), adjust=False, min_periods=1).mean()


def stochastic(df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
    """استوکاستیک: ``%K`` و ``%D`` (میانگین %K)."""
    high = _series(df, "high")
    low = _series(df, "low")
    close = _series(df, "close")
    ll = low.rolling(int(k_period), min_periods=1).min()
    hh = high.rolling(int(k_period), min_periods=1).max()
    denom = (hh - ll).replace(0.0, float("nan"))
    k = 100.0 * (close - ll) / denom
    d = k.rolling(int(d_period), min_periods=1).mean()
    return pd.DataFrame({"k": k, "d": d}, index=df.index)


def adx(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """شاخص جهت‌دار میانگین (ADX)؛ قدرت روند را در بازهٔ ۰ تا ۱۰۰ نشان می‌دهد."""
    high = _series(df, "high")
    low = _series(df, "low")
    close = _series(df, "close")
    up = high.diff()
    down = (-low.diff())
    plus_dm = up.where((up > down) & (up > 0), 0.0)
    minus_dm = down.where((down > up) & (down > 0), 0.0)
    alpha = 1.0 / int(period)
    tr_s = _true_range(df).ewm(alpha=alpha, adjust=False, min_periods=1).mean()
    nan = float("nan")
    plus_di = 100.0 * plus_dm.ewm(alpha=alpha, adjust=False, min_periods=1).mean() / tr_s.replace(0.0, nan)
    minus_di = 100.0 * minus_dm.ewm(alpha=alpha, adjust=False, min_periods=1).mean() / tr_s.replace(0.0, nan)
    dx = 100.0 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0.0, float("nan"))
    return dx.ewm(alpha=alpha, adjust=False, min_periods=1).mean().astype(float)


def trend_label(df: pd.DataFrame, *, fast: int = 20, slow: int = 50) -> str:
    """برچسب روند از تقاطع SMA سریع/کند: ``uptrend``، ``downtrend`` یا ``sideways``."""
    if df is None or len(df) < 2:
        return "sideways"
    fast_sma = sma(df, fast)
    slow_sma = sma(df, slow)
    f, s = fast_sma.iloc[-1], slow_sma.iloc[-1]
    if pd.isna(f) or pd.isna(s):
        return "sideways"
    if f > s:
        return "uptrend"
    if f < s:
        return "downtrend"
    return "sideways"


def support_resistance(df: pd.DataFrame, *, window: int = 20, col: str = "close") -> dict[str, Any]:
    """حمایت/مقاومت ساده از کمینه/بیشینهٔ ``window`` روز اخیر (به‌همراه قیمت پایانی)."""
    if df is None or df.empty:
        return {"support": None, "resistance": None, "last_close": None}
    series = _series(df, col).dropna()
    if series.empty:
        return {"support": None, "resistance": None, "last_close": None}
    tail = series.tail(max(1, int(window)))
    return {
        "support": float(tail.min()),
        "resistance": float(tail.max()),
        "last_close": float(series.iloc[-1]),
    }


def add_indicators(df: pd.DataFrame, *, rsi_period: int = 14,
                   macd_params: tuple[int, int, int] = (12, 26, 9),
                   bb_period: int = 20, atr_period: int = 14,
                   stoch_k: int = 14, stoch_d: int = 3, adx_period: int = 14,
                   sma_periods: tuple[int, ...] = (20, 50, 200),
                   ema_periods: tuple[int, ...] = (12, 26)) -> pd.DataFrame:
    """همهٔ اندیکاتورها را به‌صورت ستون به کپیِ DataFrame اضافه می‌کند."""
    out = df.copy()
    for p in sma_periods:
        out[f"sma_{p}"] = sma(out, p)
    for p in ema_periods:
        out[f"ema_{p}"] = ema(out, p)
    out[f"rsi_{rsi_period}"] = rsi(out, rsi_period)
    m = macd(out, *macd_params)
    out["macd"], out["macd_signal"], out["macd_histogram"] = m["macd"], m["signal"], m["histogram"]
    b = bollinger_bands(out, bb_period)
    out["bb_middle"], out["bb_upper"], out["bb_lower"], out["bb_pct_b"] = (
        b["middle"], b["upper"], b["lower"], b["pct_b"])
    out[f"atr_{atr_period}"] = atr(out, atr_period)
    st = stochastic(out, stoch_k, stoch_d)
    out["stoch_k"], out["stoch_d"] = st["k"], st["d"]
    out[f"adx_{adx_period}"] = adx(out, adx_period)
    return out


def analyze(df: pd.DataFrame, **kwargs: Any) -> dict[str, Any]:
    """خلاصهٔ تحلیلی آخرین ردیف: اندیکاتورها + روند + حمایت/مقاومت."""
    if df is None or df.empty:
        return {"trend": "sideways", "support_resistance": support_resistance(df)}
    enriched = add_indicators(df, **kwargs)
    last = enriched.iloc[-1]
    keys = [c for c in enriched.columns
            if c.startswith(("sma_", "ema_", "rsi_", "macd", "bb_", "atr_", "stoch_", "adx_"))]
    summary: dict[str, Any] = {k: (None if pd.isna(last.get(k)) else float(last.get(k))) for k in keys}
    summary["trend"] = trend_label(df)
    summary["support_resistance"] = support_resistance(df)
    if "date" in enriched.columns:
        summary["last_date"] = str(last.get("date"))
    return summary


def movement_power(df: pd.DataFrame, *, windows: tuple[int, ...] = (5, 20, 60),
                   use_buyer_power: bool = True) -> pd.DataFrame:
    """قدرت حرکت چندبازه‌ای (نسبت کارایی کافمن علامت‌دار، بازه ۱۰۰- تا ۱۰۰+).

    پیاده‌سازی در ``quant.compute_movement_power`` است؛ اینجا برای دسترسی
    یکجا از ماژول تکنیکال بازصادِر می‌شود.
    """
    from .quant import compute_movement_power
    return compute_movement_power(df, windows=windows, use_buyer_power=use_buyer_power)


def swing_legs(df: pd.DataFrame, *, reversal_pct: float = 5.0, price_col: str = "close") -> pd.DataFrame:
    """لگ‌های حرکتی زیگزاگ (جهت، بازده، سرعت و انبساط حجم هر لگ)؛ پیاده‌سازی در quant."""
    from .quant import detect_swing_legs
    return detect_swing_legs(df, reversal_pct=reversal_pct, price_col=price_col)
