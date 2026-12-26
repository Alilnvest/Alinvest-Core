"""مقایسهٔ چند نماد در یک جدول: ``compare_symbols`` و ``alinvest-core compare``."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from . import summary

_COLUMNS = ["price", "price_date", "ttm_period_end", "ttm_net_profit", "gross_margin_pct",
            "net_margin_pct", "eps_ttm", "pe_ttm", "sector_pe", "debt_to_equity",
            "dividend_yield_pct", "buyer_power_ratio", "net_real_value"]


def compare_symbols(symbols: Iterable[str], *, consolidated: bool = False,
                    on_progress: Callable[[str, int, int], None] | None = None) -> pd.DataFrame:
    """یک ردیف برای هر نماد؛ عدد ناموجود خالی می‌ماند و خطاها در ستون ``errors`` می‌آیند."""
    names = list(dict.fromkeys(s.strip() for s in symbols if s and s.strip()))
    if not names:
        raise ValueError("دست‌کم یک نماد لازم است")
    rows = []
    for number, name in enumerate(names, 1):
        if on_progress:
            on_progress(name, number, len(names))
        data = asdict(summary.symbol_summary(name, consolidated=consolidated))
        row = {"symbol": name, **{c: data[c] for c in _COLUMNS}}
        row["errors"] = "؛ ".join(data["errors"])
        rows.append(row)
    return pd.DataFrame(rows).set_index("symbol")


def save_comparison(table: pd.DataFrame, path: str | Path) -> Path:
    """ذخیره در ``.xlsx`` یا ``.csv`` بر اساس پسوند."""
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        table.to_excel(path)
    elif path.suffix.lower() == ".csv":
        table.to_csv(path, encoding="utf-8-sig")
    else:
        raise ValueError("پسوند باید .xlsx یا .csv باشد")
    return path


__all__ = ["compare_symbols", "save_comparison"]
