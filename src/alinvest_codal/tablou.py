"""تابلوخوانی: شاخص‌های رفتاریِ معاملات حقیقی/حقوقی و نقدشوندگی.

همهٔ فرمول‌ها شفاف و در docstring هر تابع نوشته شده‌اند؛ هیچ «امتیاز جادویی»
بدون توضیح ساخته نمی‌شود. ورودی‌ها DataFrameهای خروجیِ ماژول ``tsetmc`` هستند
(``get_client_types``، ``get_market_watch``، ``get_key_stats``، ``get_price_history``)
و می‌توان آن‌ها را آفلاین هم به این توابع داد.
"""
from __future__ import annotations

import math
from typing import Any

import pandas as pd

__all__ = [
    "buying_power",
    "per_capita",
    "money_flow",
    "suspicious_volume",
    "liquidity_score",
    "tablou_snapshot",
    "screen_tablou",
    "compute_money_flow_series",
    "tablou_series_snapshot",
]

_EPS = 1e-12


def _safe_div(numerator: float, denominator: float) -> float | None:
    if numerator is None or denominator is None:
        return None
    try:
        n, d = float(numerator), float(denominator)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(n) or not math.isfinite(d) or d == 0:
        return None
    return n / d


def buying_power(client_types: pd.DataFrame) -> pd.DataFrame:
    """قدرت خریدار حقیقی = سرانهٔ خرید حقیقی ÷ سرانهٔ فروش حقیقی.

    سرانهٔ خرید = حجم خرید حقیقی ÷ تعداد خریداران حقیقی (و مشابه برای فروش).
    اگر تعداد خریدار یا فروشنده صفر/ناموجود باشد، نتیجه ``None`` می‌ماند
    (هرگز صفرِ ساختگی).
    """
    out = client_types.copy()
    if out.empty:
        return out
    row = out.iloc[0]
    buy_pc = _safe_div(row.get("individual_buy_volume"), row.get("individual_buy_count"))
    sell_pc = _safe_div(row.get("individual_sell_volume"), row.get("individual_sell_count"))
    out["buying_power_individual"] = _safe_div(buy_pc, sell_pc)
    out["per_capita_buy_individual"] = buy_pc
    out["per_capita_sell_individual"] = sell_pc
    out["buyer_seller_count_ratio_individual"] = _safe_div(
        row.get("individual_buy_count"), row.get("individual_sell_count"))
    out["buyer_seller_volume_ratio_individual"] = _safe_div(
        row.get("individual_buy_volume"), row.get("individual_sell_volume"))
    return out


def per_capita(client_types: pd.DataFrame) -> pd.DataFrame:
    """سرانهٔ خرید و فروش حقیقی و حقوقی (حجم ÷ تعداد نفرات)، به تفکیک سمت."""
    out = client_types.copy()
    if out.empty:
        return out
    row = out.iloc[0]
    out["per_capita_buy_individual"] = _safe_div(
        row.get("individual_buy_volume"), row.get("individual_buy_count"))
    out["per_capita_sell_individual"] = _safe_div(
        row.get("individual_sell_volume"), row.get("individual_sell_count"))
    out["per_capita_buy_corporate"] = _safe_div(
        row.get("corporate_buy_volume"), row.get("corporate_buy_count"))
    out["per_capita_sell_corporate"] = _safe_div(
        row.get("corporate_sell_volume"), row.get("corporate_sell_count"))
    return out


def money_flow(client_types: pd.DataFrame, last_price: float | None = None) -> pd.DataFrame:
    """ورود/خروج پول حقیقی = (حجم خرید حقیقی − حجم فروش حقیقی) × قیمت.

    قیمت پیش‌فرض از میانگین وزنیِ معاملات حقیقی (ارزش ÷ حجم) برآورد می‌شود؛
    اگر ``last_price`` داده شود همان استفاده می‌شود. واحد خروجی: ریال.
    """
    out = client_types.copy()
    if out.empty:
        return out
    row = out.iloc[0]
    net_vol = None
    try:
        net_vol = float(row["individual_buy_volume"]) - float(row["individual_sell_volume"])
    except (TypeError, ValueError, KeyError):
        net_vol = None
    out["net_individual_volume"] = net_vol
    if last_price is not None:
        price = float(last_price)
    else:
        total_vol = None
        try:
            total_vol = float(row["individual_buy_volume"]) + float(row["individual_sell_volume"])
        except (TypeError, ValueError, KeyError):
            total_vol = None
        price = None  # بدون قیمت پایانیِ روز نمی‌توان ریال ساخت؛ فقط حجم خالص گزارش می‌شود
        out["money_flow_price_used"] = None
        out["money_flow_rial"] = None
        return out
    out["money_flow_price_used"] = price
    out["money_flow_rial"] = (net_vol * price) if net_vol is not None else None
    return out


