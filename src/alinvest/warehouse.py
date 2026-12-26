"""انبار دادهٔ محلی افزایشی — ذخیرهٔ سری‌های زمانی نمادها روی دیسک.

بدون وابستگی سنگین: فرمت پیش‌فرض CSV (سازگار با Termux و همهٔ محیط‌ها)
است و اگر ``pyarrow`` نصب باشد، ذخیرهٔ Parquet هم پشتیبانی می‌شود
(به‌صورت lazy و اختیاری). هر نماد در پوشهٔ خودش با نام یکدست ذخیره می‌شود
و هنگام خواندن، ردیف‌های تکراری برحسب تاریخ حذف و داده مرتب برمی‌گردد.

این ماژول فقط ذخیره/خواندن محلی است؛ هیچ درخواست شبکه‌ای نمی‌زند.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

__all__ = ["DataWarehouse", "warehouse_available_formats"]

_KEY_COLUMNS = ("date",)


def _safe_name(symbol: str) -> str:
    name = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in str(symbol).strip())
    return name or "unknown"


def warehouse_available_formats() -> list[str]:
    """فرمت‌های ذخیره‌سازی در دسترس در همین محیط."""
    formats = ["csv"]
    try:
        import pyarrow  # noqa: F401
        formats.append("parquet")
    except Exception:
        pass
    return formats


class DataWarehouse:
    """انبار دادهٔ محلی پوشه‌ای برای سری‌های زمانی نمادها.

    Args:
        root: پوشهٔ ریشهٔ انبار داده.
        fmt: فرمت پیش‌فرض ذخیره (``csv`` یا ``parquet`` در صورت نصب pyarrow).
    """

    def __init__(self, root: str | Path, *, fmt: str = "csv") -> None:
        self.root = Path(root).expanduser()
        self.root.mkdir(parents=True, exist_ok=True)
        fmt = str(fmt).lower()
        if fmt == "parquet" and "parquet" not in warehouse_available_formats():
            raise RuntimeError("برای ذخیرهٔ Parquet ابتدا pyarrow را نصب کنید (pip install pyarrow)")
        if fmt not in ("csv", "parquet"):
            raise ValueError("fmt باید csv یا parquet باشد")
        self.fmt = fmt

    def _path(self, symbol: str, fmt: str | None = None) -> Path:
        return self.root / _safe_name(symbol) / f"history.{fmt or self.fmt}"

    def list_symbols(self) -> list[str]:
        """نمادهای ذخیره‌شده در انبار داده."""
        if not self.root.exists():
            return []
        return sorted(p.name for p in self.root.iterdir() if p.is_dir())

    def exists(self, symbol: str, fmt: str | None = None) -> bool:
        return self._path(symbol, fmt).exists()

    def save(self, symbol: str, df: pd.DataFrame, *, fmt: str | None = None) -> Path:
        """ذخیرهٔ افزایشی: ردیف‌های هم‌تاریخ با دادهٔ جدید جایگزین می‌شوند."""
        if df is None or df.empty:
            raise ValueError("دادهٔ خالی قابل ذخیره نیست")
        fmt = fmt or self.fmt
        path = self._path(symbol, fmt)
        path.parent.mkdir(parents=True, exist_ok=True)
        incoming = df.copy()
        if "date" in incoming.columns:
            incoming["date"] = pd.to_datetime(incoming["date"], errors="coerce")
            incoming = incoming.dropna(subset=["date"])
        if self.exists(symbol, fmt):
            existing = self.load(symbol, fmt=fmt)
            combined = pd.concat([existing, incoming], ignore_index=True)
        else:
            combined = incoming
        if "date" in combined.columns:
            combined = combined.sort_values("date", kind="mergesort")
            combined = combined.drop_duplicates(subset=["date"], keep="last")
        if fmt == "parquet":
            combined.to_parquet(path, index=False)
        else:
            combined.to_csv(path, index=False)
        return path

    def load(self, symbol: str, *, fmt: str | None = None) -> pd.DataFrame:
        """خواندن دادهٔ نماد؛ اگر ذخیره نشده باشد DataFrame خالی برمی‌گردد."""
        fmt = fmt or self.fmt
        path = self._path(symbol, fmt)
        if not path.exists():
            # امتحان فرمت جایگزین موجود
            for alt in ("csv", "parquet"):
                alt_path = self._path(symbol, alt)
                if alt_path.exists():
                    return self.load(symbol, fmt=alt)
            return pd.DataFrame()
        if fmt == "parquet":
            df = pd.read_parquet(path)
        else:
            df = pd.read_csv(path)
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df = df.dropna(subset=["date"]).sort_values("date", kind="mergesort").reset_index(drop=True)
        return df

    def update_from_tsetmc(self, symbol: str, *, adjust: str = "none", fmt: str | None = None) -> dict[str, Any]:
        """گرفتن تازه‌ترین سابقهٔ قیمت از TSETMC و ذخیرهٔ افزایشی در انبار."""
        from . import tsetmc as _ts

        fresh = _ts.get_price_history(symbol, adjust=adjust)
        path = self.save(symbol, fresh, fmt=fmt)
        stored = self.load(symbol, fmt=fmt)
        return {"symbol": symbol, "path": str(path), "rows": int(len(stored)),
                "fetched_rows": int(len(fresh))}


def _load_all(self, symbols: list[str] | None = None) -> dict[str, pd.DataFrame]:
    """بارگذاری دادهٔ همهٔ نمادهای انبار (یا فهرست داده‌شده) به‌صورت دیکشنری."""
    names = list(symbols) if symbols is not None else self.list_symbols()
    out: dict[str, pd.DataFrame] = {}
    for name in names:
        df = self.load(name)
        if df is not None and not df.empty:
            out[name] = df
    return out


DataWarehouse.load_all = _load_all  # type: ignore[attr-defined]
