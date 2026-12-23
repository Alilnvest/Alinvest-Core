"""دریافت دادهٔ بازار از TSETMC (تابلو معاملات بورس تهران).

این ماژول از نو و بر اساس endpointهای واقعیِ تأییدشده با پروب آنلاین
(۲۳ دسامبر ۲۰۲۶) نوشته شده است؛ کدِ هیچ کتابخانهٔ دیگری کپی نشده.
همهٔ درخواست‌ها از ``http.get`` خودِ کتابخانه می‌گذرند تا کش، فاصله‌گذاریِ
مؤدبانه، retry روی 429/5xx و circuit-breakerِ موجود یک‌جا اعمال شود.

اصول:
  - نماد همیشه زنده روی ``search.aspx`` حل می‌شود (نه از فایلِ ایستا)؛
    شناسه‌های قدیمی نماد هم برای سابقهٔ کامل قیمت کنار گذاشته می‌شوند.
  - دادهٔ ناموجود هرگز «۰» نشان داده نمی‌شود؛ یا ``None``/سطرِ خالی برمی‌گردد
    یا استثنا پرتاب می‌شود.
  - منشأ و زمانِ داده در ستون‌های ``source`` و ``fetched_at`` ثبت می‌شود.
"""
from __future__ import annotations

import datetime as _dt
import io
import json
import re
import threading
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from . import http as _http
from .exceptions import CodalNotFoundError, CodalParsingError

__all__ = [
    "SOURCE_TSETMC",
    "SymbolInfo",
    "resolve_symbol",
    "search_symbols",
    "last_trade_day",
    "get_instrument_info",
    "get_price_history",
    "get_index_history",
    "get_orderbook",
    "get_trade_details",
    "get_shareholders",
    "get_client_types",
    "get_market_watch",
    "get_key_stats",
    "clear_tsetmc_cache",
    "get_client_type_history",
    "get_share_changes",
    "get_dps",
    "get_daily_list",
    "get_closing_info",
    "get_trade_intraday",
    "get_best_limits_now",
    "get_indices_live",
    "get_index_b2_history",
    "get_market_overview",
    "get_market_watch_json",
    "apply_gap_adjustment",
    "apply_capital_adjustment",
]

SOURCE_TSETMC = "tsetmc"

# --- نشانی endpointها (همه با پروب آنلاین ۲۰۲۶-۱۲-۲۳ تأیید شدند) -----------
_BASE = "https://old.tsetmc.com"
_CDN = "https://cdn.tsetmc.com"
_SERVICE = "https://service.tsetmc.com"

_URL_LAST_TRADE_DAY = _SERVICE + "/tsev2/data/TseClient2.aspx?t=LastPossibleDeven"
_URL_SEARCH = _BASE + "/tsev2/data/search.aspx?skey={symbol}"
_URL_EXPORT_TXT = _BASE + "/tsev2/data/Export-txt.aspx?t=i&a=1&b=0&i={inscode}"
_URL_INDEX_HISTORY = _BASE + "/tsev2/chart/data/IndexFinancial.aspx?i={inscode}&t=ph"
_URL_INSTRUMENT_INFO = _CDN + "/api/Instrument/GetInstrumentInfo/{inscode}"
_URL_BEST_LIMITS = _CDN + "/api/BestLimits/{inscode}/{date}"
_URL_TRADE_HISTORY = _CDN + "/api/Trade/GetTradeHistory/{inscode}/{date}/true"
_URL_SHAREHOLDER = _CDN + "/api/Shareholder/{inscode}/{date}"
_URL_CLIENT_TYPE = _BASE + "/tsev2/data/clienttype.aspx?i={inscode}"
_URL_MARKET_WATCH = _BASE + "/tsev2/data/MarketWatchInit.aspx?h=0&r=0"
_URL_INST_VALUE = _BASE + "/tsev2/data/InstValue.aspx?t=a"

# --- endpointهای جدید نسخهٔ ۲.۱ (همه با پروب آنلاین ۲۰۲۶-۱۲-۲۳ تأیید شدند) ---
_URL_CLIENT_TYPE_HISTORY = _CDN + "/api/ClientType/GetClientTypeHistory/{inscode}"
_URL_SHARE_CHANGE = _CDN + "/api/Instrument/GetInstrumentShareChange/{inscode}"
_URL_DPS = _CDN + "/api/Instrument/GetInstrumentDPS/{inscode}"
_URL_DAILY_LIST = _CDN + "/api/ClosingPrice/GetClosingPriceDailyList/{inscode}/0"
_URL_CLOSING_INFO = _CDN + "/api/ClosingPrice/GetClosingPriceInfo/{inscode}"
_URL_TRADE_INTRADAY = _CDN + "/api/Trade/GetTradeIntraDay/{inscode}"
_URL_BEST_LIMITS_NOW = _CDN + "/api/BestLimits/{inscode}"
_URL_INSTRUMENT_SEARCH = _CDN + "/api/Instrument/GetInstrumentSearch/{query}"
_URL_INDICES_LIVE = _CDN + "/api/Index/GetIndexB1LastAll/0/1"
_URL_INDEX_B2_HISTORY = _CDN + "/api/Index/GetIndexB2History/{inscode}"
_URL_MARKET_OVERVIEW = _CDN + "/api/MarketData/GetMarketOverview/{flow}"
_URL_MARKET_WATCH_JSON = _CDN + "/api/ClosingPrice/GetMarketWatch"

_JSON_HEADERS = {"Accept": "application/json, text/plain, */*"}

# شناسهٔ شاخص کل (برای get_index_history با نام «شاخص کل»)
TOTAL_INDEX_ID = "32097828799138957"
INDEX_IDS: dict[str, str] = {
    "شاخص کل": TOTAL_INDEX_ID,
    "شاخص کل هم‌وزن": "6713004277722155",
    "شاخص قیمت وزنی-ارزشی": "4271786718896630",
    "شاخص قیمت هم‌وزن": "7902083258735559",
}

# فاصلهٔ کش: نماد و شناسه‌ها پایدارند؛ دادهٔ بازار لحظه‌ای نباید کشِ طولانی شود.
_TTL_SYMBOL = 7 * 24 * 3600.0
_TTL_STATIC = 24 * 3600.0
_TTL_MARKET = 60.0
_TTL_DAY = 6 * 3600.0


def _now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def _to_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        out = float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return out


_ARABIC_TO_PERSIAN = str.maketrans({"ي": "ی", "ك": "ک", "ة": "ه", "ؤ": "و", "إ": "ا", "أ": "ا"})
_ZWNJ = "‌"


def _normalize_symbol(text: str) -> str:
    text = str(text).translate(_ARABIC_TO_PERSIAN).replace(_ZWNJ, "").strip()
    return re.sub(r"\s+", " ", text)


def _get_text(url: str, *, cache_ttl: float | None, use_cache: bool = True,
              headers: dict[str, str] | None = None) -> str:
    resp = _http.get(url, headers=headers, cache_ttl=cache_ttl, use_cache=use_cache)
    return resp.text or ""


def _get_json(url: str, *, cache_ttl: float | None, use_cache: bool = True) -> Any:
    text = _get_text(url, cache_ttl=cache_ttl, use_cache=use_cache, headers=_JSON_HEADERS)
    if not text.strip():
        raise CodalParsingError("پاسخ خالی از TSETMC برگشت", url=url)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise CodalParsingError(f"پاسخ JSON از TSETMC پارس نشد: {exc}", url=url) from exc


