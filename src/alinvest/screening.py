"""اسکرینر یکپارچهٔ بازار: ترکیب فیلتر بنیادی + تابلوخوانی روی دادهٔ زنده.

جریان کار: دیده‌بان بازار (همهٔ نمادها) + آمار کلیدی + (اختیاری) حقیقی/حقوقی
تک‌تک نمادها گرفته می‌شود، شاخص‌ها محاسبه می‌شوند و فیلترها اعمال می‌گردند.
خروجی DataFrame آمادهٔ ذخیره در CSV/Excel/JSON است.

توجه: endpointِ حقیقی/حقوقیِ یک‌جای کل بازار (ClientTypeAll) در پروب آنلاین
خالی برگشت؛ پس گرفتن حقیقی/حقوقی همهٔ نمادها درخواستِ تک‌تک می‌زند و می‌تواند
کند باشد. برای اسکن سریع، ابتدا با فیلترهای بازار (دیده‌بان/آمار کلیدی) لیست
را کوچک کنید و بعد ``with_client_types=True`` بزنید.
"""
from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path
from typing import Any

import pandas as pd

from . import tsetmc as _tsetmc
from .exceptions import CodalError
from .fundamental import screen_fundamental
from .tablou import screen_tablou

__all__ = ["scan_market", "save_scan", "summarize_scan",
           "filter_buy_queue", "filter_sell_queue", "filter_positive_tick_surge"]


def scan_market(*, max_pe: float | None = None, min_eps: float | None = None,
                min_value: float | None = None,
                min_buying_power: float | None = None,
                min_money_flow_rial: float | None = None,
                min_liquidity_score: float | None = None,
                with_client_types: bool = False,
                client_types_limit: int = 200,
                use_cache: bool = True) -> pd.DataFrame:
    """اسکن کل بازار با ترکیب فیلترهای بنیادی و تابلوخوانی.

    مراحل: (۱) دیده‌بان بازار + آمار کلیدی، (۲) فیلتر بنیادی، (۳) در صورت
    درخواست، حقیقی/حقوقی حداکثر ``client_types_limit`` نمادِ باقی‌مانده و
    فیلتر تابلوخوانی. ستون‌های ``pe``، ``buying_power_individual``،
    ``money_flow_rial`` و ``liquidity_score`` در خروجی هست؛ ``source`` و
    ``fetched_at`` منشأ داده را مشخص می‌کنند.
    """
    watch = _tsetmc.get_market_watch(use_cache=use_cache)
    if watch.empty:
        return watch
    try:
        key_stats = _tsetmc.get_key_stats(use_cache=use_cache)
    except CodalError:
        key_stats = pd.DataFrame()

    df = screen_fundamental(watch, max_pe=max_pe, min_eps=min_eps, min_value=min_value)

    client_map: dict[str, pd.DataFrame] = {}
    need_client = with_client_types or min_buying_power is not None or min_money_flow_rial is not None
    if need_client and not df.empty:
        symbols = df["symbol"].dropna().astype(str).tolist()[: max(0, int(client_types_limit))]
        for sym in symbols:
            try:
                ct = _tsetmc.get_client_types(sym, use_cache=use_cache)
            except CodalError:
                continue
            inscode = str(df.loc[df["symbol"] == sym, "inscode"].iloc[0]) if (df["symbol"] == sym).any() else ""
            if inscode:
                client_map[inscode] = ct

    df = screen_tablou(df, client_map if client_map else None,
                       min_buying_power=min_buying_power,
                       min_money_flow_rial=min_money_flow_rial,
                       min_liquidity_score=min_liquidity_score,
                       key_stats=key_stats if not key_stats.empty else None)
    df["source"] = _tsetmc.SOURCE_TSETMC
    df["fetched_at"] = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
    return df


