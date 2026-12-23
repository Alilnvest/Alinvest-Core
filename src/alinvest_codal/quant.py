"""تحلیل کوانت: پول هوشمند، قدرت حرکت چندبازه‌ای و لگ‌های زیگزاگ.

همهٔ فرمول‌ها شفاف و در docstring مستند شده‌اند. ورودی‌ها خروجی‌های
``tsetmc.get_client_type_history`` و ``tsetmc.get_daily_list`` هستند و
می‌توان هر DataFrame مشابهی را آفلاین هم داد. دادهٔ ناموجود یعنی ``NaN``،
هرگز صفر ساختگی.
"""
from __future__ import annotations

import math
from typing import Any

import pandas as pd

__all__ = [
    "compute_money_flow",
    "compute_movement_power",
    "detect_swing_legs",
    "LEG_COLUMNS",
]

_EPS = 1e-12


def _num(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        raise KeyError(f"ستون «{col}» در دادهٔ ورودی نیست")
    return pd.to_numeric(df[col], errors="coerce")


def compute_money_flow(frame: pd.DataFrame, *, vol_window: int = 20,
                       entry_vol_ratio: float = 1.8,
                       entry_power_ratio: float = 1.5,
                       exit_power_ratio: float = 0.67) -> pd.DataFrame:
    """پول هوشمند و جریان پول حقیقی روی سری زمانی تاریخچهٔ حقیقی/حقوقی.

    ستون‌های خروجی (همه با فرمول شفاف):
      * ``real_buy_per_capita`` = حجم خرید حقیقی × قیمت پایانی ÷ تعداد خریدار حقیقی (ریال)
      * ``real_sell_per_capita`` = مشابه برای فروش (ریال)؛ نسخه‌های ``_m`` میلیون تومان‌اند
      * ``buyer_power_ratio`` = سرانهٔ خرید ÷ سرانهٔ فروش حقیقی
      * ``net_real_value`` = (حجم خرید − حجم فروش حقیقی) × قیمت پایانی (ریال)
      * ``ownership_change_pct`` = حجم خالص حقیقی ÷ کل حجم × ۱۰۰ (درصد تغییر مالکیت)
      * ``close_vs_final_pct`` = (آخرین قیمت − پایانی) ÷ پایانی × ۱۰۰
      * ``vol_ratio`` = حجم ÷ میانگین متحرک ``vol_window`` روزهٔ حجم
      * ``smart_money_entry``: هم‌زمان ``vol_ratio ≥ entry_vol_ratio`` و
        ``buyer_power_ratio ≥ entry_power_ratio`` و ``net_real_value > 0`` و
        ``close ≥ final_price``
      * ``smart_money_exit``: قرینهٔ خروج با ``buyer_power_ratio ≤ exit_power_ratio``

    ستون‌های لازم ورودی: ``adj_close`` (پایانی)، ``close`` (آخرین قیمت)،
    ``volume`` و چهار ستون حجم/تعداد حقیقی. اگر تعداد خریدار/فروشنده صفر
    باشد سرانه ``NaN`` می‌ماند (نه صفر ساختگی).
    """
    if int(vol_window) < 1:
        raise ValueError("vol_window باید حداقل ۱ باشد")
    required = ("adj_close", "close", "volume", "individual_buy_volume",
                "individual_sell_volume", "individual_buy_count", "individual_sell_count")
    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise KeyError(f"ستون‌های لازم برای پول هوشمند نیست: {missing}")

    out = frame.copy()
    final_price = _num(out, "adj_close")
    close = _num(out, "close")
    volume = _num(out, "volume")
    buy_vol = _num(out, "individual_buy_volume")
    sell_vol = _num(out, "individual_sell_volume")
    buy_cnt = _num(out, "individual_buy_count")
    sell_cnt = _num(out, "individual_sell_count")

    buy_cnt_safe = buy_cnt.where(buy_cnt > 0)
    sell_cnt_safe = sell_cnt.where(sell_cnt > 0)
    real_buy = buy_vol * final_price / buy_cnt_safe
    real_sell = sell_vol * final_price / sell_cnt_safe
    buyer_power = (real_buy / real_sell.where(real_sell > 0))
    net_value = (buy_vol - sell_vol) * final_price
    ownership = (buy_vol - sell_vol) / volume.where(volume > 0) * 100.0
    close_vs_final = (close - final_price) / final_price.where(final_price > 0) * 100.0
    rolling_vol = volume.rolling(int(vol_window), min_periods=1).mean()
    vol_ratio = volume / rolling_vol.where(rolling_vol > 0)

    out["real_buy_per_capita"] = real_buy
    out["real_buy_per_capita_m"] = real_buy / 1e7
    out["real_sell_per_capita"] = real_sell
    out["real_sell_per_capita_m"] = real_sell / 1e7
    out["buyer_power_ratio"] = buyer_power
    out["net_real_value"] = net_value
    out["ownership_change_pct"] = ownership
    out["close_vs_final_pct"] = close_vs_final
    out["vol_ratio"] = vol_ratio
    out["smart_money_entry"] = (
        (vol_ratio >= float(entry_vol_ratio))
        & (buyer_power >= float(entry_power_ratio))
        & (net_value > 0)
        & (close >= final_price)
    ).fillna(False)
    out["smart_money_exit"] = (
        (vol_ratio >= float(entry_vol_ratio))
        & (buyer_power <= float(exit_power_ratio))
        & (net_value < 0)
        & (close <= final_price)
    ).fillna(False)
    return out


def _signed_efficiency_ratio(close: pd.Series, window: int) -> pd.Series:
    change = close - close.shift(int(window))
    path = close.diff().abs().rolling(int(window), min_periods=1).sum()
    ratio = change.abs() / path.where(path > _EPS)
    return (ratio * change.apply(lambda v: 1.0 if v > 0 else (-1.0 if v < 0 else 0.0)))


def compute_movement_power(frame: pd.DataFrame, *, windows: tuple[int, ...] = (5, 20, 60),
                           use_buyer_power: bool = True) -> pd.DataFrame:
    """قدرت حرکت چندبازه‌ای با نسبت کارایی علامت‌دار کافمن (بازهٔ ۱۰۰- تا ۱۰۰+).

    برای هر پنجره ``w``:
    ``er_w = sign(close − close.shift(w)) × |close − close.shift(w)| ÷ Σ|Δclose| (w روز)``
    امتیاز پایه میانگین وزنی است (با دقیقاً سه پنجره: وزن‌های ۰٫۵/۰٫۳/۰٫۲)،
    بعد در عامل حجم (حجم ÷ میانگین حجم کوتاه‌ترین پنجره، برش‌خورده در
    [۰٫۵، ۲]) و — اگر ستون ``buyer_power_ratio`` باشد — در عامل قدرت خریدار
    (برش [۰٫۵، ۳] تقسیم بر ۱٫۵، برش در [۰٫۵، ۱٫۵]) ضرب و در ۱۰۰ ضرب می‌شود.
    ستون‌های ``er_<w>`` و ``movement_power_score`` به خروجی اضافه می‌شوند.
    """
    if not windows or any(int(w) < 1 for w in windows):
        raise ValueError("windows باید حداقل یک پنجرهٔ مثبت داشته باشد")
    if "close" not in frame.columns:
        raise KeyError("ستون «close» در دادهٔ ورودی نیست")
    out = frame.copy()
    close = pd.to_numeric(out["close"], errors="coerce")
    if out.empty:
        for w in windows:
            out[f"er_{w}"] = pd.Series(dtype="float64")
        out["movement_power_score"] = pd.Series(dtype="float64")
        return out

    weights = [0.5, 0.3, 0.2] if len(windows) == 3 else [1.0 / len(windows)] * len(windows)
    score = pd.Series(0.0, index=out.index, dtype="float64")
    for window, weight in zip(windows, weights, strict=True):
        signed = _signed_efficiency_ratio(close, int(window))
        out[f"er_{window}"] = signed
        score = score + signed.fillna(0.0) * float(weight)

    shortest = min(int(w) for w in windows)
    if "volume" in out.columns:
        volume = pd.to_numeric(out["volume"], errors="coerce")
        rolling_vol = volume.rolling(shortest, min_periods=1).mean()
        volume_factor = (volume / rolling_vol.where(rolling_vol > 0)).fillna(1.0).clip(0.5, 2.0)
    else:
        volume_factor = pd.Series(1.0, index=out.index, dtype="float64")

    if use_buyer_power and "buyer_power_ratio" in out.columns:
        buyer = pd.to_numeric(out["buyer_power_ratio"], errors="coerce").fillna(1.0).clip(0.5, 3.0) / 1.5
        buyer_factor = buyer.clip(0.5, 1.5)
    else:
        buyer_factor = pd.Series(1.0, index=out.index, dtype="float64")

    out["movement_power_score"] = (score * 100.0 * volume_factor * buyer_factor).clip(-100.0, 100.0)
    return out


LEG_COLUMNS = ["leg_id", "direction", "start_date", "end_date", "start_price",
               "end_price", "leg_return_pct", "leg_bars", "leg_velocity",
               "avg_volume", "leg_volume_expansion"]


def _zigzag(prices: list[float], threshold: float) -> list[tuple[int, float]]:
    """پیوت‌های متناوب زیگزاگ درصدی؛ آخرین لگ فعال هم همیشه برمی‌گردد."""
    n = len(prices)
    if n == 0:
        return []
    if n == 1:
        return [(0, float(prices[0]))]
    pivots: list[tuple[int, float]] = [(0, float(prices[0]))]
    direction = 0
    anchor = float(prices[0])
    extreme_index, extreme_price = 0, float(prices[0])
    for index in range(1, n):
        price = float(prices[index])
        if direction == 0:
            if price >= anchor * (1.0 + threshold):
                direction, extreme_index, extreme_price = 1, index, price
            elif price <= anchor * (1.0 - threshold):
                direction, extreme_index, extreme_price = -1, index, price
        elif direction == 1:
            if price > extreme_price:
                extreme_index, extreme_price = index, price
            elif price <= extreme_price * (1.0 - threshold):
                pivots.append((extreme_index, extreme_price))
                direction, extreme_index, extreme_price = -1, index, price
        else:
            if price < extreme_price:
                extreme_index, extreme_price = index, price
            elif price >= extreme_price * (1.0 + threshold):
                pivots.append((extreme_index, extreme_price))
                direction, extreme_index, extreme_price = 1, index, price
    if direction == 0:
        if pivots[-1][0] != n - 1:
            pivots.append((n - 1, float(prices[-1])))
    else:
        if extreme_index != pivots[-1][0]:
            pivots.append((extreme_index, extreme_price))
        if pivots[-1][0] != n - 1:
            pivots.append((n - 1, float(prices[-1])))
    cleaned: list[tuple[int, float]] = []
    for index, price in pivots:
        if cleaned and index <= cleaned[-1][0]:
            continue
        cleaned.append((index, price))
    return cleaned


def detect_swing_legs(frame: pd.DataFrame, *, reversal_pct: float = 5.0,
                      price_col: str = "close") -> pd.DataFrame:
    """تشخیص لگ‌های حرکتی (صعودی/نزولی) با زیگزاگ درصدی روی قیمت پایانی/آخرین.

    خروجی برای هر لگ: ``leg_id, direction (1/-1), start/end_date, start/end_price,
    leg_return_pct, leg_bars, leg_velocity (=بازده÷تعداد کندل), avg_volume,
    leg_volume_expansion (=میانگین حجم لگ ÷ لگ قبلی؛ لگ اول NaN)``.
    ستون ``date`` و ``volume`` اختیاری‌اند؛ بدون تاریخ از ایندکس موقعیتی استفاده می‌شود.
    """
    if float(reversal_pct) <= 0:
        raise ValueError("reversal_pct باید مثبت باشد")
    if frame is None or frame.empty:
        return pd.DataFrame(columns=LEG_COLUMNS)
    if price_col not in frame.columns:
        raise KeyError(f"ستون «{price_col}» در دادهٔ ورودی نیست")
    # ردیف‌های با قیمت ناموجود حذف می‌شوند (صفر ساختگی ساخته نمی‌شود)
    valid = frame[pd.to_numeric(frame[price_col], errors="coerce").notna()].reset_index(drop=True)
    if valid.empty:
        return pd.DataFrame(columns=LEG_COLUMNS)
    closes = pd.to_numeric(valid[price_col], errors="coerce").tolist()
    closes = [float(c) for c in closes]
    dates = valid["date"].tolist() if "date" in valid.columns else list(range(len(valid)))
    volumes = (pd.to_numeric(valid["volume"], errors="coerce").fillna(0.0).tolist()
               if "volume" in valid.columns else [0.0] * len(valid))
    pivots = _zigzag(closes, float(reversal_pct) / 100.0)
    legs: list[dict[str, Any]] = []
    for leg_id in range(1, len(pivots)):
        s_idx, s_price = pivots[leg_id - 1]
        e_idx, e_price = pivots[leg_id]
        if e_idx <= s_idx:
            continue
        bars = e_idx - s_idx
        ret = ((e_price / s_price) - 1.0) * 100.0 if s_price else 0.0
        segment = volumes[s_idx:e_idx + 1]
        avg_vol = float(sum(segment) / len(segment)) if segment else 0.0
        legs.append({
            "leg_id": leg_id,
            "direction": 1 if e_price >= s_price else -1,
            "start_date": dates[s_idx], "end_date": dates[e_idx],
            "start_price": float(s_price), "end_price": float(e_price),
            "leg_return_pct": float(ret), "leg_bars": int(bars),
            "leg_velocity": float(ret) / max(bars, 1),
            "avg_volume": avg_vol, "leg_volume_expansion": float("nan"),
        })
    for i in range(1, len(legs)):
        prev = float(legs[i - 1]["avg_volume"])
        if prev > 0:
            legs[i]["leg_volume_expansion"] = float(legs[i]["avg_volume"]) / prev
    if not legs:
        return pd.DataFrame(columns=LEG_COLUMNS)
    return pd.DataFrame(legs, columns=LEG_COLUMNS)
