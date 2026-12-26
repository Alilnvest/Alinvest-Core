"""نمای تحلیلی زندهٔ بازار و صنایع از دیده‌بان TSETMC."""
from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

import pandas as pd

from . import tsetmc
from .utils import normalize_fa


def _book(levels: Any) -> dict[int, dict]:
    if not isinstance(levels, list):
        return {}
    return {int(x.get("n", i)): x for i, x in enumerate(levels, 1) if isinstance(x, dict)}


def _row_metrics(row: Any) -> dict[str, Any]:
    book = _book(row.get("order_book"))
    best = book[min(book)] if book else {}
    bid_volume = sum(float(x.get("qmd") or 0) for x in book.values())
    ask_volume = sum(float(x.get("qmo") or 0) for x in book.values())
    bid, ask = float(best.get("pmd") or 0), float(best.get("pmo") or 0)
    high, low = row.get("max_price_allowed"), row.get("min_price_allowed")
    buy_queue = bool(high and bid >= high and best.get("qmd"))
    sell_queue = bool(low and 0 < ask <= low and best.get("qmo"))
    queue_value = 0.0
    if buy_queue:
        queue_value = bid * float(best["qmd"])
    elif sell_queue:
        queue_value = ask * float(best["qmo"])
    total = bid_volume + ask_volume
    return {
        "buy_queue": buy_queue,
        "sell_queue": sell_queue,
        "queue_value": queue_value,
        "spread_pct": (ask - bid) / bid * 100 if bid > 0 and ask > 0 else None,
        "imbalance": (bid_volume - ask_volume) / total if total else None,
    }


def enrich_market(frame: pd.DataFrame) -> pd.DataFrame:
    """ستون‌های تحلیلی را به خروجی ``get_market_watch_json`` اضافه می‌کند."""
    out = frame.copy()
    base = pd.to_numeric(out["yesterday_price"], errors="coerce")
    base = base.where(base > 0)
    # قیمت صفر یعنی معامله‌ای نشده، نه ریزش صددرصدی.
    for column in ("last_price", "adj_close"):
        out[column] = pd.to_numeric(out[column], errors="coerce").where(lambda v: v > 0)
    out["change_pct"] = (pd.to_numeric(out["last_price"], errors="coerce") / base - 1) * 100
    out["close_change_pct"] = (pd.to_numeric(out["adj_close"], errors="coerce") / base - 1) * 100
    out["market_cap"] = out["adj_close"] * out["number_of_shares"]
    # نماد بدون معاملهٔ امروز قیمت کهنه دارد؛ تغییرش «امروز» حساب نمی‌شود.
    if "volume" in out.columns:
        idle = ~(pd.to_numeric(out["volume"], errors="coerce") > 0)
        out.loc[idle, ["change_pct", "close_change_pct"]] = float("nan")
    metrics = [_row_metrics(row) for row in out.to_dict("records")]
    for name in ("buy_queue", "sell_queue", "queue_value", "spread_pct", "imbalance"):
        out[name] = [m[name] for m in metrics]
    out["buy_queue"] = out["buy_queue"].astype(bool)
    out["sell_queue"] = out["sell_queue"].astype(bool)
    out["pe"] = pd.to_numeric(out["pe"], errors="coerce")
    out["pe"] = out["pe"].where(out["pe"] > 0)  # صفر و منفی یعنی P/E ندارد
    return out


def _client_metrics(symbol: str, price: float, use_cache: bool) -> dict[str, float | None]:
    row = tsetmc.get_client_types(symbol, use_cache=use_cache).iloc[0]

    def per_head(volume: str, count: str) -> float | None:
        return float(row[volume]) / float(row[count]) if row[count] else None

    buy = per_head("individual_buy_volume", "individual_buy_count")
    sell = per_head("individual_sell_volume", "individual_sell_count")
    net = float(row["individual_buy_volume"]) - float(row["individual_sell_volume"])
    return {"buyer_power": buy / sell if buy and sell else None, "net_real_value": net * price}


def live_market(*, symbols: Iterable[str] | None = None, client_types: bool = False,
                use_cache: bool = True) -> pd.DataFrame:
    """نمای تحلیلی کل بازار یا یک دیده‌بان.

    ``client_types=True`` قدرت خریدار و خالص پول حقیقی را هم می‌آورد. TSETMC
    این داده را یک‌جا نمی‌دهد (یک درخواست به ازای هر نماد)، پس ``symbols``
    لازم است. خطای هر نماد در ``client_error`` ثبت می‌شود.
    """
    if client_types and symbols is None:
        raise ValueError("برای client_types=True فهرست symbols لازم است")
    frame = tsetmc.get_market_watch_json(use_cache=use_cache)
    if symbols is not None:
        wanted = {normalize_fa(s) for s in symbols}
        frame = frame[[normalize_fa(str(s)) in wanted for s in frame["symbol"]]]
    out = enrich_market(frame).reset_index(drop=True)
    if client_types:
        records = []
        for row in out.to_dict("records"):
            record: dict[str, Any] = {"buyer_power": None, "net_real_value": None, "client_error": ""}
            try:
                record.update(_client_metrics(row["symbol"], row["adj_close"], use_cache))
            except Exception as exc:  # خطای یک نماد بقیه را متوقف نمی‌کند
                record["client_error"] = f"{type(exc).__name__}: {exc}"
            records.append(record)
        for name in ("buyer_power", "net_real_value", "client_error"):
            out[name] = [r[name] for r in records]
    return out


