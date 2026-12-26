"""NAV و حباب صندوق‌های قابل معامله."""
from __future__ import annotations

from typing import Any

from . import tsetmc
from .exceptions import CodalNotFoundError

_URL = "https://cdn.tsetmc.com/api/Fund/GetETFByInsCode/{inscode}"


def get_fund_nav(symbol: str, *, use_cache: bool = True) -> dict[str, Any]:
    """NAV ابطال و صدور، قیمت آخرین معامله و حباب (درصد نسبت به NAV ابطال).

    ``nav_date`` را با تاریخ قیمت مقایسه کنید؛ NAV کهنه حباب گمراه‌کننده می‌دهد.
    """
    inscode = tsetmc.resolve_symbol(symbol, use_cache=use_cache).inscode
    payload = tsetmc._get_json(_URL.format(inscode=inscode), cache_ttl=60, use_cache=use_cache)
    fund = (payload or {}).get("etf") or {}
    redemption = float(fund.get("pRedTran") or 0)
    if redemption <= 0:
        raise CodalNotFoundError(f"NAV برای «{symbol}» پیدا نشد (صندوق قابل معامله نیست؟)",
                                 symbol=symbol)
    info = tsetmc.get_closing_info(symbol)
    price = float(info.get("close") or 0) or None
    subscription = float(fund.get("pSubTran") or 0) or None
    return {
        "symbol": symbol,
        "nav_redemption": redemption,
        "nav_subscription": subscription,
        "nav_date": str(fund.get("deven") or "") or None,
        "nav_time": str(fund.get("hEven") or "") or None,
        "price": price,
        "bubble_pct": round((price / redemption - 1) * 100, 2) if price else None,
    }


__all__ = ["get_fund_nav"]