# --------------------------------------------------------------------------- #
#  حل نماد (زنده، از search.aspx)                                            #
# --------------------------------------------------------------------------- #
@dataclass(frozen=True, slots=True)
class SymbolInfo:
    """نتیجهٔ حلِ یک نماد: شناسهٔ فعال + شناسه‌های قدیمی (برای سابقهٔ کامل)."""

    symbol: str
    name: str
    inscode: str
    c_isin: str = ""
    old_inscodes: tuple[str, ...] = field(default_factory=tuple)
    flow: int | None = None
    source: str = SOURCE_TSETMC
    fetched_at: str = ""

    @property
    def all_inscodes(self) -> tuple[str, ...]:
        return (self.inscode, *self.old_inscodes) if self.inscode else self.old_inscodes


_symbol_cache: dict[str, SymbolInfo] = {}
_symbol_lock = threading.Lock()


def clear_tsetmc_cache() -> None:
    """کشِ حلِ نماد در حافظه و کشِ HTTP کتابخانه را پاک می‌کند."""
    with _symbol_lock:
        _symbol_cache.clear()
    _http.clear_cache()


def _parse_search_response(text: str, symbol: str) -> SymbolInfo:
    """فرمت search.aspx: سطرهای «نماد,نام,inscode,شناسهٔ۲,شناسهٔ۳,...,کدفعال,...» با جداکنندهٔ «;»."""
    wanted = _normalize_symbol(symbol)
    active: SymbolInfo | None = None
    old: list[str] = []
    for row in text.split(";"):
        parts = [p.strip() for p in row.split(",")]
        if len(parts) < 3 or not parts[2]:
            continue
        if _normalize_symbol(parts[0]) != wanted:
            continue
        is_active = len(parts) > 7 and parts[7] == "1"
        if is_active and active is None:
            active = SymbolInfo(
                symbol=_normalize_symbol(parts[0]),
                name=parts[1],
                inscode=parts[2],
                c_isin=parts[3] if len(parts) > 3 else "",
                flow=int(parts[6]) if len(parts) > 6 and parts[6].lstrip("-").isdigit() else None,
                source=SOURCE_TSETMC,
                fetched_at=_now_iso(),
            )
        elif parts[2] not in old:
            old.append(parts[2])
    if active is None:
        raise CodalNotFoundError(f"نماد «{symbol}» در TSETMC پیدا نشد", symbol=symbol)
    if active.inscode in old:
        old.remove(active.inscode)
    return SymbolInfo(
        symbol=active.symbol, name=active.name, inscode=active.inscode,
        c_isin=active.c_isin, old_inscodes=tuple(old), flow=active.flow,
        source=SOURCE_TSETMC, fetched_at=_now_iso(),
    )


def resolve_symbol(symbol: str, *, use_cache: bool = True) -> SymbolInfo:
    """نماد را زنده روی TSETMC حل می‌کند؛ شناسه‌های قدیمی هم برمی‌گردند.

    اگر ورودی خودش شناسهٔ عددی باشد (مثلاً خروجی قبلیِ ``resolve_symbol``)،
    مستقیم برگردانده می‌شود و هیچ درخواستی زده نمی‌شود.
    """
    symbol = str(symbol).strip()
    if not symbol:
        raise ValueError("symbol نباید خالی باشد")
    if symbol.isdigit() and len(symbol) >= 10:
        return SymbolInfo(symbol="", name="", inscode=symbol, source=SOURCE_TSETMC,
                          fetched_at=_now_iso())
    key = _normalize_symbol(symbol)
    if use_cache:
        with _symbol_lock:
            hit = _symbol_cache.get(key)
        if hit is not None:
            return hit
    text = _get_text(_URL_SEARCH.format(symbol=key), cache_ttl=_TTL_SYMBOL,
                     use_cache=use_cache)
    info = _parse_search_response(text, symbol)
    with _symbol_lock:
        _symbol_cache[key] = info
    return info


def search_symbols(query: str, *, limit: int = 20) -> list[SymbolInfo]:
    """جست‌وجوی نمادهای مشابه (برای autocomplete و رفع ابهام نام نماد)."""
    query = str(query).strip()
    if not query:
        return []
    text = _get_text(_URL_SEARCH.format(symbol=_normalize_symbol(query)),
                     cache_ttl=_TTL_SYMBOL)
    out: list[SymbolInfo] = []
    seen: set[str] = set()
    for row in text.split(";"):
        parts = [p.strip() for p in row.split(",")]
        if len(parts) < 3 or not parts[2] or parts[2] in seen:
            continue
        seen.add(parts[2])
        out.append(SymbolInfo(
            symbol=_normalize_symbol(parts[0]), name=parts[1], inscode=parts[2],
            c_isin=parts[3] if len(parts) > 3 else "",
            flow=int(parts[6]) if len(parts) > 6 and parts[6].lstrip("-").isdigit() else None,
            source=SOURCE_TSETMC, fetched_at=_now_iso(),
        ))
        if len(out) >= max(1, int(limit)):
            break
    return out


def _resolve_inscodes(symbol: str) -> tuple[str, tuple[str, ...]]:
    info = resolve_symbol(symbol)
    return info.inscode, info.old_inscodes


# --------------------------------------------------------------------------- #
#  روز معاملاتی و اطلاعات نماد                                               #
# --------------------------------------------------------------------------- #
def last_trade_day(*, use_cache: bool = True) -> _dt.date:
    """آخرین روز معاملاتیِ ثبت‌شده در TSETMC (خروجی: «20261222;20261222»)."""
    text = _get_text(_URL_LAST_TRADE_DAY, cache_ttl=_TTL_MARKET, use_cache=use_cache)
    first = text.strip().split(";")[0].strip()
    try:
        return _dt.datetime.strptime(first, "%Y%m%d").date()
    except ValueError as exc:
        raise CodalParsingError(f"آخرین روز معاملاتی پارس نشد: {first!r}", url=_URL_LAST_TRADE_DAY) from exc


def get_instrument_info(symbol: str) -> dict[str, Any]:
    """اطلاعات کامل یک نماد از API جدید cdn (EPS برآوردی، P/E گروه، PSR، دامنه نوسان و …).

    کلیدهای خالیِ منبع با ``None`` برمی‌گردند، هرگز صفرِ ساختگی ساخته نمی‌شود.
    """
    inscode, _ = _resolve_inscodes(symbol)
    data = _get_json(_URL_INSTRUMENT_INFO.format(inscode=inscode), cache_ttl=_TTL_MARKET)
    info = (data or {}).get("instrumentInfo") or {}
    if not info:
        raise CodalParsingError("instrumentInfo در پاسخ TSETMC خالی بود",
                                url=_URL_INSTRUMENT_INFO.format(inscode=inscode))
    eps = info.get("eps") or {}
    sector = info.get("sector") or {}
    threshold = info.get("staticThreshold") or {}
    return {
        "inscode": inscode,
        "eps_estimated": _to_float(eps.get("estimatedEPS")),
        "eps_value": _to_float(eps.get("epsValue")),
        "sector_pe": _to_float(eps.get("sectorPE")),
        "psr": _to_float(eps.get("psr")),
        "sector_code": (sector.get("cSecVal") or "").strip() or None,
        "sector_name": sector.get("lSecVal") or None,
        "min_week": _to_float(info.get("minWeek")),
        "max_week": _to_float(info.get("maxWeek")),
        "min_year": _to_float(info.get("minYear")),
        "max_year": _to_float(info.get("maxYear")),
        "price_min_allowed": _to_float(threshold.get("psGelStaMin")),
        "price_max_allowed": _to_float(threshold.get("psGelStaMax")),
        "source": SOURCE_TSETMC,
        "fetched_at": _now_iso(),
    }


