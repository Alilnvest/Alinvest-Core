"""سود نقدی هر سهم (DPS) از اطلاعیه‌های «تصمیمات مجمع» کدال.

عدد فقط از فیلد ``DividendPerShare`` همان اطلاعیه خوانده می‌شود و هرگز
حدس زده یا محاسبه نمی‌شود.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Any

import pandas as pd

from .checks import row_key, to_number
from .exceptions import CodalNotFoundError
from .search import search_letters
from .sheets import read_sheet
from .utils import _DIGIT_MAP, extract_period_end, gregorian_to_jalali

COLUMNS = ["date", "jdate", "dps_after_tax", "eps", "fiscal_year_end",
           "tracing_no", "source", "fetched_at"]
_TITLE = "تصمیمات مجمع عمومی عادی"
# «... راُس ساعت 09:00 روز یکشنبه مورخ 1405/05/11»؛ نه تاریخ آگهی دعوت.
_MEETING = re.compile(r"ساعت\s*\d{1,2}(?::\d{2})?.{0,80}?مورخ\s*(\d{4}/\d{1,2}/\d{1,2})", re.S)


def _field(tables: list[pd.DataFrame], name: str, label: str) -> float | None:
    """مقدار ردیفی که نام فیلدش ``name`` یا شرحش ``label`` است."""
    for table in tables:
        for row in table.itertuples(index=False, name=None):
            cells = [str(c).strip() for c in row if c is not None and not pd.isna(c)]
            if len(cells) >= 2 and (cells[0] == name or row_key(label) in map(row_key, cells[:-1])):
                return to_number(cells[-1].translate(_DIGIT_MAP))
    return None


def _meeting_date(text: str) -> tuple[date, str] | None:
    """تاریخ جلالی ``YYYY/M/D`` به (میلادی، جلالیِ استاندارد)؛ تاریخ نامعتبر ``None``."""
    year, month, day = (int(part) for part in text.split("/"))
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return None
    offset = (month - 1) * 31 - max(0, month - 7) + day - 1
    guess = date(year + 621, 3, 21) + timedelta(days=offset)
    for shift in (0, -1, 1, -2, 2):
        candidate = guess + timedelta(days=shift)
        if gregorian_to_jalali(candidate.year, candidate.month, candidate.day) == (year, month, day):
            return candidate, f"{year:04d}/{month:02d}/{day:02d}"
    return None


def parse_dividend(content: Any) -> dict[str, Any] | None:
    """DPS، EPS و تاریخ مجمع از محتوای شیت تصمیمات؛ بدون فیلد DPS مقدار ``None``."""
    dps = _field(content.tables, "DividendPerShare", "سود نقدی هر سهم (ریال)")
    if dps is None:
        return None
    match = _MEETING.search(str(content.text or "").translate(_DIGIT_MAP))
    meeting = _meeting_date(match.group(1)) if match else None
    return {
        "date": pd.Timestamp(meeting[0]) if meeting else pd.NaT,
        "jdate": meeting[1] if meeting else None,
        "dps_after_tax": dps,
        "eps": _field(content.tables, "EarningsPerShareAfterTax", "سود (زیان) خالص هر سهم- ریال"),
    }


def get_dividends(symbol: str, *, max_years: int = 3, client: Any | None = None,
                  use_cache: bool = True) -> pd.DataFrame:
    """DPS مصوب مجمع برای حداکثر ``max_years`` سال مالی اخیر (قدیمی به جدید).

    ``date`` تاریخ برگزاری مجمع است (اگر در متن پیدا نشود ``NaT``) و
    ``dps_after_tax`` سود نقدی مصوب هر سهم به ریال. برای هر سال، جدیدترین
    اطلاعیهٔ دارای این فیلد (مثلاً اصلاحیه) ملاک است. نبود داده
    ``CodalNotFoundError`` می‌دهد و خطای شبکه پنهان نمی‌شود.
    """
    if max_years < 1:
        raise ValueError("max_years باید دست‌کم 1 باشد")
    letters = search_letters(symbol, title_contains=_TITLE, client=client,
                             use_cache=use_cache, limit=30, progress=False)
    found: dict[str, dict[str, Any]] = {}
    for letter in letters:
        title = str(letter.title or "").translate(_DIGIT_MAP)
        year_end = extract_period_end(title)
        published = str(letter.publish_date_time or "").translate(_DIGIT_MAP)[:10]
        # «آگهی ثبت» جدول سود ندارد؛ مجمعِ سالِ تمام‌نشده هم تقسیم سود ندارد.
        if (not year_end or year_end in found or "آگهی" in title
                or (published and year_end >= published)):
            continue
        row = parse_dividend(read_sheet(letter, None, client=client, use_cache=use_cache))
        if row is None:
            continue
        found[year_end] = {**row, "fiscal_year_end": year_end, "tracing_no": letter.tracing_no}
        if len(found) >= max_years:
            break
    if not found:
        raise CodalNotFoundError(
            f"در تصمیمات مجمع کدال، سود نقدی هر سهم برای «{symbol}» پیدا نشد", symbol=symbol)
    out = pd.DataFrame([found[key] for key in sorted(found)])
    out["source"] = "codal"
    out["fetched_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return out[COLUMNS]


__all__ = ["get_dividends", "parse_dividend"]
