"""دانلود یکجای سابقهٔ قیمت چند نماد — با پیشرفت، ازسرگیری و ذخیره در انبار.

هر نماد مستقل پردازش می‌شود: خطای یک نماد بقیه را متوقف نمی‌کند و در
گزارش نهایی با دلیل ثبت می‌شود. اگر ``warehouse`` داده شود هر نماد
افزایشی در انبار محلی ذخیره می‌شود تا اجرای بعدی از همان‌جا ادامه پیدا
کند (ازسرگیری). پیشرفت با کال‌بک اختیاری گزارش می‌شود تا CLI یا برنامهٔ
شما نوار پیشرفت خودش را داشته باشد.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import pandas as pd

__all__ = ["BulkDownloadReport", "download_symbols", "download_market"]

ProgressCallback = Callable[[str, int, int], None]


@dataclass
class BulkDownloadReport:
    """گزارش دانلود یکجا: نمادهای موفق/ناموفق و تعداد ردیف هرکدام."""

    succeeded: list[str] = field(default_factory=list)
    failed: list[dict[str, str]] = field(default_factory=list)
    rows: dict[str, int] = field(default_factory=dict)
    data: dict[str, pd.DataFrame] = field(default_factory=dict, repr=False)

    @property
    def ok(self) -> bool:
        return not self.failed

    def summary(self) -> dict[str, Any]:
        return {
            "succeeded": list(self.succeeded),
            "failed": list(self.failed),
            "total_rows": int(sum(self.rows.values())),
            "rows_per_symbol": dict(self.rows),
        }


def download_symbols(symbols: list[str], *, adjust: str = "none",
                     warehouse: Any | None = None,
                     on_progress: ProgressCallback | None = None,
                     use_cache: bool = True) -> BulkDownloadReport:
    """دانلود سابقهٔ قیمت فهرستی از نمادها، یکی‌یکی و بدون توقف روی خطا.

    Args:
        symbols: نمادها (متن فارسی یا شناسه).
        adjust: تعدیل قیمت (``none``/``gap``/``capital``) — همان پارامتر
            ``tsetmc.get_price_history``.
        warehouse: اگر ``DataWarehouse`` داده شود هر نماد افزایشی ذخیره می‌شود.
        on_progress: کال‌بک ``(symbol, done, total)`` بعد از هر نماد.
    """
    from . import tsetmc as _ts

    report = BulkDownloadReport()
    total = len(symbols)
    for index, symbol in enumerate(symbols, start=1):
        try:
            df = _ts.get_price_history(symbol, adjust=adjust, use_cache=use_cache)
            if df is None or df.empty:
                raise ValueError("سابقه قیمت خالی برگشت")
            report.data[symbol] = df
            report.rows[symbol] = int(len(df))
            report.succeeded.append(symbol)
            if warehouse is not None:
                warehouse.save(symbol, df)
        except Exception as exc:  # یک نماد نباید کل بچ را بکشد
            report.failed.append({"symbol": str(symbol),
                                  "error": f"{type(exc).__name__}: {exc}"})
        if on_progress is not None:
            try:
                on_progress(str(symbol), index, total)
            except Exception:
                pass  # خطای کال‌بک پیشرفت نباید دانلود را متوقف کند
    return report


def download_market(*, warehouse: Any | None = None,
                    on_progress: ProgressCallback | None = None,
                    adjust: str = "none",
                    symbols: list[str] | None = None) -> BulkDownloadReport:
    """دانلود سابقهٔ قیمت کل بازار.

    فهرست نمادها از دیده‌بان بازار گرفته می‌شود (مگر ``symbols`` داده شود).
    توجه: کل بازار یعنی حدود سه هزار درخواست؛ برای استفادهٔ روزانه بهتر
    است ``warehouse`` بدهید تا فقط نمادهای تازه به‌روزرسانی شوند و با کش
    لایهٔ HTTP اجرا شود.
    """
    if symbols is None:
        from . import tsetmc as _ts
        watch = _ts.get_market_watch_json()
        if watch is None or watch.empty or "symbol" not in watch.columns:
            symbols = []
        else:
            symbols = [str(s) for s in watch["symbol"].dropna().unique().tolist()]
    return download_symbols(list(symbols or []), adjust=adjust, warehouse=warehouse,
                            on_progress=on_progress)
