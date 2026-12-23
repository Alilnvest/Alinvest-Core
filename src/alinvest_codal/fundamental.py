"""تحلیل بنیادی سبک: نسبت‌های ارزش‌گذاری و رشد، روی دادهٔ واقعیِ موجود.

منابع داده: ``tsetmc.get_instrument_info`` (EPS برآوردی، P/E گروه، PSR)،
``tsetmc.get_market_watch`` (EPS، تعداد سهام، قیمت) و صورت‌های مالیِ کدال
(خروجی توابع ``income_statement`` و ...). هیچ دادهٔ ساختگی ساخته نمی‌شود؛
نسبتِ غیرقابل محاسبه ``None`` است.
"""
from __future__ import annotations

import math
from typing import Any

import pandas as pd

from .checks import index_rows, row_key

__all__ = [
    "valuation_ratios",
    "profitability_margins",
    "growth_rates",
    "leverage_ratio",
    "peer_comparison",
    "screen_fundamental",
    "dividend_yield",
    "earnings_quality",
    "cash_flow_ratios",
    "dupont_decomposition",
    "piotroski_score",
    "altman_z_score",
]


def _f(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _div(numerator: Any, denominator: Any) -> float | None:
    n, d = _f(numerator), _f(denominator)
    if n is None or d is None or d == 0:
        return None
    return n / d


def valuation_ratios(*, price: float | None = None, eps: float | None = None,
                     sector_pe: float | None = None, psr: float | None = None,
                     sales_per_share: float | None = None,
                     market_cap: float | None = None) -> dict[str, Any]:
    """نسبت‌های ارزش‌گذاری: P/E، مقایسه با P/E گروه، P/S و ارزش بازار.

    هر ورودیِ ناموجود فقط نسبتِ وابسته به خودش را ``None`` می‌کند.
    """
    pe = _div(price, eps) if (price is not None and eps is not None) else None
    ps = psr if psr is not None else _div(price, sales_per_share)
    sector_premium = None
    if pe is not None and sector_pe not in (None, 0):
        sector_premium = round((pe / float(sector_pe) - 1.0) * 100.0, 2)
    return {
        "pe": pe,
        "sector_pe": _f(sector_pe),
        "pe_vs_sector_pct": sector_premium,
        "ps": ps,
        "market_cap": _f(market_cap),
        "price": _f(price),
        "eps": _f(eps),
    }


def profitability_margins(income: pd.DataFrame | dict[str, Any] | None) -> dict[str, Any]:
    """حاشیه‌های سود از صورت سود و زیان کدال (درصدی).

    ورودی می‌تواند DataFrame خروجی ``income_statement`` یا دیکشنریِ آماده باشد.
    کلیدهای شناخته‌شده با جست‌وجوی متنی روی نام سرفصل‌ها پیدا می‌شوند؛ اگر
    سرفصلی پیدا نشود مقدار ``None`` می‌ماند (حدس زده نمی‌شود).
    """
    values = _extract_statement_values(income)
    revenue = _pick(values, ("درآمدهای عملیاتی", "درآمد عملیاتی", "جمع درآمدهای عملیاتی", "جمع درآمد عملیاتی", "فروش خالص", "فروش"))
    gross = _pick(values, ("سود ناخالص",))
    operating = _pick(values, ("سود عملیاتی",))
    net = _pick(values, ("سود خالص",))
    return {
        "gross_margin_pct": _pct(gross, revenue),
        "operating_margin_pct": _pct(operating, revenue),
        "net_margin_pct": _pct(net, revenue),
        "revenue": revenue,
        "gross_profit": gross,
        "operating_profit": operating,
        "net_profit": net,
    }


def _pct(part: float | None, whole: float | None) -> float | None:
    ratio = _div(part, whole)
    return None if ratio is None else round(ratio * 100.0, 2)


def _extract_statement_values(income: Any) -> dict[str, float | None]:
    """برچسب ← مقدار دورهٔ جاری، از دیکشنری، دیتافریم کدال یا دیتافریم دلخواه."""
    if income is None:
        return {}
    if isinstance(income, dict):
        return {str(k): _f(v) for k, v in income.items()}
    if not isinstance(income, pd.DataFrame) or income.empty:
        return {}
    out: dict[str, float | None] = {}
    if all(isinstance(c, int) for c in income.columns):
        # ``row_code_df`` کدال: ستون‌ها عددی‌اند و اولین ستون عددی بعد از شرح، دورهٔ جاری است.
        for row in index_rows(income):
            if row["label"] and row["vals"]:
                out.setdefault(row["label"], row["vals"][min(row["vals"])])
        return out
    numeric = [c for c in income.columns[1:] if pd.api.types.is_numeric_dtype(income[c])]
    for _, row in income.iterrows():
        label = str(row.get(income.columns[0], "")).strip()
        if label and numeric:
            out[label] = _f(row.get(numeric[-1]))
    return out


def _pick(values: dict[str, float | None], needles: tuple[str, ...]) -> float | None:
    """فقط تطبیق دقیق برچسب (با یکسان‌سازی ي/ك و پرانتز).

    تطبیق پیشوندی عمداً وجود ندارد: «جمع دارایی‌های جاری» نباید به‌جای
    «جمع دارایی‌ها» برداشته شود. برچسب ناشناخته یعنی ``None``، نه حدس.
    """
    keys: dict[str, float] = {}
    for label, val in values.items():
        if val is not None:
            keys.setdefault(row_key(label).replace("سودزیان", "سود"), val)
    for needle in needles:
        key = row_key(needle)
        if key in keys:
            return keys[key]
    return None


def growth_rates(series: pd.Series | list[float] | None) -> dict[str, Any]:
    """رشد دوره‌به‌دوره و CAGR یک سری زمانی (مثلاً درآمد یا سود خالص سالانه)."""
    if series is None:
        return {"period_growth_pct": [], "cagr_pct": None}
    s = pd.Series(series, dtype="float64").dropna()
    if len(s) < 2:
        return {"period_growth_pct": [], "cagr_pct": None}
    growth = ((s.pct_change().dropna()) * 100.0).round(2).tolist()
    cagr = None
    if len(s) >= 2 and s.iloc[0] not in (0, None) and s.iloc[-1] is not None:
        try:
            ratio = float(s.iloc[-1]) / float(s.iloc[0])
            if ratio > 0:
                cagr = round((ratio ** (1.0 / (len(s) - 1)) - 1.0) * 100.0, 2)
        except (TypeError, ValueError, ZeroDivisionError):
            cagr = None
    return {"period_growth_pct": growth, "cagr_pct": cagr}


def leverage_ratio(balance: pd.DataFrame | dict[str, Any] | None) -> dict[str, Any]:
    """نسبت بدهی و اهرم از ترازنامهٔ کدال: بدهی/دارایی و بدهی/حقوق صاحبان سهام (درصد/نسبت)."""
    values = _extract_statement_values(balance)
    assets = _pick(values, ("جمع دارایی‌ها", "جمع کل دارایی‌ها", "دارایی‌ها"))
    liabilities = _pick(values, ("جمع بدهی‌ها", "جمع کل بدهی‌ها", "بدهی‌ها"))
    equity = _pick(values, ("جمع حقوق مالکانه", "جمع حقوق صاحبان سهام", "حقوق مالکانه", "حقوق صاحبان سهام"))
    return {
        "debt_to_assets_pct": _pct(liabilities, assets),
        "debt_to_equity": _div(liabilities, equity),
        "total_assets": assets,
        "total_liabilities": liabilities,
        "total_equity": equity,
    }


def peer_comparison(market_watch: pd.DataFrame, *, group_col: str = "group_number",
                    price_col: str = "last_price", eps_col: str = "eps") -> pd.DataFrame:
    """مقایسهٔ هم‌گروه: رتبهٔ P/E هر نماد در گروه خودش (دادهٔ دیده‌بان بازار).

    خروجی همان DataFrame با ستون‌های ``pe``، ``peer_pe_median`` و ``peer_pe_rank``
    است؛ نمادهای بدون EPS/قیمت معتبر ``pe=None`` می‌گیرند و رتبه نمی‌گیرند.
    """
    if market_watch is None or market_watch.empty:
        return market_watch.copy() if market_watch is not None else pd.DataFrame()
    df = market_watch.copy()
    price = pd.to_numeric(df[price_col], errors="coerce") if price_col in df.columns else pd.Series([None] * len(df), index=df.index)
    eps = pd.to_numeric(df[eps_col], errors="coerce") if eps_col in df.columns else pd.Series([None] * len(df), index=df.index)
    df["pe"] = (price / eps.replace(0, pd.NA)).where((eps > 0) & (price > 0))
    if group_col in df.columns:
        df["peer_pe_median"] = df.groupby(group_col)["pe"].transform("median")
        df["peer_pe_rank"] = df.groupby(group_col)["pe"].rank(method="min", ascending=True)
    else:
        df["peer_pe_median"] = df["pe"].median()
        df["peer_pe_rank"] = df["pe"].rank(method="min", ascending=True)
    return df


def screen_fundamental(market_watch: pd.DataFrame, *, max_pe: float | None = None,
                       min_eps: float | None = None,
                       min_value: float | None = None,
                       price_col: str = "last_price", eps_col: str = "eps",
                       value_col: str = "value") -> pd.DataFrame:
    """اسکرین بنیادی ساده روی دیده‌بان بازار: سقف P/E، کف EPS و کف ارزش معاملات."""
    if market_watch is None or market_watch.empty:
        return market_watch.copy() if market_watch is not None else pd.DataFrame()
    df = market_watch.copy()
    price = pd.to_numeric(df[price_col], errors="coerce") if price_col in df.columns else pd.Series(index=df.index, dtype=float)
    eps = pd.to_numeric(df[eps_col], errors="coerce") if eps_col in df.columns else pd.Series(index=df.index, dtype=float)
    df["pe"] = (price / eps.replace(0, pd.NA)).where((eps > 0) & (price > 0))
    if max_pe is not None:
        df = df[df["pe"].notna() & (df["pe"] <= float(max_pe))]
    if min_eps is not None:
        df = df[eps.loc[df.index].notna() & (eps.loc[df.index] >= float(min_eps))]
    if min_value is not None and value_col in df.columns:
        vals = pd.to_numeric(df[value_col], errors="coerce")
        df = df[vals.notna() & (vals >= float(min_value))]
    return df.reset_index(drop=True)


def dividend_yield(dps: pd.DataFrame | dict[str, Any] | None, *, price: float | None = None,
                   latest_only: bool = True) -> dict[str, Any]:
    """بازده نقدی از DPS: سود نقدی هر سهم ÷ قیمت (درصد).

    ورودی خروجی ``tsetmc.get_dps`` (ستون ``dps_after_tax``) یا دیکشنری آماده
    است. با ``latest_only=True`` آخرین رویداد ملاک است. اگر DPS یا قیمت
    نباشد، ``yield_pct=None`` برمی‌گردد (صفر ساختگی ساخته نمی‌شود).
    """
    dps_value: float | None = None
    dps_date = None
    if dps is None:
        pass
    elif isinstance(dps, dict):
        dps_value = _f(dps.get("dps_after_tax") or dps.get("dps"))
        dps_date = dps.get("date")
    elif isinstance(dps, pd.DataFrame) and not dps.empty and "dps_after_tax" in dps.columns:
        series = pd.to_numeric(dps["dps_after_tax"], errors="coerce").dropna()
        if len(series):
            dps_value = float(series.iloc[-1])
            if "date" in dps.columns:
                dps_date = str(dps["date"].iloc[-1])
    y = _div(dps_value, price)
    return {
        "dps": dps_value,
        "dps_date": dps_date,
        "price": _f(price),
        "yield_pct": None if y is None else round(y * 100.0, 2),
    }


def earnings_quality(income: Any = None, *, operating_cash_flow: float | None = None,
                     net_income: float | None = None, total_assets: float | None = None,
                     revenue: float | None = None) -> dict[str, Any]:
    """کیفیت سود: نسبت جریان نقد عملیاتی به سود خالص و بازده دارایی.

    ورودی می‌تواند خروجی صورت سود و زیان کدال (دیکشنری/دیتافریم) یا مقادیر
    مستقیم باشد. نسبت بالاتر از ۱ یعنی سود با نقد واقعی پشتیبانی می‌شود.
    مقدار ناموجود ``None`` می‌ماند (صفر ساختگی ساخته نمی‌شود).
    """
    values = _extract_statement_values(income) if income is not None else {}
    ni = _f(net_income) if net_income is not None else values.get("net_income", _pick(values, ("سود خالص",)))
    ocf = _f(operating_cash_flow)
    assets = _f(total_assets) if total_assets is not None else values.get("total_assets", _pick(values, ("جمع دارایی‌ها",)))
    rev = _f(revenue) if revenue is not None else values.get("revenue", _pick(values, ("درآمدهای عملیاتی", "درآمد عملیاتی")))
    return {
        "net_income": ni,
        "operating_cash_flow": ocf,
        "cash_conversion": _div(ocf, ni),
        "roa_pct": None if _div(ni, assets) is None else round(_div(ni, assets) * 100.0, 2),
        "net_margin_pct": None if _div(ni, rev) is None else round(_div(ni, rev) * 100.0, 2),
    }


def cash_flow_ratios(*, operating_cash_flow: float | None = None,
                     total_debt: float | None = None,
                     interest_expense: float | None = None,
                     capex: float | None = None) -> dict[str, Any]:
    """نسبت‌های جریان نقد: پوشش بدهی، پوشش بهره و جریان نقد آزاد."""
    ocf = _f(operating_cash_flow)
    free_cf = None
    if ocf is not None and _f(capex) is not None:
        free_cf = ocf - float(_f(capex))
    return {
        "operating_cash_flow": ocf,
        "debt_coverage": _div(ocf, total_debt),
        "interest_coverage": _div(ocf, interest_expense),
        "free_cash_flow": free_cf,
    }


def dupont_decomposition(*, net_income: float | None = None,
                         revenue: float | None = None,
                         total_assets: float | None = None,
                         equity: float | None = None) -> dict[str, Any]:
    """تجزیهٔ DuPont سه‌عاملی: حاشیه سود × گردش دارایی × اهرم مالی = ROE."""
    margin = _div(net_income, revenue)
    turnover = _div(revenue, total_assets)
    leverage = _div(total_assets, equity)
    roe = None
    if None not in (margin, turnover, leverage):
        roe = round(float(margin) * float(turnover) * float(leverage) * 100.0, 2)
    return {
        "net_margin_pct": None if margin is None else round(margin * 100.0, 2),
        "asset_turnover": None if turnover is None else round(turnover, 4),
        "equity_multiplier": None if leverage is None else round(leverage, 4),
        "roe_pct": roe,
    }


def piotroski_score(*, net_income: float | None = None, operating_cash_flow: float | None = None,
                    roa: float | None = None, roa_prev: float | None = None,
                    accrual: float | None = None, leverage: float | None = None,
                    leverage_prev: float | None = None, current_ratio: float | None = None,
                    current_ratio_prev: float | None = None, shares_outstanding: float | None = None,
                    shares_prev: float | None = None, gross_margin: float | None = None,
                    gross_margin_prev: float | None = None, asset_turnover: float | None = None,
                    asset_turnover_prev: float | None = None) -> dict[str, Any]:
    """امتیاز Piotroski (F-Score نه‌عاملی، ۰ تا ۹) برای سلامت بنیادی شرکت.

    هر عامل یک امتیاز می‌دهد: سودآوری (سود خالص مثبت، جریان نقد عملیاتی
    مثبت، ROA بالاتر از سال قبل، سود نقدیِ پشتوانهٔ نقدی)، اهرم و نقدینگی
    (بدهی کمتر، نسبت جاری بیشتر، عدم صدور سهام جدید) و کارایی (حاشیه سود
    ناخالص و گردش دارایی بیشتر از سال قبل). عامل ناموجود امتیاز نمی‌گیرد
    و در ``missing`` فهرست می‌شود — امتیاز ساختگی ساخته نمی‌شود.
    """
    checks: dict[str, bool | None] = {
        "net_income_positive": None if net_income is None else net_income > 0,
        "operating_cf_positive": None if operating_cash_flow is None else operating_cash_flow > 0,
        "roa_improving": None if (roa is None or roa_prev is None) else roa > roa_prev,
        "accrual_cash_backed": None if accrual is None else accrual <= 0,
        "leverage_decreasing": None if (leverage is None or leverage_prev is None) else leverage < leverage_prev,
        "liquidity_improving": None if (current_ratio is None or current_ratio_prev is None) else current_ratio > current_ratio_prev,
        "no_new_shares": None if (shares_outstanding is None or shares_prev is None) else shares_outstanding <= shares_prev,
        "gross_margin_improving": None if (gross_margin is None or gross_margin_prev is None) else gross_margin > gross_margin_prev,
        "asset_turnover_improving": None if (asset_turnover is None or asset_turnover_prev is None) else asset_turnover > asset_turnover_prev,
    }
    score = sum(1 for v in checks.values() if v is True)
    return {"score": score, "max_score": 9,
            "missing": [k for k, v in checks.items() if v is None],
            "checks": checks}


def altman_z_score(*, working_capital: float | None = None, total_assets: float | None = None,
                   retained_earnings: float | None = None, ebit: float | None = None,
                   market_value_equity: float | None = None, total_liabilities: float | None = None,
                   revenue: float | None = None) -> dict[str, Any]:
    """Z-Score آلتمن (مدل ۱۹۶۸) برای ریسک ورشکستگی؛ کمتر از ۱٫۸ ناحیه خطر است.

    Z = 1.2X1 + 1.4X2 + 3.3X3 + 0.6X4 + 1.0X5 که X1 سرمایه در گردش/دارایی،
    X2 سود انباشته/دارایی، X3 EBIT/دارایی، X4 ارزش بازار حقوق صاحبان
    سهام/بدهی و X5 فروش/دارایی است. اگر ورودی لازم نباشد Z برابر None است.
    """
    x1 = _div(working_capital, total_assets)
    x2 = _div(retained_earnings, total_assets)
    x3 = _div(ebit, total_assets)
    x4 = _div(market_value_equity, total_liabilities)
    x5 = _div(revenue, total_assets)
    parts = {"X1": x1, "X2": x2, "X3": x3, "X4": x4, "X5": x5}
    if any(v is None for v in parts.values()):
        return {"z_score": None, "zone": None, "components": parts}
    z = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 1.0 * x5
    zone = "distress" if z < 1.8 else ("grey" if z < 2.99 else "safe")
    return {"z_score": round(float(z), 3), "zone": zone,
            "components": {k: round(float(v), 4) for k, v in parts.items()}}
