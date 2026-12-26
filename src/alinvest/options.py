"""زنجیرهٔ اختیار معامله از دیده‌بان TSETMC، همراه بلک‌شولز و نوسان ضمنی.

مشخصات قرارداد از نام کامل نماد خوانده می‌شود، مثل
«اختيارخ شستا-1000-1405/10/24». نامی که خوانده نشود حدس زده نمی‌شود.
اندازهٔ قرارداد و سود تقسیمی در محاسبه لحاظ نشده‌اند.
"""
from __future__ import annotations

import datetime as dt
import math
import re

import pandas as pd

from . import tsetmc
from .dividends import _meeting_date
from .utils import _DIGIT_MAP, normalize_fa


def parse_option_name(name: str) -> dict | None:
    """نوع، دارایی پایه، قیمت اعمال و سررسید از نام قرارداد؛ نامعتبر ``None``."""
    text = str(name or "").translate(_DIGIT_MAP).replace("ي", "ی")
    match = re.match(r"^\s*اختیار\s*([خف])\s*\.?\s*(.+?)\s*-\s*(\d+)\s*-\s*([\d/]+)\s*$", text)
    if not match:
        return None
    kind, underlying, strike, raw = match.groups()
    digits = raw.replace("/", "")
    if len(digits) == 6:
        digits = "14" + digits
    if len(digits) != 8 or int(strike) <= 0:
        return None
    expiry = _meeting_date(f"{digits[:4]}/{digits[4:6]}/{digits[6:]}")
    if expiry is None:
        return None
    return {"type": "call" if kind == "خ" else "put", "underlying": underlying,
            "strike": float(strike), "expiry": expiry[0], "expiry_jalali": expiry[1]}


def black_scholes(spot: float, strike: float, years: float, rate: float, sigma: float,
                  kind: str = "call") -> dict[str, float]:
    """قیمت و یونانی‌ها (اروپایی، بدون سود تقسیمی)؛ theta روزانه و vega برای ۱٪."""
    if min(spot, strike, years, sigma) <= 0 or kind not in ("call", "put"):
        raise ValueError("ورودی بلک‌شولز باید مثبت و kind برابر call یا put باشد")
    root = sigma * math.sqrt(years)
    d1 = (math.log(spot / strike) + (rate + sigma * sigma / 2) * years) / root
    d2 = d1 - root
    cdf = lambda x: (1 + math.erf(x / math.sqrt(2))) / 2  # noqa: E731
    pdf = math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi)
    discount = strike * math.exp(-rate * years)
    sign = 1 if kind == "call" else -1
    price = sign * (spot * cdf(sign * d1) - discount * cdf(sign * d2))
    theta = -spot * pdf * sigma / (2 * math.sqrt(years)) - sign * rate * discount * cdf(sign * d2)
    return {"price": price, "delta": sign * cdf(sign * d1), "gamma": pdf / (spot * root),
            "vega": spot * pdf * math.sqrt(years) / 100, "theta": theta / 365}


def implied_volatility(price: float, spot: float, strike: float, years: float, rate: float,
                       kind: str = "call") -> float | None:
    """نوسان ضمنی سالانه؛ اگر قیمت با هیچ نوسانی (۰٫۱٪ تا ۵۰۰٪) نخواند ``None``."""
    if min(price, spot, strike, years) <= 0:
        return None
    low, high = 0.001, 5.0
    value = lambda s: black_scholes(spot, strike, years, rate, s, kind)["price"]  # noqa: E731
    if not value(low) <= price <= value(high):
        return None
    for _ in range(100):
        middle = (low + high) / 2
        if value(middle) < price:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def option_chain(underlying: str | None = None, *, rate: float = 0.30,
                 market: pd.DataFrame | None = None, today: dt.date | None = None) -> pd.DataFrame:
    """قراردادهای باز با سربه‌سر، ارزش زمانی، اهرم، نوسان ضمنی و دلتا.

    ``rate`` نرخ بدون ریسک **فرضی** سالانه است؛ مقدار دلخواه خود را بدهید.
    """
    data = tsetmc.get_market_watch_json() if market is None else market
    today = today or dt.date.today()
    prices = {}
    for record in data.to_dict("records"):
        # در بازار بسته آخرین معامله صفر است؛ قیمت پایانی یا دیروز ملاک می‌شود.
        for column in ("last_price", "adj_close", "yesterday_price"):
            value = record.get(column)
            if value is not None and value > 0:
                prices[normalize_fa(str(record["symbol"]))] = value
                break
    wanted = normalize_fa(underlying) if underlying else None
    rows = []
    for row in data.to_dict("records"):
        spec = parse_option_name(row.get("name"))
        if not spec or spec["expiry"] < today:
            continue
        base = normalize_fa(spec["underlying"])
        if wanted and base != wanted:
            continue
        spot = prices.get(base) or None
        # بدون معاملهٔ امروز، «آخرین قیمت» کهنه است و نوسان ضمنی بی‌معنا می‌شود.
        volume = row.get("volume")
        price = (row.get("last_price") or None) if volume is None or volume > 0 else None
        days = (spec["expiry"] - today).days
        item = {"symbol": row["symbol"], **spec, "days": days, "price": price, "spot": spot,
                "volume": row.get("volume"), "value": row.get("value"), "breakeven": None,
                "time_value": None, "leverage": None, "iv": None, "delta": None}
        if spot and price:
            sign = 1 if spec["type"] == "call" else -1
            item["breakeven"] = spec["strike"] + sign * price
            item["time_value"] = price - max(0.0, sign * (spot - spec["strike"]))
            item["leverage"] = spot / price
            years = days / 365
            item["iv"] = implied_volatility(price, spot, spec["strike"], years, rate, spec["type"])
            if item["iv"]:
                item["delta"] = black_scholes(spot, spec["strike"], years, rate,
                                              item["iv"], spec["type"])["delta"]
        rows.append(item)
    out = pd.DataFrame(rows)
    for column in ("price", "spot", "breakeven", "time_value", "leverage", "iv", "delta"):
        if rows:
            out[column] = pd.to_numeric(out[column], errors="coerce")
    return out.sort_values(["underlying", "expiry", "strike", "type"]).reset_index(drop=True) \
        if rows else out


__all__ = ["parse_option_name", "black_scholes", "implied_volatility", "option_chain"]
