"""لایهٔ کیفیت داده — اعتبارسنجی، تشخیص گپ و توقف، گزارش تازگی داده.

اصل ثابت کتابخانه در این ماژول هم رعایت می‌شود: دادهٔ ناموجود «ناموجود»
می‌ماند (``NaN``/``None``) و هرگز صفر ساختگی جایگزین آن نمی‌شود. توابع این
ماژول داده را تغییر نمی‌دهند (به‌جز افزودن ستون‌های تشخیصی در خروجی
``flag_price_anomalies``)؛ فقط کیفیت آن را گزارش می‌کنند.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

__all__ = [
    "validate_history",
    "flag_price_anomalies",
    "detect_trading_halts",
    "freshness_report",
    "quality_score",
]

REQUIRED_HISTORY_COLUMNS = ("date", "open", "high", "low", "close", "volume")
"""ستون‌های حداقلیِ لازم برای اینکه یک سابقهٔ قیمت معتبر تلقی شود."""


def validate_history(df: pd.DataFrame | None, *, require: tuple[str, ...] = REQUIRED_HISTORY_COLUMNS) -> dict[str, Any]:
    """اعتبارسنجی ساختاری سابقهٔ قیمت؛ گزارش دیکشنری، بدون پرتاب استثنا.

    موارد بررسی: ستون‌های لازم، خالی نبودن، یکتایی و صعودی بودن تاریخ،
    نبودِ قیمت ناموجود/صفر/منفی، و سازگاری OHLC (بیشینه ≥ کمینه و قیمت‌ها
    بین کمینه و بیشینه).
    """
    issues: list[str] = []
    if df is None or len(df) == 0:
        return {"ok": False, "rows": 0, "columns": [], "issues": ["داده خالی است"],
                "missing_columns": list(require), "null_counts": {},
                "duplicate_dates": 0, "sorted_ascending": True}
    missing = [c for c in require if c not in df.columns]
    if missing:
        issues.append(f"ستون‌های لازم نیستند: {missing}")
    report: dict[str, Any] = {
        "ok": False, "rows": int(len(df)), "columns": list(df.columns),
        "issues": issues, "missing_columns": missing,
        "null_counts": {str(c): int(df[c].isna().sum()) for c in df.columns},
        "duplicate_dates": 0, "sorted_ascending": True,
    }
    if "date" in df.columns:
        dates = pd.to_datetime(df["date"], errors="coerce")
        report["null_counts"]["date"] = int(dates.isna().sum())
        if dates.isna().any():
            issues.append("تاریخ نامعتبر/خالی وجود دارد")
        dup = int(dates.duplicated().sum())
        report["duplicate_dates"] = dup
        if dup:
            issues.append(f"{dup} تاریخ تکراری وجود دارد")
        valid_dates = dates.dropna()
        if not valid_dates.is_monotonic_increasing:
            report["sorted_ascending"] = False
            issues.append("داده برحسب تاریخ صعودی نیست")
    for col in ("open", "high", "low", "close"):
        if col in df.columns:
            vals = pd.to_numeric(df[col], errors="coerce")
            if (vals <= 0).any():
                issues.append(f"قیمت صفر/منفی در ستون {col} وجود دارد")
            if vals.isna().any():
                issues.append(f"قیمت خالی در ستون {col} وجود دارد")
    if all(c in df.columns for c in ("open", "high", "low", "close")):
        o = pd.to_numeric(df["open"], errors="coerce")
        h = pd.to_numeric(df["high"], errors="coerce")
        l = pd.to_numeric(df["low"], errors="coerce")
        c = pd.to_numeric(df["close"], errors="coerce")
        bad = (h < l) | (o > h) | (o < l) | (c > h) | (c < l)
        if bool(bad.fillna(False).any()):
            issues.append(f"ناسازگاری OHLC در {int(bad.fillna(False).sum())} ردیف")
    if "volume" in df.columns:
        vol = pd.to_numeric(df["volume"], errors="coerce")
        if (vol < 0).any():
            issues.append("حجم منفی وجود دارد")
    report["ok"] = not issues
    return report


def flag_price_anomalies(df: pd.DataFrame, *, gap_threshold_pct: float = 10.0,
                         spike_volume_multiple: float = 5.0,
                         volume_window: int = 20) -> pd.DataFrame:
    """افزودن ستون‌های تشخیصی: بازده روزانه، گپ غیرعادی، جهش حجم، توقف احتمالی.

    ستون‌های خروجی: ``daily_return_pct``، ``is_gap`` (قدر مطلق بازده از آستانه
    بیشتر)، ``is_volume_spike`` (حجم ≥ ضریب × میانگین متحرک قبلی) و
    ``is_halt_candidate`` (حجم صفر یا قیمت ثابتِ دیروز).
    """
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()
    out = df.copy()
    close = pd.to_numeric(out.get("close"), errors="coerce")
    volume = pd.to_numeric(out.get("volume"), errors="coerce")
    out["daily_return_pct"] = close.pct_change() * 100.0
    out["is_gap"] = out["daily_return_pct"].abs() >= float(gap_threshold_pct)
    rolling_mean = volume.rolling(max(2, int(volume_window)), min_periods=1).mean().shift(1)
    out["is_volume_spike"] = (volume >= float(spike_volume_multiple) * rolling_mean) & (rolling_mean > 0)
    yesterday = pd.to_numeric(out.get("yesterday"), errors="coerce") if "yesterday" in out.columns else close.shift(1)
    out["is_halt_candidate"] = (volume.fillna(0) == 0) | (close == yesterday)
    return out


def detect_trading_halts(df: pd.DataFrame, *, min_consecutive: int = 3) -> pd.DataFrame:
    """بازه‌های توقف/عدم معامله: ردیف‌های متوالی با حجم صفر یا قیمت کاملاً ثابت.

    خروجی: ``start_date, end_date, bars, reason`` برای هر بازهٔ حداقل
    ``min_consecutive`` ردیفی.
    """
    cols = ["start_date", "end_date", "bars", "reason"]
    if df is None or df.empty or "close" not in df.columns:
        return pd.DataFrame(columns=cols)
    work = df.copy()
    if "date" in work.columns:
        work = work.sort_values("date", kind="mergesort").reset_index(drop=True)
    close = pd.to_numeric(work["close"], errors="coerce")
    volume = pd.to_numeric(work["volume"], errors="coerce") if "volume" in work.columns else pd.Series([pd.NA] * len(work))
    stale = (volume.fillna(0) == 0) | (close == close.shift(1))
    stale = stale.fillna(False)
    rows: list[dict[str, Any]] = []
    run_start: int | None = None
    for i, is_stale in enumerate(stale.tolist()):
        if is_stale and run_start is None:
            run_start = i
        elif not is_stale and run_start is not None:
            if i - run_start >= int(min_consecutive):
                rows.append(_halt_row(work, run_start, i - 1))
            run_start = None
    if run_start is not None and len(work) - run_start >= int(min_consecutive):
        rows.append(_halt_row(work, run_start, len(work) - 1))
    return pd.DataFrame(rows, columns=cols)


def _halt_row(work: pd.DataFrame, start: int, end: int) -> dict[str, Any]:
    vol = pd.to_numeric(work["volume"], errors="coerce").iloc[start:end + 1] if "volume" in work.columns else pd.Series(dtype="float64")
    reason = "zero_volume" if bool((vol.fillna(0) == 0).all()) else "stale_price"
    date_col = work["date"] if "date" in work.columns else pd.Series(range(len(work)))
    return {"start_date": date_col.iloc[start], "end_date": date_col.iloc[end],
            "bars": int(end - start + 1), "reason": reason}


def freshness_report(df: pd.DataFrame | None, *, expected_lag_days: int = 1,
                     now: pd.Timestamp | None = None) -> dict[str, Any]:
    """گزارش تازگی: آخرین تاریخ داده، تأخیر نسبت به امروز و کامل بودن ستون‌ها."""
    current = now if now is not None else pd.Timestamp.now()
    if df is None or df.empty or "date" not in df.columns:
        return {"rows": 0, "last_date": None, "lag_days": None,
                "is_fresh": False, "null_ratio": None, "columns": []}
    dates = pd.to_datetime(df["date"], errors="coerce").dropna()
    if dates.empty:
        return {"rows": int(len(df)), "last_date": None, "lag_days": None,
                "is_fresh": False, "null_ratio": None, "columns": list(df.columns)}
    last = dates.max()
    lag = int((current.normalize() - last.normalize()).days)
    numeric_nulls = df.isna().sum().sum()
    total_cells = max(1, df.size)
    return {
        "rows": int(len(df)),
        "last_date": str(last.date()),
        "lag_days": lag,
        "is_fresh": lag <= int(expected_lag_days),
        "null_ratio": round(float(numeric_nulls) / float(total_cells), 4),
        "columns": list(df.columns),
    }


def quality_score(df: pd.DataFrame | None) -> float | None:
    """امتیاز کیفیت ۰ تا ۱۰۰ از روی اعتبارسنجی ساختاری؛ دادهٔ خالی → None."""
    if df is None or df.empty:
        return None
    report = validate_history(df)
    score = 100.0
    score -= 25.0 * len(report["missing_columns"])
    score -= min(40.0, 10.0 * len(report["issues"]))
    score -= min(20.0, float(report["duplicate_dates"]))
    if not report["sorted_ascending"]:
        score -= 10.0
    return max(0.0, min(100.0, score))