# --------------------------------------------------------------------------- #
#  سابقهٔ روزانهٔ قیمت و شاخص                                                 #
# --------------------------------------------------------------------------- #
_HISTORY_COLUMNS = ["date", "open", "high", "low", "close", "adj_close",
                    "value", "volume", "count", "openint", "yesterday", "last_price"]


def _parse_export_txt(text: str) -> pd.DataFrame:
    if not text.strip():
        return pd.DataFrame(columns=_HISTORY_COLUMNS + ["jdate"])
    df = pd.read_csv(io.StringIO(text), sep=",")
    df.columns = [str(c).strip() for c in df.columns]
    rename = {
        "<DTYYYYMMDD>": "date", "<FIRST>": "open", "<HIGH>": "high", "<LOW>": "low",
        "<LAST>": "close", "<CLOSE>": "adj_close", "<VALUE>": "value",
        "<VOL>": "volume", "<OPENINT>": "count", "<PER>": "openint",
        "<OPEN>": "yesterday",
    }
    df = df.rename(columns=rename)
    keep = [c for c in _HISTORY_COLUMNS if c in df.columns]
    df = df[keep].copy()
    df["date"] = pd.to_datetime(df["date"].astype(str), format="%Y%m%d", errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    for col in keep:
        if col != "date":
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def _add_jdate(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "date" not in df.columns:
        df["jdate"] = pd.Series(dtype="object")
        return df
    try:
        import jdatetime  # وابستگیِ موجود کتابخانه
    except ImportError:  # pragma: no cover
        df["jdate"] = df["date"].dt.strftime("%Y/%m/%d")
        return df
    df = df.copy()
    df["jdate"] = [jdatetime.date.fromgregorian(date=d.date()).strftime("%Y/%m/%d")
                   if pd.notna(d) else None for d in df["date"]]
    return df


def get_price_history(symbol: str, *, include_jdate: bool = True,
                      use_cache: bool = True,
                      adjust: str = "none") -> pd.DataFrame:
    """سابقهٔ روزانهٔ نماد (OHLCV)؛ شناسه‌های قدیمی نماد هم به هم چسبانده می‌شوند.

    ستون‌ها: ``date`` (میلادی)، ``jdate`` (شمسی، اختیاری)، ``open, high, low,
    close`` (قیمت آخرین معامله)، ``adj_close`` (قیمت پایانی)، ``yesterday``،
    ``value, volume, count``، ``source`` و ``fetched_at``.

    با ``adjust="gap"`` تعدیل شکاف قیمت و با ``adjust="capital"`` تعدیل
    افزایش سرمایه روی خروجی اعمال می‌شود (پیش‌فرض ``"none"`` یعنی قیمت خام).
    """
    inscode, old_inscodes = _resolve_inscodes(symbol)
    frames: list[pd.DataFrame] = []
    for code in (inscode, *old_inscodes):
        text = _get_text(_URL_EXPORT_TXT.format(inscode=code),
                         cache_ttl=_TTL_DAY, use_cache=use_cache)
        part = _parse_export_txt(text)
        if not part.empty:
            frames.append(part)
    if not frames:
        raise CodalParsingError(f"سابقهٔ قیمت برای نماد «{symbol}» خالی برگشت",
                                url=_URL_EXPORT_TXT.format(inscode=inscode))
    df = (pd.concat(frames, ignore_index=True)
          .drop_duplicates(subset=["date"], keep="last")
          .sort_values("date").reset_index(drop=True))
    if include_jdate:
        df = _add_jdate(df)
    if adjust == "gap":
        df = apply_gap_adjustment(df)
    elif adjust == "capital":
        df = apply_capital_adjustment(df, get_share_changes(symbol, use_cache=use_cache))
    elif adjust not in (None, "none", ""):
        raise ValueError(f"adjust نامعتبر: {adjust!r} (مجاز: none, gap, capital)")
    df["source"] = SOURCE_TSETMC
    df["fetched_at"] = _now_iso()
    return df


def get_index_history(index: str = "شاخص کل", *, include_jdate: bool = True,
                      use_cache: bool = True) -> pd.DataFrame:
    """سابقهٔ یک شاخص مالی (پیش‌فرض: شاخص کل). نام شاخص یا شناسهٔ عددی پذیرفته می‌شود."""
    inscode = INDEX_IDS.get(str(index).strip(), str(index).strip())
    text = _get_text(_URL_INDEX_HISTORY.format(inscode=inscode),
                     cache_ttl=_TTL_DAY, use_cache=use_cache)
    rows = []
    for chunk in text.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = chunk.split(",")
        if len(parts) < 6:
            continue
        rows.append({
            "date_raw": parts[0], "high": _to_float(parts[1]), "low": _to_float(parts[2]),
            "open": _to_float(parts[3]), "close": _to_float(parts[4]),
            "volume": _to_float(parts[5]),
        })
    if not rows:
        raise CodalParsingError(f"سابقهٔ شاخص «{index}» خالی برگشت",
                                url=_URL_INDEX_HISTORY.format(inscode=inscode))
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df.pop("date_raw"), format="%Y%m%d", errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if include_jdate:
        df = _add_jdate(df)
    df["source"] = SOURCE_TSETMC
    df["fetched_at"] = _now_iso()
    return df


# --------------------------------------------------------------------------- #
#  عمق بازار، ریزمعاملات، سهامداران، حقیقی/حقوقی                             #
# --------------------------------------------------------------------------- #
def _coerce_date(value: _dt.date | str | None) -> _dt.date:
    if value is None:
        return last_trade_day()
    if isinstance(value, _dt.datetime):
        return value.date()
    if isinstance(value, _dt.date):
        return value
    text = str(value).strip().replace("/", "").replace("-", "")
    return _dt.datetime.strptime(text, "%Y%m%d").date()


def _walk_back_days(start: _dt.date, max_days: int = 14) -> list[_dt.date]:
    return [start - _dt.timedelta(days=i) for i in range(max_days)]


_ORDERBOOK_MAP = {
    "hEven": "time_raw", "refID": "ref_id", "number": "depth",
    "pMeDem": "bid_price", "pMeOf": "ask_price",
    "qTitMeDem": "bid_volume", "qTitMeOf": "ask_volume",
    "zOrdMeDem": "bid_count", "zOrdMeOf": "ask_count",
}


def _parse_best_limits(payload: Any, trade_date: _dt.date) -> pd.DataFrame:
    rows = (payload or {}).get("bestLimitsHistory") or []
    if not rows:
        return pd.DataFrame(columns=["datetime", "depth", "bid_price", "bid_volume",
                                     "bid_count", "ask_price", "ask_volume", "ask_count"])
    df = pd.DataFrame(rows).rename(columns=_ORDERBOOK_MAP)
    keep = [c for c in _ORDERBOOK_MAP.values() if c in df.columns]
    df = df[keep].copy()
    stamp = trade_date.strftime("%Y%m%d") + " " + df["time_raw"].astype(str).str.zfill(6)
    df["datetime"] = pd.to_datetime(stamp, format="%Y%m%d %H%M%S", errors="coerce")
    df = df.drop(columns=["time_raw"], errors="ignore")
    for col in ("depth", "bid_price", "bid_volume", "bid_count",
                "ask_price", "ask_volume", "ask_count"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return (df.sort_values(["datetime", "depth"]).reset_index(drop=True)
            if "datetime" in df.columns else df)


def get_orderbook(symbol: str, date: _dt.date | str | None = None, *,
                  walk_back: bool = True, use_cache: bool = True) -> pd.DataFrame:
    """عمق بازار (۵ مظنهٔ برتر در طول روز) برای یک نماد و روز معاملاتی.

    اگر آن روز داده‌ای نبود (تعطیلی/آخرین روز ناتمام)، تا ``walk_back`` روز
    به عقب می‌رود و اولین روزِ دارای داده را برمی‌گرداند.
    ستون‌ها: ``datetime, depth, bid_price, bid_volume, bid_count, ask_price,
    ask_volume, ask_count`` (+ ``source, fetched_at``).
    """
    inscode, _ = _resolve_inscodes(symbol)
    start = _coerce_date(date)
    candidates = _walk_back_days(start) if walk_back else [start]
    for day in candidates:
        payload = _get_json(_URL_BEST_LIMITS.format(inscode=inscode, date=day.strftime("%Y%m%d")),
                            cache_ttl=_TTL_DAY, use_cache=use_cache)
        df = _parse_best_limits(payload, day)
        if not df.empty:
            df["source"] = SOURCE_TSETMC
            df["fetched_at"] = _now_iso()
            return df
    return pd.DataFrame(columns=["datetime", "depth", "bid_price", "bid_volume",
                                 "bid_count", "ask_price", "ask_volume", "ask_count",
                                 "source", "fetched_at"])


_TRADE_MAP = {"pTran": "price", "qTitTran": "volume", "hEven": "time_raw",
              "nTran": "count", "qTitNgJ": "ng_volume"}


def _parse_trade_history(payload: Any, trade_date: _dt.date) -> pd.DataFrame:
    rows = (payload or {}).get("tradeHistory") or []
    if not rows:
        return pd.DataFrame(columns=["datetime", "price", "volume", "count"])
    df = pd.DataFrame(rows)
    keep_src = [c for c in _TRADE_MAP if c in df.columns]
    df = df[keep_src].rename(columns=_TRADE_MAP).copy()
    stamp = trade_date.strftime("%Y%m%d") + " " + df["time_raw"].astype(str).str.zfill(6)
    df["datetime"] = pd.to_datetime(stamp, format="%Y%m%d %H%M%S", errors="coerce")
    df = df.drop(columns=["time_raw"], errors="ignore")
    for col in ("price", "volume", "count"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.sort_values("datetime").reset_index(drop=True)


def get_trade_details(symbol: str, date: _dt.date | str | None = None, *,
                      walk_back: bool = True, use_cache: bool = True,
                      timeframe: str | None = None) -> pd.DataFrame:
    """ریزمعاملات یک نماد در یک روز معاملاتی (قیمت، حجم و تعداد هر معامله).

    با ``timeframe`` (مثل ``"5m"``، ``"15m"``، ``"1h"``) خروجی به کندل‌های
    درون‌روزیِ OHLCV تبدیل می‌شود.
    """
    inscode, _ = _resolve_inscodes(symbol)
    start = _coerce_date(date)
    candidates = _walk_back_days(start) if walk_back else [start]
    df = pd.DataFrame()
    for day in candidates:
        payload = _get_json(_URL_TRADE_HISTORY.format(inscode=inscode, date=day.strftime("%Y%m%d")),
                            cache_ttl=_TTL_DAY, use_cache=use_cache)
        df = _parse_trade_history(payload, day)
        if not df.empty:
            break
    if df.empty:
        return pd.DataFrame(columns=["datetime", "price", "volume", "count",
                                     "source", "fetched_at"])
    if timeframe:
        freq_map = {"30s": "30s", "1m": "1min", "5m": "5min", "10m": "10min",
                    "15m": "15min", "30m": "30min", "1h": "1h"}
        if timeframe not in freq_map:
            raise ValueError(f"timeframe نامعتبر: {timeframe!r} (مجاز: {sorted(freq_map)})")
        df = df.set_index("datetime")
        agg = df.resample(freq_map[timeframe]).agg(
            price="ohlc", volume="sum", **({"count": "sum"} if "count" in df.columns else {}))
        agg.columns = ["open", "high", "low", "close", "volume"] + (["count"] if "count" in df.columns else [])
        df = agg.dropna(subset=["open"]).reset_index()
    df["source"] = SOURCE_TSETMC
    df["fetched_at"] = _now_iso()
    return df


def get_shareholders(symbol: str, date: _dt.date | str | None = None, *,
                     use_cache: bool = True) -> pd.DataFrame:
    """سهامداران عمدهٔ نماد (نام، تعداد سهم، درصد و تغییر) از API جدید cdn."""
    inscode, _ = _resolve_inscodes(symbol)
    day = _coerce_date(date)
    payload = _get_json(_URL_SHAREHOLDER.format(inscode=inscode, date=day.strftime("%Y%m%d")),
                        cache_ttl=_TTL_DAY, use_cache=use_cache)
    rows = (payload or {}).get("shareShareholder") or []
    if not rows:
        return pd.DataFrame(columns=["shareholder", "shares", "percentage", "change", "change_amount"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame({
        "shareholder": df.get("shareHolderName"),
        "shares": pd.to_numeric(df.get("numberOfShares"), errors="coerce"),
        "percentage": pd.to_numeric(df.get("perOfShares"), errors="coerce"),
        "change": pd.to_numeric(df.get("change"), errors="coerce"),
        "change_amount": pd.to_numeric(df.get("changeAmount"), errors="coerce"),
    })
    out["source"] = SOURCE_TSETMC
    out["fetched_at"] = _now_iso()
    return out


_CLIENT_TYPE_KEYS = ["inscode", "individual_buy_count", "corporate_buy_count",
                     "individual_buy_volume", "corporate_buy_volume",
                     "individual_sell_count", "corporate_sell_count",
                     "individual_sell_volume", "corporate_sell_volume"]


def _parse_client_type(text: str) -> pd.DataFrame:
    rows = []
    for chunk in text.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = chunk.split(",")
        if len(parts) < 9:
            continue
        row = dict(zip(_CLIENT_TYPE_KEYS, parts[:9]))
        for key in _CLIENT_TYPE_KEYS[1:]:
            row[key] = _to_float(row[key])
        rows.append(row)
    df = pd.DataFrame(rows, columns=_CLIENT_TYPE_KEYS)
    if not df.empty:
        df["source"] = SOURCE_TSETMC
        df["fetched_at"] = _now_iso()
    return df


def get_client_types(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """معاملات حقیقی/حقوقی یک نماد در آخرین روز معاملاتی (تعداد و حجم خرید/فروش).

    نکتهٔ پروب آنلاین: endpointِ یک‌جای کل بازار (ClientTypeAll) در تاریخ
    پروب بدنهٔ خالی برگرداند؛ پس این تابع از endpointِ تک‌نمادی استفاده می‌کند
    که زنده تأیید شد.
    """
    inscode, _ = _resolve_inscodes(symbol)
    text = _get_text(_URL_CLIENT_TYPE.format(inscode=inscode),
                     cache_ttl=_TTL_MARKET, use_cache=use_cache)
    df = _parse_client_type(text)
    if df.empty:
        raise CodalParsingError(f"دادهٔ حقیقی/حقوقی برای نماد «{symbol}» خالی برگشت",
                                url=_URL_CLIENT_TYPE.format(inscode=inscode))
    return df


# --------------------------------------------------------------------------- #
#  دادهٔ کل بازار: دیده‌بان بازار و آمار کلیدی (برای اسکرینر و تابلوخوانی)     #
# --------------------------------------------------------------------------- #
_MARKET_WATCH_KEYS = ["inscode", "c_isin", "symbol", "name", "last_changed", "open_price",
                      "adj_close", "last_price", "count", "volume", "value",
                      "min_price", "max_price", "yesterday_price", "eps", "base_volume",
                      "visit_count", "flow", "group_number", "max_price_allowed",
                      "min_price_allowed", "number_of_shares", "yval"]
_MARKET_WATCH_NUMERIC = [k for k in _MARKET_WATCH_KEYS
                         if k not in {"inscode", "c_isin", "symbol", "name"}]


def _parse_market_watch(text: str) -> pd.DataFrame:
    segments = text.split("@")
    if len(segments) < 3:
        raise CodalParsingError("ساختار MarketWatchInit غیرمنتظره بود", url=_URL_MARKET_WATCH)
    body = segments[2]
    rows = []
    for chunk in body.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = chunk.split(",")
        if len(parts) < 5:
            continue
        parts += [""] * (len(_MARKET_WATCH_KEYS) - len(parts))
        rows.append(dict(zip(_MARKET_WATCH_KEYS, parts[:len(_MARKET_WATCH_KEYS)])))
    df = pd.DataFrame(rows, columns=_MARKET_WATCH_KEYS)
    if df.empty:
        return df
    for col in _MARKET_WATCH_NUMERIC:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["source"] = SOURCE_TSETMC
    df["fetched_at"] = _now_iso()
    return df


def get_market_watch(*, use_cache: bool = True) -> pd.DataFrame:
    """دیده‌بان بازار: آخرین وضعیت همهٔ نمادها در یک DataFrame (قیمت، حجم، EPS و …)."""
    text = _get_text(_URL_MARKET_WATCH, cache_ttl=_TTL_MARKET, use_cache=use_cache)
    return _parse_market_watch(text)


# نگاشت شناسه‌های InstValue به نام خوانا (همان شناسه‌هایی که TSETMC برمی‌گرداند)
KEY_STAT_NAMES: dict[int, str] = {
    1: "ave_val_trans_3m", 2: "ave_val_trans_12m", 3: "rank_val_trans_3m", 4: "rank_val_trans_12m",
    5: "ave_vol_trans_3m", 6: "ave_vol_trans_12m", 7: "rank_vol_trans_3m", 8: "rank_vol_trans_12m",
    9: "ave_count_trans_3m", 10: "ave_count_trans_12m", 11: "rank_count_trans_3m", 12: "rank_count_trans_12m",
    13: "w_ave_price_last_day", 14: "w_ave_price_last_day_basevol",
    15: "val_trans_last_day", 16: "vol_trans_last_day", 17: "count_trans_last_day",
    18: "num_neg_days_3m", 19: "num_neg_days_12m", 20: "pct_neg_days_3m", 21: "pct_neg_days_12m",
    22: "rank_neg_days_3m", 23: "rank_neg_days_12m",
    24: "num_notrade_days_3m", 25: "num_notrade_days_12m",
    26: "num_pos_days_3m", 27: "num_pos_days_12m", 28: "pct_pos_days_3m", 29: "pct_pos_days_12m",
    30: "rank_pos_days_3m", 31: "rank_pos_days_12m",
    32: "num_trade_days_3m", 33: "num_trade_days_12m",
    34: "rank_trade_days_3m", 35: "rank_trade_days_12m",
    36: "val_company_last_day", 37: "rank_val_company_last_day",
    38: "num_open_days_3m", 39: "num_open_days_12m", 40: "pct_open_days_3m", 41: "pct_open_days_12m",
    42: "rank_open_days_3m", 43: "rank_open_days_12m",
    44: "num_close_days_3m", 45: "num_close_days_12m", 46: "pct_close_days_3m", 47: "pct_close_days_12m",
    48: "rank_close_days_3m", 49: "rank_close_days_12m",
    50: "ave_vol_individual_buy_3m", 51: "ave_vol_individual_buy_12m",
    52: "rank_vol_individual_buy_3m", 53: "rank_vol_individual_buy_12m",
    54: "ave_vol_corporate_buy_3m", 55: "ave_vol_corporate_buy_12m",
    56: "rank_vol_corporate_buy_3m", 57: "rank_vol_corporate_buy_12m",
    58: "ave_count_individual_buyer_3m", 59: "ave_count_individual_buyer_12m",
    60: "rank_count_individual_buyer_3m", 61: "rank_count_individual_buyer_12m",
    62: "ave_count_corporate_buyer_3m", 63: "ave_count_corporate_buyer_12m",
    64: "rank_count_corporate_buyer_3m", 65: "rank_count_corporate_buyer_12m",
    66: "ave_count_buyer_3m", 67: "ave_count_buyer_12m",
    68: "rank_count_buyer_3m", 69: "rank_count_buyer_12m",
    70: "ave_vol_individual_sell_3m", 71: "ave_vol_individual_sell_12m",
    72: "rank_vol_individual_sell_3m", 73: "rank_vol_individual_sell_12m",
    74: "ave_vol_corporate_sell_3m", 75: "ave_vol_corporate_sell_12m",
    76: "rank_vol_corporate_sell_3m", 77: "rank_vol_corporate_sell_12m",
    78: "ave_count_individual_seller_3m", 79: "ave_count_individual_seller_12m",
    80: "rank_count_individual_seller_3m", 81: "rank_count_individual_seller_12m",
    82: "ave_count_corporate_seller_3m", 83: "ave_count_corporate_seller_12m",
    84: "rank_count_corporate_seller_3m", 85: "rank_count_corporate_seller_12m",
    86: "ave_count_seller_3m", 87: "ave_count_seller_12m",
    88: "rank_count_seller_3m", 89: "rank_count_seller_12m",
}


def _parse_inst_value(text: str) -> pd.DataFrame:
    pattern = re.compile(r"([0-9]+),([0-9]+),([0-9.\-]+);")
    grouped: dict[str, dict[str, float]] = {}
    for inscode, key, value in pattern.findall(text):
        name = KEY_STAT_NAMES.get(int(key))
        if name is None:
            continue
        num = _to_float(value)
        if num is not None:
            grouped.setdefault(inscode, {})[name] = num
    if not grouped:
        return pd.DataFrame(columns=["inscode", *KEY_STAT_NAMES.values()])
    df = pd.DataFrame.from_dict(grouped, orient="index").reset_index(names="inscode")
    df["source"] = SOURCE_TSETMC
    df["fetched_at"] = _now_iso()
    return df


def get_key_stats(*, use_cache: bool = True) -> pd.DataFrame:
    """آمار کلیدی کل بازار (میانگین حجم/ارزش ۳ و ۱۲ ماهه، رتبه‌ها و …) از InstValue."""
    text = _get_text(_URL_INST_VALUE, cache_ttl=_TTL_MARKET, use_cache=use_cache)
    return _parse_inst_value(text)


# --------------------------------------------------------------------------- #
#  نسخهٔ ۲.۱: تاریخچهٔ حقیقی/حقوقی، رویدادهای شرکتی، سابقهٔ JSON و دادهٔ زنده #
# --------------------------------------------------------------------------- #
def _d_even_to_date(value: Any) -> _dt.date | None:
    """تبدیل تاریخ عددی TSETMC مثل 20261221 به date؛ نامعتبر یعنی None."""
    if value is None:
        return None
    try:
        text = str(int(float(value)))
    except (TypeError, ValueError):
        return None
    if len(text) != 8:
        return None
    try:
        return _dt.datetime.strptime(text, "%Y%m%d").date()
    except ValueError:
        return None


_CLIENT_HISTORY_MAP = {
    "buy_I_Volume": "individual_buy_volume", "buy_N_Volume": "corporate_buy_volume",
    "buy_I_Value": "individual_buy_value", "buy_N_Value": "corporate_buy_value",
    "buy_I_Count": "individual_buy_count", "buy_N_Count": "corporate_buy_count",
    "sell_I_Volume": "individual_sell_volume", "sell_N_Volume": "corporate_sell_volume",
    "sell_I_Value": "individual_sell_value", "sell_N_Value": "corporate_sell_value",
    "sell_I_Count": "individual_sell_count", "sell_N_Count": "corporate_sell_count",
}


def _parse_client_type_history(payload: Any) -> pd.DataFrame:
    rows = (payload or {}).get("clientType") or []
    if not rows:
        return pd.DataFrame(columns=["date", "jdate", *_CLIENT_HISTORY_MAP.values()])
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    dates = df.get("recDate").map(_d_even_to_date) if "recDate" in df.columns else pd.Series([None] * len(df))
    out["date"] = pd.to_datetime(dates, errors="coerce")
    for src, dst in _CLIENT_HISTORY_MAP.items():
        out[dst] = pd.to_numeric(df[src], errors="coerce") if src in df.columns else pd.Series([None] * len(df), index=df.index)
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if not out.empty:
        out = _add_jdate(out)
        out["source"] = SOURCE_TSETMC
        out["fetched_at"] = _now_iso()
    return out


def get_client_type_history(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """تاریخچهٔ کامل معاملات حقیقی/حقوقی یک نماد (سری زمانی روزانه).

    ستون‌ها: ``date, jdate, individual/corporate_buy/sell_volume|value|count``
    (+ ``source, fetched_at``). برای تابلوخوانیِ سری زمانی (سرانهٔ خرید روزانه،
    روند ورود پول حقیقی و …) استفاده می‌شود؛ خروجیِ ``get_client_types``
    فقط آخرین روز را می‌دهد.
    """
    inscode, _ = _resolve_inscodes(symbol)
    payload = _get_json(_URL_CLIENT_TYPE_HISTORY.format(inscode=inscode),
                        cache_ttl=_TTL_DAY, use_cache=use_cache)
    df = _parse_client_type_history(payload)
    if df.empty:
        raise CodalParsingError(f"تاریخچهٔ حقیقی/حقوقی برای نماد «{symbol}» خالی برگشت",
                                url=_URL_CLIENT_TYPE_HISTORY.format(inscode=inscode))
    return df


def _parse_share_changes(payload: Any) -> pd.DataFrame:
    rows = (payload or {}).get("instrumentShareChange") or []
    if not rows:
        return pd.DataFrame(columns=["date", "jdate", "shares_old", "shares_new"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    out["date"] = pd.to_datetime(df.get("dEven").map(_d_even_to_date), errors="coerce") if "dEven" in df.columns else pd.NaT
    out["shares_old"] = pd.to_numeric(df.get("numberOfShareOld"), errors="coerce")
    out["shares_new"] = pd.to_numeric(df.get("numberOfShareNew"), errors="coerce")
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if not out.empty:
        out = _add_jdate(out)
        out["source"] = SOURCE_TSETMC
        out["fetched_at"] = _now_iso()
    return out


def get_share_changes(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """تغییرات تعداد سهام نماد (تاریخچهٔ افزایش سرمایه‌ها).

    ستون‌ها: ``date, jdate, shares_old, shares_new`` (+ ``source, fetched_at``).
    برای تعدیلِ فقط افزایش سرمایه در ``apply_capital_adjustment`` استفاده می‌شود.
    """
    inscode, _ = _resolve_inscodes(symbol)
    payload = _get_json(_URL_SHARE_CHANGE.format(inscode=inscode),
                        cache_ttl=_TTL_DAY, use_cache=use_cache)
    return _parse_share_changes(payload)


def get_dps(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """سود نقدی هر سهم (DPS) پس از مالیات برای یک نماد.

    شفافیت: در پروب آنلاین ۲۰۲۶-۱۲-۲۳ این endpoint برای فولاد با HTTP 404
    برگشت. اگر سرور ۴۰۴ بدهد، استثنای ``CodalNotFoundError`` پرتاب می‌شود تا
    مصرف‌کننده بداند داده در دسترس نیست؛ هرگز ردیف ساختگی ساخته نمی‌شود.
    ستون‌ها: ``date, jdate, dps_after_tax`` (+ ``source, fetched_at``).
    """
    inscode, _ = _resolve_inscodes(symbol)
    url = _URL_DPS.format(inscode=inscode)
    try:
        payload = _get_json(url, cache_ttl=_TTL_DAY, use_cache=use_cache)
    except Exception as exc:
        # فقط «نبود داده» (404 یا پاسخ خالی سرور) به CodalNotFoundError تبدیل
        # می‌شود؛ خطای شبکه/پارس پنهان نمی‌شود تا قابل ردیابی بماند.
        msg = str(exc)
        if "404" in msg or "Not Found" in msg or "empty" in msg.lower() or "خالی" in msg:
            raise CodalNotFoundError(
                f"DPS برای نماد «{symbol}» در دسترس نیست ({type(exc).__name__})",
                symbol=symbol, url=url) from exc
        raise
    rows = (payload or {}).get("instrumentDPS") or []
    if not rows:
        return pd.DataFrame(columns=["date", "jdate", "dps_after_tax", "source", "fetched_at"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    out["date"] = pd.to_datetime(df.get("dEven").map(_d_even_to_date), errors="coerce") if "dEven" in df.columns else pd.NaT
    out["dps_after_tax"] = pd.to_numeric(df.get("priceAfterTax"), errors="coerce")
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if not out.empty:
        out = _add_jdate(out)
        out["source"] = SOURCE_TSETMC
        out["fetched_at"] = _now_iso()
    return out


def _parse_daily_list(payload: Any) -> pd.DataFrame:
    rows = (payload or {}).get("closingPriceDaily") or []
    if not rows:
        return pd.DataFrame(columns=_HISTORY_COLUMNS + ["jdate"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    out["date"] = pd.to_datetime(df.get("dEven").map(_d_even_to_date), errors="coerce") if "dEven" in df.columns else pd.NaT
    mapping = {"priceFirst": "open", "priceMax": "high", "priceMin": "low",
               "pDrCotVal": "close", "pClosing": "adj_close", "qTotCap": "value",
               "qTotTran5J": "volume", "zTotTran": "count", "priceYesterday": "yesterday"}
    for src, dst in mapping.items():
        out[dst] = pd.to_numeric(df[src], errors="coerce") if src in df.columns else pd.Series([None] * len(df), index=df.index)
    # ردیف‌های بدون معامله (حجم و تعداد صفر) روز معاملاتی نیستند؛ حذف می‌شوند
    traded = ~((out.get("volume", 0) == 0) & (out.get("count", 0) == 0))
    out = out[traded].dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if not out.empty:
        out = _add_jdate(out)
        out["source"] = SOURCE_TSETMC
        out["fetched_at"] = _now_iso()
    return out


def get_daily_list(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """سابقهٔ روزانهٔ JSON از API جدید cdn (جایگزین Export-txt، با priceYesterday).

    ستون‌ها مثل ``get_price_history`` به‌علاوهٔ آمادهٔ تعدیل شکاف قیمت است؛
    ردیف‌های بدون معامله حذف شده‌اند. برای تعدیل کامل از
    ``apply_gap_adjustment`` روی همین خروجی استفاده کنید.
    """
    inscode, _ = _resolve_inscodes(symbol)
    payload = _get_json(_URL_DAILY_LIST.format(inscode=inscode),
                        cache_ttl=_TTL_DAY, use_cache=use_cache)
    df = _parse_daily_list(payload)
    if df.empty:
        raise CodalParsingError(f"سابقهٔ روزانهٔ JSON برای نماد «{symbol}» خالی برگشت",
                                url=_URL_DAILY_LIST.format(inscode=inscode))
    return df


_PRICE_ADJUST_COLS = ("open", "high", "low", "close", "adj_close", "yesterday")


def apply_gap_adjustment(df: pd.DataFrame) -> pd.DataFrame:
    """تعدیل رو به عقبِ قیمت‌ها با نسبت شکاف قیمت دیروز (backward adjustment).

    برای هر روز i: ``r[i] = yesterday[i+1] / adj_close[i]`` و عامل تجمعی از
    جدیدترین روز به عقب ضرب می‌شود؛ ستون‌های قیمت در ``_PRICE_ADJUST_COLS``
    با عامل مقیاس می‌شوند. ورودی تغییر نمی‌کند (کپی برمی‌گردد).
    اگر ستون ``yesterday`` نباشد، ``ValueError`` پرتاب می‌شود.
    """
    if df is None or df.empty:
        return df.copy() if df is not None else df
    if "yesterday" not in df.columns or "adj_close" not in df.columns:
        raise ValueError("برای تعدیل شکاف، ستون‌های yesterday و adj_close لازم است (از get_daily_list یا get_price_history بگیرید)")
    out = df.copy()
    adj = pd.to_numeric(out["adj_close"], errors="coerce")
    yest = pd.to_numeric(out["yesterday"], errors="coerce")
    n = len(out)
    factors = [1.0] * n
    for i in range(n - 2, -1, -1):
        prev_final = adj.iloc[i]
        current_prev = yest.iloc[i + 1]
        ratio = 1.0
        if pd.notna(prev_final) and pd.notna(current_prev) and prev_final > 0 and current_prev > 0:
            ratio = float(current_prev) / float(prev_final)
        factors[i] = factors[i + 1] * ratio
    factor_series = pd.Series(factors, index=out.index, dtype="float64")
    for col in _PRICE_ADJUST_COLS:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce") * factor_series
    out["adjustment_factor"] = factor_series
    return out


def apply_capital_adjustment(df: pd.DataFrame, share_changes: pd.DataFrame) -> pd.DataFrame:
    """تعدیل رو به عقب فقط برای افزایش سرمایه‌ها با نسبت سهام قدیم/جدید.

    رویدادهای با تعداد سهام نامعتبر نادیده گرفته می‌شوند؛ رکوردِ هم‌روز با
    رویداد تعدیل نمی‌شود، فقط روزهای قبل از هر رویداد با ``old/new`` مقیاس
    می‌شوند. ورودی‌ها تغییر نمی‌کنند.
    """
    if df is None or df.empty:
        return df.copy() if df is not None else df
    out = df.copy()
    if share_changes is None or share_changes.empty or "date" not in share_changes.columns:
        out["adjustment_factor"] = 1.0
        return out
    dates = pd.to_datetime(out["date"], errors="coerce")
    factor = pd.Series(1.0, index=out.index, dtype="float64")
    for _, event in share_changes.iterrows():
        ev_date = pd.to_datetime(event.get("date"), errors="coerce")
        old = _to_float(event.get("shares_old"))
        new = _to_float(event.get("shares_new"))
        if pd.isna(ev_date) or old is None or new is None or old <= 0 or new <= 0:
            continue
        ratio = old / new
        mask = dates < ev_date
        factor.loc[mask] = factor.loc[mask] * ratio
    for col in _PRICE_ADJUST_COLS:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce") * factor
    out["adjustment_factor"] = factor
    return out


def get_closing_info(symbol: str) -> dict[str, Any]:
    """اطلاعات پایانی و وضعیت نماد از GetClosingPriceInfo (وضعیت، آخرین قیمت پایانی و …)."""
    inscode, _ = _resolve_inscodes(symbol)
    payload = _get_json(_URL_CLOSING_INFO.format(inscode=inscode), cache_ttl=_TTL_MARKET)
    info = (payload or {}).get("closingPriceInfo") or {}
    state = info.get("instrumentState") or {}
    return {
        "inscode": inscode,
        "state_code": state.get("cEtaval"),
        "state_title": state.get("cEtavalTitle"),
        "final_last_date": _d_even_to_date(info.get("finalLastDate")),
        "adj_close": _to_float(info.get("pClosing")),
        "close": _to_float(info.get("pDrCotVal")),
        "yesterday": _to_float(info.get("priceYesterday")),
        "volume": _to_float(info.get("qTotTran5J")),
        "value": _to_float(info.get("qTotCap")),
        "count": _to_float(info.get("zTotTran")),
        "source": SOURCE_TSETMC,
        "fetched_at": _now_iso(),
    }


def get_trade_intraday(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """ریزمعاملات جاریِ امروز (بدون تاریخ) از GetTradeIntraDay؛ خارج از ساعت بازار ممکن است خالی باشد."""
    inscode, _ = _resolve_inscodes(symbol)
    payload = _get_json(_URL_TRADE_INTRADAY.format(inscode=inscode),
                        cache_ttl=_TTL_MARKET, use_cache=use_cache)
    rows = (payload or {}).get("tradeIntraDay") or []
    if not rows:
        return pd.DataFrame(columns=["datetime", "price", "volume", "count"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    today = _coerce_date(None)
    stamp = today.strftime("%Y%m%d") + " " + df.get("hEven", pd.Series([0] * len(df))).astype(str).str.zfill(6)
    out["datetime"] = pd.to_datetime(stamp, format="%Y%m%d %H%M%S", errors="coerce")
    out["price"] = pd.to_numeric(df.get("pTran"), errors="coerce")
    out["volume"] = pd.to_numeric(df.get("qTitTran"), errors="coerce")
    out["count"] = pd.to_numeric(df.get("nTran"), errors="coerce")
    out = out.sort_values("datetime").reset_index(drop=True)
    out["source"] = SOURCE_TSETMC
    out["fetched_at"] = _now_iso()
    return out


def get_best_limits_now(symbol: str, *, use_cache: bool = True) -> pd.DataFrame:
    """عمق بازار جاری (۵ مظنهٔ برتر همین لحظه) از BestLimits بدون تاریخ."""
    inscode, _ = _resolve_inscodes(symbol)
    payload = _get_json(_URL_BEST_LIMITS_NOW.format(inscode=inscode),
                        cache_ttl=_TTL_MARKET, use_cache=use_cache)
    rows = (payload or {}).get("bestLimits") or []
    if not rows:
        return pd.DataFrame(columns=["depth", "bid_price", "bid_volume", "bid_count",
                                     "ask_price", "ask_volume", "ask_count"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame({
        "depth": pd.to_numeric(df.get("number"), errors="coerce"),
        "bid_price": pd.to_numeric(df.get("pMeDem"), errors="coerce"),
        "bid_volume": pd.to_numeric(df.get("qTitMeDem"), errors="coerce"),
        "bid_count": pd.to_numeric(df.get("zOrdMeDem"), errors="coerce"),
        "ask_price": pd.to_numeric(df.get("pMeOf"), errors="coerce"),
        "ask_volume": pd.to_numeric(df.get("qTitMeOf"), errors="coerce"),
        "ask_count": pd.to_numeric(df.get("zOrdMeOf"), errors="coerce"),
    }).sort_values("depth").reset_index(drop=True)
    out["source"] = SOURCE_TSETMC
    out["fetched_at"] = _now_iso()
    return out


def get_indices_live(*, use_cache: bool = True) -> pd.DataFrame:
    """شاخص‌های زندهٔ همهٔ شاخص‌ها (نام، مقدار و تغییر) از GetIndexB1LastAll."""
    payload = _get_json(_URL_INDICES_LIVE, cache_ttl=_TTL_MARKET, use_cache=use_cache)
    rows = (payload or {}).get("indexB1") or []
    if not rows:
        return pd.DataFrame(columns=["inscode", "name", "value", "change", "time_raw"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame({
        "inscode": df.get("insCode").astype(str),
        "name": df.get("lVal30"),
        "value": pd.to_numeric(df.get("xDrNivJIdx004"), errors="coerce"),
        "change": pd.to_numeric(df.get("indexChange"), errors="coerce"),
        "time_raw": pd.to_numeric(df.get("hEven"), errors="coerce"),
    })
    out["source"] = SOURCE_TSETMC
    out["fetched_at"] = _now_iso()
    return out


def get_index_b2_history(index: str = "شاخص کل", *, include_jdate: bool = True,
                         use_cache: bool = True) -> pd.DataFrame:
    """تاریخچهٔ شاخص از API جدید B2 (بسته‌شدن روزانه) — جایگزین JSON برای IndexFinancial."""
    inscode = INDEX_IDS.get(str(index).strip(), str(index).strip())
    payload = _get_json(_URL_INDEX_B2_HISTORY.format(inscode=inscode),
                        cache_ttl=_TTL_DAY, use_cache=use_cache)
    rows = (payload or {}).get("indexB2") or []
    if not rows:
        raise CodalParsingError(f"تاریخچهٔ B2 شاخص «{index}» خالی برگشت",
                                url=_URL_INDEX_B2_HISTORY.format(inscode=inscode))
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    out["date"] = pd.to_datetime(df.get("dEven").map(_d_even_to_date), errors="coerce")
    out["close"] = pd.to_numeric(df.get("xNivInuClMresIbs"), errors="coerce")
    out["high"] = pd.to_numeric(df.get("xNivInuPhMresIbs"), errors="coerce")
    out["low"] = pd.to_numeric(df.get("xNivInuPbMresIbs"), errors="coerce")
    out = out.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    if include_jdate:
        out = _add_jdate(out)
    out["source"] = SOURCE_TSETMC
    out["fetched_at"] = _now_iso()
    return out


def get_market_overview(*, use_cache: bool = True) -> dict[str, Any]:
    """نمای کلی بازار: مقدار شاخص کل، ارزش بازار و وضعیت بازار (باز/بسته)."""
    payload = _get_json(_URL_MARKET_OVERVIEW.format(flow=0), cache_ttl=_TTL_MARKET, use_cache=use_cache)
    ov = (payload or {}).get("marketOverview") or {}
    return {
        "index_value": _to_float(ov.get("indexLastValue")),
        "index_change": _to_float(ov.get("indexChange")),
        "equal_weighted_value": _to_float(ov.get("indexEqualWeightedLastValue")),
        "equal_weighted_change": _to_float(ov.get("indexEqualWeightedChange")),
        "market_value": _to_float(ov.get("marketValue")),
        "market_state": ov.get("marketState"),
        "market_state_title": ov.get("marketStateTitle"),
        "activity_date": _d_even_to_date(ov.get("marketActivityDEven")),
        "source": SOURCE_TSETMC,
        "fetched_at": _now_iso(),
    }


_MARKET_WATCH_JSON_MAP = {
    "insCode": "inscode", "lva": "symbol", "lvc": "name", "eps": "eps", "pe": "pe",
    "pClosing": "adj_close", "pDrCotVal": "last_price", "qTotTran5J": "volume",
    "qTotCap": "value", "zTotTran": "count", "priceYesterday": "yesterday_price",
    "pf": "open_price", "pMax": "max_price_allowed", "pMin": "min_price_allowed",
    "py": "price_yesterday_alt", "ztd": "number_of_shares", "cGrValCot": "group_code",
    "flow": "flow", "insID": "c_isin", "bv": "base_volume", "vc": "visit_count",
}


def _parse_market_watch_json(payload: Any) -> pd.DataFrame:
    rows = (payload or {}).get("marketwatch") or []
    if not rows:
        return pd.DataFrame(columns=list(_MARKET_WATCH_JSON_MAP.values()))
    df = pd.DataFrame(rows)
    out = pd.DataFrame()
    for src, dst in _MARKET_WATCH_JSON_MAP.items():
        if src in df.columns:
            out[dst] = df[src]
        else:
            out[dst] = pd.Series([None] * len(df), index=df.index)
    for col in ("eps", "pe", "adj_close", "last_price", "volume", "value", "count",
                "yesterday_price", "open_price", "max_price_allowed", "min_price_allowed",
                "number_of_shares", "base_volume", "visit_count"):
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    out["inscode"] = out["inscode"].astype(str)
    # ستون order_book خام (blDs) برای اسکرینر صف نگه داشته می‌شود
    if "blDs" in df.columns:
        out["order_book"] = df["blDs"].tolist()
    out["source"] = SOURCE_TSETMC
    out["fetched_at"] = _now_iso()
    return out


def get_market_watch_json(*, use_cache: bool = True) -> pd.DataFrame:
    """دیده‌بان بازار JSON جدید (همراه با عمق بازار هر نماد در ستون ``order_book``).

    نسبت به ``get_market_watch`` قدیمی، ستون ``order_book`` (مظنه‌های برتر)
    هم دارد که برای اسکرینر صف خرید/فروش و استریمر لازم است.
    """
    payload = _get_json(_URL_MARKET_WATCH_JSON, cache_ttl=_TTL_MARKET, use_cache=use_cache)
    return _parse_market_watch_json(payload)