def industry_snapshot(market: pd.DataFrame | None = None) -> pd.DataFrame:
    """خلاصهٔ هر گروه صنعت: تعداد مثبت و منفی، ارزش معاملات، صف‌ها و میانهٔ P/E."""
    data = live_market() if market is None else market
    data = stocks_only(data)
    data = data[data["value"] > 0]  # نماد بی‌معامله میانه را صفر می‌کرد
    data = data.assign(up=data["change_pct"] > 0, down=data["change_pct"] < 0,
                       positive_pe=data["pe"].where(data["pe"] > 0))
    result = data[data["sector_code"] != ""].groupby("sector_code").agg(
        symbols=("symbol", "count"), advancers=("up", "sum"), decliners=("down", "sum"),
        value=("value", "sum"), buy_queues=("buy_queue", "sum"),
        sell_queues=("sell_queue", "sum"), median_change_pct=("change_pct", "median"),
        median_pe=("positive_pe", "median"))
    return result.sort_values("value", ascending=False)


def sector_names() -> dict[str, str]:
    """کد صنعت ← نام، از فهرست زندهٔ شاخص‌ها (مثل «27-فلزات اساسی»)."""
    names = {}
    for title in tsetmc.get_indices_live()["name"].astype(str):
        match = re.search(r"\d{2}", title)
        if match and not title.startswith("شاخص"):
            names[match.group()] = title.replace(match.group(), "").strip(" -")
    return names


_STOCK_TYPES = (300, 303, 309, 313)  # سهام بورس، فرابورس، پایه، بازار کوچک و متوسط


def stocks_only(market: pd.DataFrame) -> pd.DataFrame:
    """فقط سهام؛ اگر نوع ابزار در داده نباشد همان جدول برمی‌گردد."""
    if "paper_type" not in market.columns:
        return market
    kind = pd.to_numeric(market["paper_type"], errors="coerce")
    return market[kind.isin(_STOCK_TYPES)] if kind.notna().any() else market


def market_breadth(market: pd.DataFrame | None = None) -> dict[str, float]:
    """مثبت و منفی، صف‌ها و ارزش معاملات **سهام** معامله‌شده.

    ``total_value`` ارزش همهٔ ابزارها (صندوق، اوراق و اختیار هم) است.
    """
    everything = live_market() if market is None else market
    data = stocks_only(everything)
    traded = data[data["value"] > 0]
    return {
        "traded": len(traded),
        "advancers": int((traded["change_pct"] > 0).sum()),
        "decliners": int((traded["change_pct"] < 0).sum()),
        "buy_queues": int(traded["buy_queue"].sum()),
        "sell_queues": int(traded["sell_queue"].sum()),
        "buy_queue_value": float(traded.loc[traded["buy_queue"], "queue_value"].sum()),
        "sell_queue_value": float(traded.loc[traded["sell_queue"], "queue_value"].sum()),
        "value": float(traded["value"].sum()),
        "total_value": float(everything["value"].sum()),
    }


def market_report(market: pd.DataFrame | None = None, *, top: int = 5) -> str:
    """متن آمادهٔ خلاصهٔ بازار برای چاپ یا ارسال در ربات."""
    data = live_market() if market is None else market
    stats = market_breadth(data)
    if not stats["traded"]:
        return "معامله‌ای ثبت نشده است (بازار بسته یا پیش از شروع معاملات)."
    lines = [
        "گزارش بازار",
        f"سهام معامله‌شده: {stats['traded']:,}",
        f"مثبت: {stats['advancers']:,} | منفی: {stats['decliners']:,}",
        f"صف خرید: {stats['buy_queues']:,} ({stats['buy_queue_value'] / 1e10:,.0f} میلیارد تومان)",
        f"صف فروش: {stats['sell_queues']:,} ({stats['sell_queue_value'] / 1e10:,.0f} میلیارد تومان)",
        f"ارزش معاملات سهام: {stats['value'] / 1e10:,.0f} میلیارد تومان",
        f"ارزش همهٔ ابزارها: {stats['total_value'] / 1e10:,.0f} میلیارد تومان",
        "",
        "صنایع پرارزش (میانهٔ تغییر):",
    ]
    try:
        names = sector_names()
    except Exception:  # بدون نام، کد صنعت نشان داده می‌شود
        names = {}
    for code, row in industry_snapshot(data).head(top).iterrows():
        lines.append(f"• {names.get(code, code)}: {row['median_change_pct']:+.2f}٪")
    try:
        from .market_events import get_index_effect
        effects = get_index_effect(top=5)
        if len(effects):
            lines += ["", "اثرگذارترین نمادها بر شاخص:"]
            lines += [f"• {r.symbol}: {r.effect:+,.0f}" for r in effects.itertuples()]
    except Exception:  # نبود این بخش نباید گزارش را از کار بیندازد
        pass
    return "\n".join(lines)


__all__ = ["enrich_market", "live_market", "industry_snapshot", "sector_names",
           "market_breadth", "market_report", "stocks_only"]