def save_scan(df: pd.DataFrame, path: str | Path, *, fmt: str | None = None) -> Path:
    """ذخیرهٔ خروجی اسکن در CSV / Excel / JSON (پسوند فایل یا ``fmt`` تعیین‌کننده است)."""
    target = Path(path)
    kind = (fmt or target.suffix.lstrip(".")).lower()
    target.parent.mkdir(parents=True, exist_ok=True)
    if kind == "csv":
        df.to_csv(target, index=False, encoding="utf-8-sig")
    elif kind in ("xlsx", "excel"):
        df.to_excel(target, index=False)
    elif kind == "json":
        target.write_text(json.dumps(_jsonable(df), ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        raise ValueError(f"فرمت پشتیبانی‌شده نیست: {kind!r} (مجاز: csv, xlsx, json)")
    return target


def _jsonable(df: pd.DataFrame) -> list[dict[str, Any]]:
    records = df.to_dict(orient="records")
    out: list[dict[str, Any]] = []
    for rec in records:
        clean: dict[str, Any] = {}
        for key, val in rec.items():
            if val is None or (isinstance(val, float) and pd.isna(val)):
                clean[key] = None
            elif hasattr(val, "item"):
                clean[key] = val.item()
            else:
                clean[key] = val
        out.append(clean)
    return out


def summarize_scan(df: pd.DataFrame) -> dict[str, Any]:
    """خلاصهٔ آماری خروجی اسکن: تعداد، بازهٔ P/E و بهترین قدرت خرید حقیقی."""
    if df is None or df.empty:
        return {"count": 0, "pe_min": None, "pe_max": None, "top_buying_power_symbol": None}
    summary: dict[str, Any] = {"count": int(len(df))}
    if "pe" in df.columns:
        pe = pd.to_numeric(df["pe"], errors="coerce").dropna()
        summary["pe_min"] = float(pe.min()) if len(pe) else None
        summary["pe_max"] = float(pe.max()) if len(pe) else None
        summary["pe_median"] = float(pe.median()) if len(pe) else None
    if "buying_power_individual" in df.columns and "symbol" in df.columns:
        bp = pd.to_numeric(df["buying_power_individual"], errors="coerce")
        if bp.notna().any():
            idx = bp.idxmax()
            summary["top_buying_power_symbol"] = str(df.loc[idx, "symbol"])
            summary["top_buying_power"] = float(bp.loc[idx])
    if "liquidity_score" in df.columns:
        liq = pd.to_numeric(df["liquidity_score"], errors="coerce").dropna()
        summary["liquidity_median"] = float(liq.median()) if len(liq) else None
    return summary


def _queue_volume_series(df: pd.DataFrame, side: str) -> pd.Series:
    key = "qmd" if side == "buy" else "qmo"
    def _total(book: Any) -> float:
        if book is None or isinstance(book, str):
            return 0.0
        levels = [book] if isinstance(book, dict) else list(book)
        total = 0.0
        for lv in levels:
            if isinstance(lv, dict):
                try:
                    total += float(lv.get(key, 0) or 0)
                except (TypeError, ValueError):
                    pass
            else:
                try:
                    total += float(getattr(lv, key, 0) or 0)
                except (TypeError, ValueError):
                    pass
        return total
    if "order_book" not in df.columns:
        return pd.Series(0.0, index=df.index)
    return df["order_book"].apply(_total)


def filter_buy_queue(market_watch_json: pd.DataFrame) -> pd.DataFrame:
    """نمادهای قفل‌شده روی سقف قیمت با صف خرید مثبت (دیده‌بان JSON جدید).

    شرط: ``max_price_allowed > 0`` و ``last_price >= max_price_allowed`` و حجم صف خرید > ۰.
    """
    df = market_watch_json
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()
    tmax = pd.to_numeric(df.get("max_price_allowed"), errors="coerce")
    close = pd.to_numeric(df.get("last_price"), errors="coerce")
    mask = (tmax > 0) & (close >= tmax) & (_queue_volume_series(df, "buy") > 0)
    return df.loc[mask].reset_index(drop=True)


def filter_sell_queue(market_watch_json: pd.DataFrame) -> pd.DataFrame:
    """نمادهای قفل‌شده روی کف قیمت با صف فروش مثبت؛ قرینهٔ filter_buy_queue."""
    df = market_watch_json
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()
    tmin = pd.to_numeric(df.get("min_price_allowed"), errors="coerce")
    close = pd.to_numeric(df.get("last_price"), errors="coerce")
    mask = (tmin > 0) & (close <= tmin) & (_queue_volume_series(df, "sell") > 0)
    return df.loc[mask].reset_index(drop=True)


def filter_positive_tick_surge(market_watch: pd.DataFrame, *, min_diff_pct: float = 1.5) -> pd.DataFrame:
    """جهش تیک مثبت: آخرین قیمت حداقل ``min_diff_pct`` درصد بالاتر از قیمت پایانی."""
    df = market_watch
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()
    last_col = "last_price" if "last_price" in df.columns else "close"
    adj_col = "adj_close" if "adj_close" in df.columns else "final_price"
    last = pd.to_numeric(df[last_col], errors="coerce")
    adj = pd.to_numeric(df[adj_col], errors="coerce")
    diff_pct = (last - adj) / adj.where(adj > 0) * 100.0
    out = df.loc[diff_pct >= float(min_diff_pct)].copy()
    out["tick_diff_pct"] = diff_pct.loc[out.index]
    return out.reset_index(drop=True)
