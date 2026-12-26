"""پورتفوی شخصی: خرید، فروش، سهام جایزه و سود نقدی با میانگین بهای تمام‌شده.

مبلغ‌ها ریال‌اند. داده فقط در فایلی که خودتان مشخص می‌کنید ذخیره می‌شود.
"""
from __future__ import annotations

import datetime as dt
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

from . import tsetmc
from .utils import normalize_fa

KINDS = ("buy", "sell", "bonus", "dividend")
_COLUMNS = ["symbol", "quantity", "avg_cost", "cost", "price", "value", "unrealized",
            "unrealized_pct", "realized", "dividends", "weight_pct"]


@dataclass(frozen=True)
class Trade:
    """``bonus``: ``quantity`` سهم جایزه. ``dividend``: ``price`` کل مبلغ دریافتی است."""

    kind: str
    symbol: str
    quantity: float
    price: float
    fee: float = 0.0
    date: str = ""


class Holdings:
    def __init__(self, trades: list[Trade] | None = None) -> None:
        self.trades: list[Trade] = []
        for trade in trades or []:
            self._append(trade)

    def _append(self, trade: Trade) -> None:
        if trade.kind not in KINDS:
            raise ValueError(f"نوع تراکنش باید یکی از {', '.join(KINDS)} باشد")
        if not trade.symbol.strip():
            raise ValueError("نماد خالی است")
        quantity, price, fee = float(trade.quantity), float(trade.price), float(trade.fee)
        if not (price >= 0 and fee >= 0 and quantity >= 0):
            raise ValueError("تعداد، قیمت و کارمزد نباید منفی باشند")
        if trade.kind != "dividend" and quantity == 0:
            raise ValueError("تعداد باید مثبت باشد")
        if trade.kind == "sell":
            held = self._book().get(normalize_fa(trade.symbol), {}).get("quantity", 0.0)
            if quantity > held + 1e-9:
                raise ValueError(f"فروش {quantity:g} سهم {trade.symbol} بیش از موجودی ({held:g}) است")
        self.trades.append(trade)

    def add(self, kind: str, symbol: str, quantity: float = 0, price: float = 0,
            fee: float = 0, date: str | None = None) -> None:
        self._append(Trade(kind, symbol.strip(), float(quantity), float(price), float(fee),
                           date or dt.date.today().isoformat()))

    def _book(self) -> dict[str, dict]:
        book: dict[str, dict] = {}
        for trade in self.trades:
            item = book.setdefault(normalize_fa(trade.symbol), {
                "symbol": trade.symbol, "quantity": 0.0, "cost": 0.0,
                "realized": 0.0, "dividends": 0.0})
            if trade.kind == "buy":
                item["quantity"] += trade.quantity
                item["cost"] += trade.quantity * trade.price + trade.fee
            elif trade.kind == "bonus":
                item["quantity"] += trade.quantity
            elif trade.kind == "dividend":
                item["dividends"] += trade.price - trade.fee
            else:
                average = item["cost"] / item["quantity"]
                item["realized"] += trade.quantity * (trade.price - average) - trade.fee
                item["cost"] -= average * trade.quantity
                item["quantity"] -= trade.quantity
                if item["quantity"] <= 1e-9:
                    item["quantity"], item["cost"] = 0.0, 0.0
        return book

    def positions(self, prices: dict[str, float] | None = None) -> pd.DataFrame:
        """وضعیت هر نماد. بدون ``prices`` قیمت از دیده‌بان زنده گرفته می‌شود."""
        book = self._book()
        if prices is None:
            prices = {}
            if any(i["quantity"] for i in book.values()):
                for row in tsetmc.get_market_watch_json().to_dict("records"):
                    for column in ("last_price", "adj_close", "yesterday_price"):
                        if row.get(column) is not None and row[column] > 0:
                            prices[row["symbol"]] = row[column]
                            break
        known = {normalize_fa(str(k)): v for k, v in prices.items()}
        rows = []
        for key, item in book.items():
            price = known.get(key)
            quantity, cost = item["quantity"], item["cost"]
            value = quantity * price if price and quantity else (0.0 if not quantity else None)
            unrealized = None if value is None else value - cost
            rows.append({**item, "avg_cost": cost / quantity if quantity else None,
                         "price": price, "value": value, "unrealized": unrealized,
                         "unrealized_pct": unrealized / cost * 100
                         if cost and unrealized is not None else None})
        total = sum(r["value"] or 0 for r in rows)
        for row in rows:
            row["weight_pct"] = row["value"] / total * 100 if total and row["value"] else None
        return pd.DataFrame(rows, columns=_COLUMNS)

    def summary(self, prices: dict[str, float] | None = None) -> dict[str, float | None]:
        """جمع کل؛ اگر قیمت یک سهم موجود نباشد ارزش کل ``None`` است."""
        table = self.positions(prices)
        complete = not table.loc[table["quantity"] > 0, "price"].isna().any()
        return {
            "cost": float(table["cost"].sum()),
            "value": float(table["value"].sum()) if complete else None,
            "unrealized": float(table["unrealized"].sum()) if complete else None,
            "realized": float(table["realized"].sum()),
            "dividends": float(table["dividends"].sum()),
        }

    def save(self, path: str | Path) -> None:
        path = Path(path)
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(json.dumps([asdict(t) for t in self.trades], ensure_ascii=False,
                                        indent=1), encoding="utf-8")
        os.replace(temporary, path)

    @classmethod
    def load(cls, path: str | Path) -> "Holdings":
        """فایل ناموجود یعنی پورتفوی خالی."""
        path = Path(path)
        if not path.exists():
            return cls()
        return cls([Trade(**item) for item in json.loads(path.read_text(encoding="utf-8"))])


__all__ = ["Trade", "Holdings"]
