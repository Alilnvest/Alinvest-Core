"""تقویم یکپارچهٔ رویدادهای شرکتی — افزایش سرمایه، سود نقدی و وضعیت نماد.

منابع داده همان APIهای موجود کتابخانه‌اند (TSETMC برای افزایش سرمایه و
DPS، و در صورت وجود اطلاعیه‌های کدال از facade موجود). این ماژول فقط
آن‌ها را در یک جدول یکپارچه جمع می‌کند تا برای تعدیل، اسکرینر و گزارش
قابل استفاده باشد. دادهٔ ناموجود «ناموجود» می‌ماند؛ رویدادی ساخته نمی‌شود.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

__all__ = ["build_event_calendar", "events_between", "codal_events", "EVENT_COLUMNS"]

EVENT_COLUMNS = ["date", "symbol", "event_type", "shares_old", "shares_new",
                 "dps_after_tax", "detail"]
"""ستون‌های تقویم رویداد یکپارچه."""


def build_event_calendar(symbol: str, *, share_changes: pd.DataFrame | None = None,
                         dps: pd.DataFrame | None = None,
                         fetch: bool = False, **fetch_kwargs: Any) -> pd.DataFrame:
    """ساخت تقویم رویداد نماد از دادهٔ آماده یا (با ``fetch=True``) از TSETMC.

    اگر ``fetch=True`` باشد افزایش سرمایه و DPS مستقیم از
    ``tsetmc.get_share_changes``/``get_dps`` گرفته می‌شوند؛ خطای نبود DPS
    (``CodalNotFoundError``) به‌صورت «بدون رویداد سود نقدی» مدیریت می‌شود،
    اما خطای شبکه پنهان نمی‌شود.
    """
    if fetch:
        from . import tsetmc as _ts

        if share_changes is None:
            share_changes = _ts.get_share_changes(symbol, **fetch_kwargs)
        if dps is None:
            try:
                dps = _ts.get_dps(symbol, **fetch_kwargs)
            except Exception as exc:
                if exc.__class__.__name__ == "CodalNotFoundError" or "404" in str(exc):
                    dps = pd.DataFrame(columns=["date", "dps_after_tax"])
                else:
                    raise
    rows: list[dict[str, Any]] = []
    if share_changes is not None and not share_changes.empty and "date" in share_changes.columns:
        for _, ev in share_changes.iterrows():
            rows.append({
                "date": pd.to_datetime(ev.get("date"), errors="coerce"),
                "symbol": symbol,
                "event_type": "capital_increase",
                "shares_old": ev.get("shares_old"),
                "shares_new": ev.get("shares_new"),
                "dps_after_tax": None,
                "detail": f"افزایش سرمایه از {ev.get('shares_old')} به {ev.get('shares_new')} سهم",
            })
    if dps is not None and not dps.empty and "date" in dps.columns:
        col = "dps_after_tax" if "dps_after_tax" in dps.columns else "dps"
        for _, ev in dps.iterrows():
            rows.append({
                "date": pd.to_datetime(ev.get("date"), errors="coerce"),
                "symbol": symbol,
                "event_type": "cash_dividend",
                "shares_old": None,
                "shares_new": None,
                "dps_after_tax": ev.get(col),
                "detail": f"سود نقدی هر سهم: {ev.get(col)}",
            })
    if not rows:
        return pd.DataFrame(columns=EVENT_COLUMNS)
    out = pd.DataFrame(rows, columns=EVENT_COLUMNS)
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    return out


def events_between(calendar: pd.DataFrame | None, start: Any, end: Any) -> pd.DataFrame:
    """رویدادهای تقویم بین دو تاریخ (شامل ابتدا و انتها)."""
    if calendar is None or calendar.empty or "date" not in calendar.columns:
        return pd.DataFrame(columns=EVENT_COLUMNS)
    dates = pd.to_datetime(calendar["date"], errors="coerce")
    lo, hi = pd.to_datetime(start), pd.to_datetime(end)
    return calendar.loc[(dates >= lo) & (dates <= hi)].reset_index(drop=True)


_EVENT_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("افزایش سرمایه", "capital_increase_codal"),
    ("حق تقدم", "rights_issue"),
    ("مجمع", "general_meeting"),
    ("سود نقدی", "cash_dividend_codal"),
    ("تقسیم سود", "cash_dividend_codal"),
    ("توقف نماد", "trading_halt"),
    ("بازگشایی", "trading_resume"),
)


def codal_events(symbol: str, *, from_date: str | None = None, to_date: str | None = None,
                 limit: int = 100, letters: Any = None) -> pd.DataFrame:
    """رویدادهای شرکتی از اطلاعیه‌های کدال (افزایش سرمایه، مجمع، توقف و …).

    اگر ``letters`` داده شود از همان‌ها استفاده می‌شود (برای تست و کار
    آفلاین)؛ وگرنه با ``search_letters`` زنده از کدال گرفته می‌شوند.
    خروجی همان ستون‌های تقویم یکپارچه است تا با رویدادهای TSETMC ادغام شود.
    """
    if letters is None:
        from .search import search_letters
        letters = list(search_letters(symbol, from_date=from_date, to_date=to_date,
                                      limit=int(limit), raise_if_empty=False))
    rows: list[dict[str, Any]] = []
    for letter in letters or []:
        title = str(getattr(letter, "title", "") or "")
        event_type = "codal_notice"
        for keyword, kind in _EVENT_KEYWORDS:
            if keyword in title:
                event_type = kind
                break
        raw_date = getattr(letter, "publish_date_time", None) or getattr(letter, "sent_date_time", None)
        rows.append({
            "date": pd.to_datetime(raw_date, errors="coerce"),
            "symbol": symbol,
            "event_type": event_type,
            "shares_old": None,
            "shares_new": None,
            "dps_after_tax": None,
            "detail": title,
        })
    if not rows:
        return pd.DataFrame(columns=EVENT_COLUMNS)
    out = pd.DataFrame(rows, columns=EVENT_COLUMNS)
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    return out