def suspicious_volume(price_history: pd.DataFrame, *, window: int = 30,
                      threshold: float = 3.0) -> dict[str, Any]:
    """حجم مشکوک: حجم آخرین روز ÷ میانگین حجم ``window`` روز قبل از آن.

    خروجی دیکشنری است: ``ratio`` (نسبت)، ``is_suspicious`` (نسبت ≥ آستانه) و
    میانگین/حجم مرجع. اگر سابقه کافی نباشد، ``ratio=None`` برمی‌گردد.
    """
    result: dict[str, Any] = {"ratio": None, "is_suspicious": False,
                              "last_volume": None, "reference_average": None,
                              "window": window, "threshold": threshold}
    if price_history is None or price_history.empty or "volume" not in price_history.columns:
        return result
    vols = pd.to_numeric(price_history["volume"], errors="coerce").dropna()
    if len(vols) < 2:
        return result
    last_vol = float(vols.iloc[-1])
    ref = vols.iloc[:-1].tail(max(1, int(window)))
    ref_avg = float(ref.mean()) if len(ref) else None
    result["last_volume"] = last_vol
    result["reference_average"] = ref_avg
    ratio = _safe_div(last_vol, ref_avg)
    result["ratio"] = ratio
    result["is_suspicious"] = bool(ratio is not None and ratio >= float(threshold))
    return result


def liquidity_score(market_watch_row: Any, key_stats_row: Any = None) -> float | None:
    """امتیاز نقدشوندگی ۰ تا ۱۰۰ با فرمول شفاف (هر جزء در docstring مستند است).

    اجزا (هر کدام به بازهٔ ۰..۱ نرمال و میانگین وزنی می‌شوند):
      * نسبت ارزش معاملات امروز به میانگین ارزش ۳ماهه (وزن ۴۰٪، سقف در ۱)
      * نسبت حجم امروز به میانگین حجم ۳ماهه (وزن ۳۰٪، سقف در ۱)
      * حضور معامله: اگر تعداد معاملات امروز > ۰ باشد ۱، وگرنه ۰ (وزن ۳۰٪)
    دادهٔ ناموجود یعنی جزء حذف می‌شود و وزن‌ها بازتوزیع می‌شوند؛ اگر هیچ جزء
    قابل محاسبه نباشد خروجی ``None`` است.
    """
    def _get(row: Any, key: str) -> float | None:
        if row is None:
            return None
        try:
            val = row[key] if isinstance(row, dict) else row.get(key)  # type: ignore[attr-defined]
        except (KeyError, AttributeError, TypeError):
            return None
        return _to_float_or_none(val)

    parts: list[tuple[float, float]] = []  # (value 0..1, weight)
    val_ratio = _safe_div(_get(market_watch_row, "value"), _get(key_stats_row, "ave_val_trans_3m"))
    if val_ratio is not None:
        parts.append((min(val_ratio, 1.0), 0.4))
    vol_ratio = _safe_div(_get(market_watch_row, "volume"), _get(key_stats_row, "ave_vol_trans_3m"))
    if vol_ratio is not None:
        parts.append((min(vol_ratio, 1.0), 0.3))
    count = _get(market_watch_row, "count")
    if count is not None:
        parts.append((1.0 if count > 0 else 0.0, 0.3))
    if not parts:
        return None
    total_w = sum(w for _, w in parts)
    score = sum(v * w for v, w in parts) / total_w
    return round(max(0.0, min(1.0, score)) * 100.0, 2)


