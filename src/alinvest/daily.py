"""گزارش روزانهٔ آماده برای ربات: بازار، دیده‌بان شما و توقف‌ها."""
from __future__ import annotations

import datetime as dt
from collections.abc import Iterable

from . import live, market_events
from .utils import normalize_fa


def _watchlist(market, symbols: list[str]) -> list[str]:
    rows = {normalize_fa(str(r["symbol"])): r for r in market.to_dict("records")}
    lines = ["دیده‌بان شما:"]
    for name in symbols:
        row = rows.get(normalize_fa(name))
        if row is None:
            lines.append(f"• {name}: پیدا نشد")
            continue
        change = row["change_pct"]
        text = "بدون معامله" if change != change else f"{row['last_price']:,.0f} ({change:+.2f}٪)"
        queue = " | صف خرید" if row["buy_queue"] else " | صف فروش" if row["sell_queue"] else ""
        lines.append(f"• {name}: {text}{queue}")
    return lines


def daily_report(symbols: Iterable[str] = (), *, today: dt.date | None = None) -> str:
    """خلاصهٔ بازار، وضعیت ``symbols`` و توقف و بازگشایی‌های امروز.

    خطای یک بخش بقیه را متوقف نمی‌کند و در متن گزارش می‌شود.
    """
    names = [s.strip() for s in symbols if s and s.strip()]
    today = today or dt.date.today()
    parts: list[str] = []
    try:
        market = live.live_market(use_cache=False)
        parts.append(live.market_report(market))
        if names:
            parts.append("\n".join(_watchlist(market, names)))
    except Exception as exc:
        parts.append(f"⚠ دیده‌بان در دسترس نیست ({type(exc).__name__})")
    try:
        lines = []
        for flow in (1, 2):
            table = market_events.get_supervisor_messages(flow=flow, use_cache=False)
            for row in table.to_dict("records"):
                when = row["datetime"]
                if row["kind"] in ("halt", "reopen") and when == when and when.date() == today:
                    lines.append(f"• {row['title']}")
        if lines:
            parts.append("\n".join(["توقف و بازگشایی امروز:", *dict.fromkeys(lines)]))
    except Exception as exc:
        parts.append(f"⚠ پیام‌های ناظر در دسترس نیست ({type(exc).__name__})")
    return "\n\n".join(parts)


__all__ = ["daily_report"]
