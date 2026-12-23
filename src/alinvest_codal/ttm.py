"""سود و زیان دوازده‌ماههٔ اخیر (TTM).

صورت سود و زیان میان‌دوره‌ای کدال تجمعی است و سه ستون لازم را خودش دارد:
TTM = سال مالی کامل قبل + دورهٔ جاری − دورهٔ مشابه سال قبل.
ستون‌ها فقط از روی تاریخ دورهٔ خودِ کدال تشخیص داده می‌شوند؛ اگر مبهم باشند
به‌جای حدس‌زدن خطا داده می‌شود.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .checks import column_layout, data_columns, index_rows, period_of
from .discovery import find_annual_report
from .exceptions import DataSourceError, NetworkError
from .reports import income_statement as _income_statement
from .utils import _DIGIT_MAP, validate_jdate


@dataclass(frozen=True)
class TTMIncome:
    """نتیجهٔ ``ttm_income``؛ مبلغ‌ها با همان واحد گزارش (معمولاً میلیون ریال)."""

    symbol: str
    period_end: str
    months: int
    is_consolidated: bool | None
    is_audited: bool | None
    tracing_no: int | None
    title: str
    table: pd.DataFrame
    annual_tracing_no: int | None = None
    """اگر پر باشد، رقم سال قبل از گزارش سالانهٔ جداگانه آمده (بدون تجدید ارائه)."""


class AnnualColumnMissing(DataSourceError):
    """گزارش میان‌دوره‌ای رقم سال کامل قبل را ندارد."""

    def __init__(self, message: str, year_end: str) -> None:
        super().__init__(message)
        self.year_end = year_end


def _column_periods(raw: dict | None) -> dict[str, int]:
    """نگاشت تاریخ دوره به ستون عددی؛ تاریخ تکراری پذیرفته نمی‌شود."""
    layout = column_layout(raw)
    result: dict[str, int] = {}
    for seq in data_columns(layout):
        text = period_of(layout, seq).translate(_DIGIT_MAP)
        if not text:
            continue
        date = validate_jdate(text, param_name="column period")
        if date in result:
            raise DataSourceError(f"دو ستون با تاریخ دورهٔ {date} وجود دارد؛ TTM قابل محاسبه نیست.")
        result[date] = seq
    return result


def _is_additive(key: str) -> bool:
    """ردیف‌های هر سهم و سرمایه قابل جمع و تفریق نیستند."""
    # «ناشی از عملیات ...» زیرردیف‌های سود هر سهم‌اند و واژهٔ «سهم» ندارند.
    return not ("هرسهم" in key or "ریال" in key or key == "سرمایه" or key.startswith("ناشیازعملیات"))


def compute_ttm(report: Any, *, annual_report: Any | None = None) -> TTMIncome:
    """TTM را از گزارش‌های سود و زیانِ از پیش دریافت‌شده محاسبه می‌کند.

    ``annual_report`` فقط وقتی لازم است که گزارش میان‌دوره‌ای ستون سال کامل ندارد.
    """
    raw = report.raw if isinstance(report.raw, dict) else {}
    periods = _column_periods(raw)
    end = str(report.period_end or "").translate(_DIGIT_MAP)
    if end not in periods:
        raise DataSourceError(f"ستون دورهٔ جاری ({end}) در گزارش پیدا نشد.")
    try:
        months = int(raw.get("period"))
    except (TypeError, ValueError):
        raise DataSourceError("طول دورهٔ گزارش مشخص نیست.") from None
    if not 1 <= months <= 12:
        raise DataSourceError(f"طول دورهٔ گزارش نامعتبر است: {months}")

    columns = {"current": periods[end]}
    if months < 12:
        year, month = int(end[:4]), int(end[5:7])
        year_end_month = (month - months - 1) % 12 + 1
        prior = [d for d in periods if int(d[:4]) == year - 1 and int(d[5:7]) == month]
        if len(prior) != 1:
            raise DataSourceError("ستون دورهٔ مشابه سال قبل پیدا نشد.")
        annual = [d for d in periods if prior[0] < d < end and int(d[5:7]) == year_end_month]
        columns["prior"] = periods[prior[0]]
        if annual_report is None:
            # تاریخ پایان سال قبل، حتی وقتی کدال ستونش را مخفی کرده است.
            dates = {c["period"].translate(_DIGIT_MAP) for c in column_layout(raw).values()}
            year_ends = sorted(d for d in dates if prior[0] < d < end and int(d[5:7]) == year_end_month)
            if len(year_ends) != 1:
                raise DataSourceError("تاریخ سال مالی قبل مشخص نیست (شاید سال مالی تغییر کرده).")
            usable = len(annual) == 1 and any(
                r["vals"].get(periods[annual[0]]) for r in index_rows(report.row_code_df)
                if r["label"] and _is_additive(r["key"]))
            if not usable:
                raise AnnualColumnMissing("گزارش، رقم سال مالی کامل قبل را ندارد.", year_ends[0])
            columns["last_year"] = periods[annual[0]]

    external: dict[tuple[Any, str], float] = {}
    if annual_report is not None and months < 12:
        other = _column_periods(annual_report.raw)
        seq = other.get(str(annual_report.period_end or "").translate(_DIGIT_MAP))
        if seq is None:
            raise DataSourceError("ستون دورهٔ جاری در گزارش سالانه پیدا نشد.")
        external = {(r["code"], r["key"]): r["vals"][seq]
                    for r in index_rows(annual_report.row_code_df) if seq in r["vals"]}

    records: dict[Any, dict[str, Any]] = {}
    for row in index_rows(report.row_code_df):
        values = {name: row["vals"].get(seq) for name, seq in columns.items()}
        if external:
            values["last_year"] = external.get((row["code"], row["key"]))
        if not row["label"] or not _is_additive(row["key"]) or all(v is None for v in values.values()):
            continue
        if any(v is None for v in values.values()):
            total = None
        elif months == 12:
            total = values["current"]
        else:
            total = values["last_year"] + values["current"] - values["prior"]
        records[row["code"]] = {"label": row["label"], **values, "ttm": total}

    # ستونی که همه‌اش صفر است یعنی کدال رقم سال قبل را نداده؛ TTM حاصل غلط می‌شود.
    for name in ("prior", "last_year"):
        if records and name in next(iter(records.values())) and not any(r[name] for r in records.values()):
            raise DataSourceError(f"ستون {name} در گزارش کدال خالی یا صفر است؛ TTM قابل محاسبه نیست.")

    table = pd.DataFrame.from_dict(records, orient="index")
    if table.empty or table["ttm"].isna().all():
        raise DataSourceError("هیچ ردیف قابل محاسبه‌ای در صورت سود و زیان پیدا نشد.")
    table.index.name = "row_code"
    return TTMIncome(
        symbol=report.symbol, period_end=end, months=months,
        is_consolidated=report.is_consolidated, is_audited=report.is_audited,
        tracing_no=report.tracing_no, title=report.title, table=table,
        annual_tracing_no=annual_report.tracing_no if external else None,
    )


def ttm_income(
    symbol: str,
    *,
    consolidated: bool = False,
    client: Any | None = None,
    use_cache: bool = True,
    store: Any | None = None,
) -> TTMIncome | None:
    """سود و زیان دوازده‌ماههٔ اخیر از جدیدترین گزارش نماد.

    پیش‌فرض صورت غیرتلفیقی است (``consolidated=True`` برای تلفیقی). اگر گزارشی
    نباشد ``None`` و اگر ستون‌ها قابل تشخیص نباشند ``DataSourceError`` می‌دهد.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("symbol باید نماد غیرخالی باشد")
    skipped: list[dict[str, Any]] = []
    reports = _income_statement(
        symbol.strip(), consolidated=consolidated, max_reports=1, progress=False,
        client=client, use_cache=use_cache, store=store, skipped=skipped,
    )
    if any(entry["reason"] == "network" for entry in skipped):
        raise NetworkError("جدیدترین گزارش به‌دلیل خطای شبکه خوانده نشد؛ دوباره تلاش کنید.")
    if not reports:
        return None
    try:
        return compute_ttm(reports[0])
    except AnnualColumnMissing as exc:
        annual = find_annual_report(
            symbol.strip(), exc.year_end, consolidated=consolidated,
            client=client, use_cache=use_cache, store=store)
        if annual is None:
            raise
        return compute_ttm(reports[0], annual_report=annual)


__all__ = ["TTMIncome", "compute_ttm", "ttm_income", "AnnualColumnMissing"]