def _to_float_or_none(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def tablou_snapshot(client_types: pd.DataFrame, market_watch_row: Any = None,
                    key_stats_row: Any = None, price_history: pd.DataFrame | None = None,
                    *, last_price: float | None = None) -> dict[str, Any]:
    """تصویر یک‌جای تابلوخوانی یک نماد: همهٔ شاخص‌ها + امتیاز نقدشوندگی + حجم مشکوک.

    خروجی دیکشنری با کلیدهای مشخص و توضیح‌دار است تا در UI/گزارش قابل نمایش باشد.
    """
    snapshot: dict[str, Any] = {}
    if client_types is not None and not client_types.empty:
        enriched = buying_power(per_capita(client_types))
        enriched = money_flow(enriched, last_price=last_price)
        row = enriched.iloc[0]
        for col in enriched.columns:
            val = row.get(col)
            snapshot[col] = (None if (val is None or (isinstance(val, float) and not math.isfinite(val)))
                             else val.item() if hasattr(val, "item") else val)
    snapshot["liquidity_score"] = liquidity_score(market_watch_row, key_stats_row)
    if price_history is not None:
        snapshot["suspicious_volume"] = suspicious_volume(price_history)
    return snapshot


def screen_tablou(market_watch: pd.DataFrame, client_types_map: dict[str, pd.DataFrame] | None = None,
                  *, min_buying_power: float | None = None,
                  min_money_flow_rial: float | None = None,
                  min_liquidity_score: float | None = None,
                  key_stats: pd.DataFrame | None = None) -> pd.DataFrame:
    """اسکرین تابلوخوانی روی کل بازار (دیده‌بان بازار + در صورت وجود حقیقی/حقوقی).

    فقط فیلترهایی که مقدار داده شده‌اند اعمال می‌شوند. ستون‌های محاسباتی به
    خروجی اضافه می‌شوند و ردیف‌های بدون دادهٔ لازم حذف نمی‌شوند مگر اینکه
    فیلتر مربوطه فعال باشد (در آن صورت ردیفِ بدون مقدار رد می‌شود).
    """
    if market_watch is None or market_watch.empty:
        return market_watch.copy() if market_watch is not None else pd.DataFrame()
    df = market_watch.copy()
    ks_by_inscode: dict[str, Any] = {}
    if key_stats is not None and not key_stats.empty and "inscode" in key_stats.columns:
        ks_by_inscode = {str(r["inscode"]): r for _, r in key_stats.iterrows()}

    powers, flows, liqs = [], [], []
    for _, row in df.iterrows():
        inscode = str(row.get("inscode", ""))
        bp: float | None = None
        flow: float | None = None
        if client_types_map and inscode in client_types_map:
            ct = client_types_map[inscode]
            if ct is not None and not ct.empty:
                enriched = money_flow(buying_power(ct), last_price=_to_float_or_none(row.get("last_price")))
                r0 = enriched.iloc[0]
                bp = _to_float_or_none(r0.get("buying_power_individual"))
                flow = _to_float_or_none(r0.get("money_flow_rial"))
        powers.append(bp)
        flows.append(flow)
        liqs.append(liquidity_score(row, ks_by_inscode.get(inscode)))
    df["buying_power_individual"] = powers
    df["money_flow_rial"] = flows
    df["liquidity_score"] = liqs

    if min_buying_power is not None:
        df = df[df["buying_power_individual"].notna() & (df["buying_power_individual"] >= float(min_buying_power))]
    if min_money_flow_rial is not None:
        df = df[df["money_flow_rial"].notna() & (df["money_flow_rial"] >= float(min_money_flow_rial))]
    if min_liquidity_score is not None:
        df = df[df["liquidity_score"].notna() & (df["liquidity_score"] >= float(min_liquidity_score))]
    return df.reset_index(drop=True)


def compute_money_flow_series(client_history: pd.DataFrame, price_history: pd.DataFrame | None = None,
                              *, vol_window: int = 20) -> pd.DataFrame:
    """تابلوخوانی سری زمانی: پول هوشمند روی تاریخچه حقیقی/حقوقی + سابقه قیمت.

    ورودی اصلی خروجی ``tsetmc.get_client_type_history`` است؛ اگر
    ``price_history`` (خروجی ``get_price_history``/``get_daily_list``) داده
    شود روی تاریخ به آن join می‌شود تا قیمت پایانی/آخرین قیمت در فرمول‌ها
    باشد، وگرنه ستون‌های قیمتی از خود تاریخچه (در صورت وجود) خوانده می‌شوند.
    خروجی شامل سرانه خرید/فروش حقیقی (ریال و میلیون تومان)، قدرت خریدار،
    جریان خالص پول حقیقی، درصد تغییر مالکیت و پرچم‌های ورود/خروج پول هوشمند است.
    """
    from .quant import compute_money_flow

    df = client_history.copy()
    if price_history is not None and not price_history.empty and "date" in price_history.columns:
        cols = [c for c in ("date", "close", "adj_close", "volume") if c in price_history.columns]
        price_part = price_history[cols].copy()
        for c in cols:
            if c != "date":
                price_part[c] = pd.to_numeric(price_part[c], errors="coerce")
        df = df.merge(price_part, on="date", how="left", suffixes=("", "_price"))
        if "volume_price" in df.columns:
            df["volume"] = df["volume_price"]
            df = df.drop(columns=["volume_price"])
    return compute_money_flow(df, vol_window=vol_window)


def tablou_series_snapshot(client_history: pd.DataFrame, price_history: pd.DataFrame | None = None,
                           *, vol_window: int = 20) -> dict[str, Any]:
    """خلاصه آخرین ردیف تابلوخوانی سری زمانی (قدرت خریدار، پول هوشمند، تغییر مالکیت و …)."""
    flow = compute_money_flow_series(client_history, price_history, vol_window=vol_window)
    if flow.empty:
        return {}
    last = flow.iloc[-1]
    keys = ["real_buy_per_capita", "real_sell_per_capita", "buyer_power_ratio",
            "net_real_value", "ownership_change_pct", "close_vs_final_pct", "vol_ratio",
            "smart_money_entry", "smart_money_exit"]
    out: dict[str, Any] = {}
    for k in keys:
        if k in flow.columns:
            v = last.get(k)
            out[k] = bool(v) if k.startswith("smart_money") else (None if pd.isna(v) else float(v))
    if "date" in flow.columns:
        out["date"] = str(last.get("date"))
    return out
