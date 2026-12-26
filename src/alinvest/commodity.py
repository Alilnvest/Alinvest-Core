"""بورس کالا (ime.co.ir) و بورس انرژی (iee.ir).

تاریخ‌ها رشتهٔ شمسی ``YYYY/MM/DD`` هستند. هر دو بورس پس از پایان جلسه منتشر
می‌کنند و پنجشنبه و جمعه داده ندارند. سرویس‌ها غیررسمی‌اند و ممکن است تغییر کنند.
"""
from __future__ import annotations

import json
import time
from typing import Any

import pandas as pd
import requests

from . import http, tsetmc
from .exceptions import CodalParsingError, NetworkError
from .utils import validate_jdate

_IME = "https://www.ime.co.ir/SubSystems/IME/Services/Home/imedata.asmx/GetAmareMoamelatList"
_IEE = "https://webapi.iee.ir/api/PhysicalMarket/"
_HEADERS = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
# حجم‌ها تن، price ریال بر کیلوگرم، total_value هزار ریال
_IME_COLUMNS = {
    "date": "date", "Symbol": "symbol", "GoodsName": "goods", "ProducerName": "producer",
    "Talar": "hall", "ContractType": "contract", "ArzeBasePrice": "base_price",
    "arze": "offered", "taghaza": "demand", "Quantity": "volume", "Price": "price",
    "MinPrice": "min_price", "MaxPrice": "max_price", "TotalPrice": "total_value",
}
_IME_NUMBERS = ("base_price", "offered", "demand", "volume", "price", "min_price",
                "max_price", "total_value")
# واحدها در هر ردیف متفاوت‌اند: volume_unit و price_unit را ببینید.
_IEE_COLUMNS = {
    "tradeDateShamsi": "date", "energySymbol": "symbol", "instrumentDisplayName": "goods",
    "supplierName": "supplier", "contractType": "contract", "basePrice": "base_price",
    "auctionVolume": "offered", "totalTradedVolume": "volume", "tradedAveragePrice": "price",
    "tradeMinPrice": "min_price", "tradeMaxPrice": "max_price", "totalValueRials": "total_value",
    "volumeUnitTitle": "volume_unit", "priceUnitTitle": "price_unit",
}
_IEE_NUMBERS = ("base_price", "offered", "volume", "price", "min_price", "max_price",
                "total_value")


def _frame(rows: list[dict], columns: dict[str, str], numbers: tuple[str, ...],
           source: str) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=list(columns.values()))
    missing = [key for key in columns if key not in rows[0]]
    if missing:  # تغییر ساختار منبع نباید به ستون خالیِ بی‌صدا تبدیل شود
        raise CodalParsingError(f"ساختار پاسخ {source} تغییر کرده؛ فیلدهای مفقود: {missing}")
    out = pd.DataFrame(rows)[list(columns)].rename(columns=columns)
    for name in numbers:
        out[name] = pd.to_numeric(out[name].astype(str).str.replace(",", "", regex=False),
                                  errors="coerce")
    return out


def _range(from_date: str, to_date: str | None) -> tuple[str, str]:
    start = validate_jdate(from_date, param_name="from_date")
    end = validate_jdate(to_date or from_date, param_name="to_date")
    if end < start:
        raise ValueError("to_date نباید پیش از from_date باشد")
    return start, end


def get_commodity_trades(from_date: str, to_date: str | None = None) -> pd.DataFrame:
    """معاملات و عرضه‌های بازار فیزیکی بورس کالا در بازهٔ تاریخ."""
    start, end = _range(from_date, to_date)
    body = {"Language": 8, "fari": False, "GregorianFromDate": start, "GregorianToDate": end,
            "MainCat": 0, "Cat": 0, "SubCat": 0, "Producer": 0}
    time.sleep(http.MIN_DELAY)
    try:
        response = requests.post(_IME, json=body, headers=_HEADERS, timeout=http.TIMEOUT)
        response.raise_for_status()
        rows = json.loads(response.json()["d"])
    except requests.RequestException as exc:
        raise NetworkError(f"بورس کالا در دسترس نیست ({type(exc).__name__})", url=_IME) from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise CodalParsingError("پاسخ بورس کالا خوانا نیست", url=_IME) from exc
    return _frame(rows, _IME_COLUMNS, _IME_NUMBERS, "بورس کالا")


def _iee(path: str, params: dict[str, Any], use_cache: bool) -> tuple[list[dict], bool]:
    response = http.get(_IEE + path, params={"Lang": "fa", **params}, headers=_HEADERS,
                        cache_ttl=120, use_cache=use_cache)
    try:
        payload = response.json()
        rows = payload["results"]
        meta = payload.get("pagedMetaData") or [{}]
    except (ValueError, KeyError, TypeError) as exc:
        raise CodalParsingError("پاسخ بورس انرژی خوانا نیست", url=_IEE + path) from exc
    return rows or [], bool((meta[0] or {}).get("hasNext"))


def get_energy_trades(from_date: str, to_date: str | None = None, *,
                      max_pages: int = 10, use_cache: bool = True) -> pd.DataFrame:
    """نتیجهٔ حراج‌های رینگ فیزیکی بورس انرژی در بازهٔ تاریخ."""
    start, end = _range(from_date, to_date)
    rows: list[dict] = []
    for page in range(1, max_pages + 1):
        chunk, more = _iee("GetTradesStatistics", {"PageNumber": page, "PageSize": 1000,
                                                   "FromDate": start, "ToDate": end}, use_cache)
        rows += chunk
        if not more:
            break
    return _frame(rows, _IEE_COLUMNS, _IEE_NUMBERS, "بورس انرژی")


def get_energy_offers(*, use_cache: bool = True) -> pd.DataFrame:
    """حراج‌های فیزیکی اعلام‌شدهٔ بورس انرژی (ستون‌های خام منبع)."""
    rows, _ = _iee("GetPhysicalMarketOffersAuction", {"PageNumber": 1, "PageSize": 50}, use_cache)
    return pd.DataFrame(rows)


def get_listed_instruments(market: str, *, use_cache: bool = True) -> pd.DataFrame:
    """ابزارهای درج‌شدهٔ ``commodity`` یا ``energy`` در دیده‌بان (صندوق، سلف، گواهی)."""
    flows = {"commodity": 7, "energy": 6}
    if market not in flows:
        raise ValueError("market باید commodity یا energy باشد")
    frame = tsetmc.get_market_watch_json(use_cache=use_cache)
    return frame[pd.to_numeric(frame["flow"], errors="coerce") == flows[market]].reset_index(drop=True)


__all__ = ["get_commodity_trades", "get_energy_trades", "get_energy_offers",
           "get_listed_instruments"]
