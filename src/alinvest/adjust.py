"""تعدیل کامل قیمت — شکاف، افزایش سرمایه و سود نقدی در یک عامل واحد.

دو تابع قبلی (``apply_gap_adjustment`` و ``apply_capital_adjustment`` در
ماژول tsetmc) بدون تغییر باقی می‌مانند؛ این ماژول لایهٔ کامل‌تری روی آن‌ها
می‌سازد: عامل تعدیل ترکیبیِ هر سه رویداد (شکاف قیمت، افزایش سرمایه و
سود نقدی) به‌صورت رو به عقب محاسبه می‌شود تا نمودار و بازده‌ها روی یک
مقیاس پیوسته قرار بگیرند.

- شکاف: نسبت ``yesterday[t] / adj_close[t-1]`` (قیمت دیروز امروز ÷ قیمت
  پایانی دیروز) — همان منطق ``apply_gap_adjustment``.
- افزایش سرمایه: نسبت ``shares_old / shares_new`` برای روزهای قبل از رویداد.
- سود نقدی: برای روز قبل از رویداد DPS، عامل ``1 - dps/adj_close[t-1]``
  (بازده نقدی از قیمت پایانی روز قبل کسر می‌شود)؛ اگر قیمت روز قبل نباشد
  آن رویداد رد می‌شود، صفر ساختگی ساخته نمی‌شود.

خروجی: ستون‌های قیمت تعدیل‌شده با پیشوند ``adj_`` در کنار ستون‌های خام
دست‌نخورده، به‌علاوهٔ ``adjustment_factor``، ``gap_factor``،
``capital_factor`` و ``dividend_factor`` برای شفافیت کامل محاسبه.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

__all__ = [
    "apply_full_adjustment",
    "adjustment_factors",
    "PRICE_COLUMNS",
]

PRICE_COLUMNS = ("open", "high", "low", "close", "adj_close", "yesterday")
"""ستون‌های قیمتی که در تعدیل مقیاس می‌شوند (حجم و ارزش دست نمی‌خورند)."""


def _numeric(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series([pd.NA] * len(df), index=df.index, dtype="Float64")
    return pd.to_numeric(df[col], errors="coerce")


def _event_factors(dates: pd.Series, events: pd.DataFrame | None, kind: str,
                   ref_price: pd.Series) -> pd.Series:
    """عامل رویدادمحور (افزایش سرمایه یا سود نقدی) به‌ازای هر ردیف."""
    factor = pd.Series(1.0, index=dates.index, dtype="float64")
    if events is None or events.empty or "date" not in events.columns:
        return factor
    ev_dates = pd.to_datetime(events["date"], errors="coerce")
    for ev_date, (_, event) in zip(ev_dates, events.iterrows()):
        if pd.isna(ev_date):
            continue
        mask = dates < ev_date
        if not mask.any():
            continue
        if kind == "capital":
            old = pd.to_numeric(pd.Series([event.get("shares_old")]), errors="coerce").iloc[0]
            new = pd.to_numeric(pd.Series([event.get("shares_new")]), errors="coerce").iloc[0]
            if pd.isna(old) or pd.isna(new) or old <= 0 or new <= 0:
                continue
            factor.loc[mask] = factor.loc[mask] * (float(old) / float(new))
        else:  # dividend
            dps = pd.to_numeric(pd.Series([event.get("dps_after_tax", event.get("dps"))]),
                                errors="coerce").iloc[0]
            if pd.isna(dps) or dps <= 0:
                continue
            # قیمت پایانی روز قبل از رویداد؛ بدون آن این رویداد قابل تعدیل نیست
            before = ref_price[dates < ev_date].dropna()
            before = before[before > 0]
            if before.empty:
                continue
            prev_price = float(before.iloc[-1])
            ratio = max(0.0, 1.0 - float(dps) / prev_price)
            if ratio <= 0:
                continue
            factor.loc[mask] = factor.loc[mask] * ratio
    return factor


def adjustment_factors(df: pd.DataFrame, *, share_changes: pd.DataFrame | None = None,
                       dps: pd.DataFrame | None = None) -> pd.DataFrame:
    """محاسبهٔ عامل‌های تعدیل (شکاف/سرمایه/سود) بدون تغییر ستون‌های قیمت.

    دادهٔ ورودی باید صعودی برحسب تاریخ باشد؛ در غیر این صورت برحسب ``date``
    مرتب می‌شود. خروجی هم‌تراز با ردیف‌های ورودی است (همان ایندکس).
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["adjustment_factor", "gap_factor",
                                     "capital_factor", "dividend_factor"])
    work = df.copy()
    if "date" in work.columns:
        work["_sort_date"] = pd.to_datetime(work["date"], errors="coerce")
        work = work.sort_values("_sort_date", kind="mergesort")
    dates = (pd.to_datetime(work["date"], errors="coerce") if "date" in work.columns
             else pd.Series(pd.NaT, index=work.index))
    adj_close = _numeric(work, "adj_close").astype("float64")
    yesterday = _numeric(work, "yesterday").astype("float64")

    # عامل شکاف رو به عقب (backward): برای هر روز نسبت قیمت دیروزِ فردا به
    # قیمت پایانی امروز؛ تجمعی از انتها.
    n = len(work)
    gap = [1.0] * n
    adj_vals = adj_close.tolist()
    yest_vals = yesterday.tolist()
    for i in range(n - 2, -1, -1):
        prev_final, current_prev = adj_vals[i], yest_vals[i + 1]
        ratio = 1.0
        if (prev_final is not None and current_prev is not None
                and pd.notna(prev_final) and pd.notna(current_prev)
                and prev_final > 0 and current_prev > 0):
            ratio = float(current_prev) / float(prev_final)
        gap[i] = gap[i + 1] * ratio
    gap_series = pd.Series(gap, index=work.index, dtype="float64")

    # «قیمت دیروز» TSETMC از قبل برای سود نقدی و افزایش سرمایه تعدیل شده است؛
    # اگر داده شکاف دارد، اعمال دوبارهٔ رویدادها تعدیل مضاعف می‌سازد.
    has_gap = any(abs(g - 1.0) > 1e-9 for g in gap)
    capital = _event_factors(dates, None if has_gap else share_changes, "capital", adj_close)
    dividend = _event_factors(dates, None if has_gap else dps, "dividend", adj_close)

    out = pd.DataFrame(index=work.index)
    out["gap_factor"] = gap_series
    out["capital_factor"] = capital
    out["dividend_factor"] = dividend
    out["adjustment_factor"] = gap_series * capital * dividend
    # بازگرداندن به ترتیب و ایندکس اصلی ورودی
    return out.reindex(df.index)


def apply_full_adjustment(df: pd.DataFrame, *, share_changes: pd.DataFrame | None = None,
                          dps: pd.DataFrame | None = None,
                          include_raw: bool = True) -> pd.DataFrame:
    """تعدیل کامل قیمت‌ها با عامل ترکیبی شکاف + افزایش سرمایه + سود نقدی.

    ستون‌های تعدیل‌شده با همان نام اصلی روی خروجی می‌نشینند و ستون‌های خام
    با پیشوند ``raw_`` نگه داشته می‌شوند (مگر ``include_raw=False``).
    ستون‌های ``adjustment_factor`` و عامل‌های جزئی هم اضافه می‌شوند.
    """
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()
    factors = adjustment_factors(df, share_changes=share_changes, dps=dps)
    total = factors["adjustment_factor"]
    out = df.copy()
    for col in PRICE_COLUMNS:
        if col in out.columns:
            if include_raw:
                out[f"raw_{col}"] = out[col]
            out[col] = pd.to_numeric(out[col], errors="coerce") * total
    for col in factors.columns:
        out[col] = factors[col]
    return out
