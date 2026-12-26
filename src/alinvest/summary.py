"""خلاصهٔ یک‌صفحه‌ای نماد: ``symbol_summary`` و ``alinvest-core summary``.

مبلغ‌های صورت مالی به میلیون ریال‌اند. عددی که قابل محاسبه نباشد ``None``
می‌ماند و دلیلش در ``errors`` ثبت می‌شود؛ هیچ عددی حدس زده نمی‌شود.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from . import api, dividends, fundamental, tablou, tsetmc, ttm


@dataclass
class SymbolSummary:
    symbol: str
    price: float | None = None
    price_date: str | None = None
    ttm_period_end: str | None = None
    ttm_revenue: float | None = None
    ttm_net_profit: float | None = None
    gross_margin_pct: float | None = None
    net_margin_pct: float | None = None
    eps_ttm: float | None = None
    pe_ttm: float | None = None
    sector_pe: float | None = None
    debt_to_assets_pct: float | None = None
    debt_to_equity: float | None = None
    dps: float | None = None
    dps_fiscal_year: str | None = None
    dividend_yield_pct: float | None = None
    buyer_power_ratio: float | None = None
    net_real_value: float | None = None
    consolidated: bool = False
    errors: dict[str, str] = field(default_factory=dict)
    sources: dict[str, int] = field(default_factory=dict)
    """شمارهٔ اطلاعیهٔ کدال (TracingNo) پشت هر بخش، برای تطبیق دستی."""


def symbol_summary(symbol: str, *, consolidated: bool = False) -> SymbolSummary:
    """قیمت، سودآوری دوازده‌ماهه، P/E، بدهی، سود نقدی و پول هوشمند یک نماد."""
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("symbol باید نماد غیرخالی باشد")
    symbol = symbol.strip()
    out = SymbolSummary(symbol=symbol, consolidated=consolidated)
    history: list[Any] = []

    def part(name: str, func: Callable[[], None]) -> None:
        try:
            func()
        except Exception as exc:  # خطای یک بخش بقیه را متوقف نمی‌کند
            out.errors[name] = f"{type(exc).__name__}: {exc}"

    def price() -> None:
        frame = tsetmc.get_price_history(symbol)
        history.append(frame)
        last = frame.iloc[-1]
        out.price = float(last["adj_close"])
        out.price_date = str(last["date"].date())

    def profit() -> None:
        result = ttm.ttm_income(symbol, consolidated=consolidated)
        if result is None:
            raise LookupError("صورت سود و زیانی پیدا نشد")
        rows = result.table.dropna(subset=["ttm"])
        margins = fundamental.profitability_margins(dict(zip(rows["label"], rows["ttm"])))
        out.ttm_period_end = result.period_end
        for key, attr in (("ttm", "tracing_no"), ("ttm_annual", "annual_tracing_no")):
            if getattr(result, attr, None):
                out.sources[key] = getattr(result, attr)
        out.ttm_revenue = margins["revenue"]
        out.ttm_net_profit = margins["net_profit"]
        out.gross_margin_pct = margins["gross_margin_pct"]
        out.net_margin_pct = margins["net_margin_pct"]

    def valuation() -> None:
        info = tsetmc.get_instrument_info(symbol)
        sector = info.get("sector_pe")
        out.sector_pe = sector if sector and sector > 0 else None
        shares = info.get("total_shares")
        if not shares or out.ttm_net_profit is None:
            return
        out.eps_ttm = round(out.ttm_net_profit * 1_000_000 / shares, 1)
        if out.price and out.eps_ttm > 0:  # P/E برای زیان‌ده معنا ندارد
            out.pe_ttm = round(out.price / out.eps_ttm, 2)

    def debt() -> None:
        reports = api.balance_sheet(symbol, max_reports=1, progress=False)
        if not reports:
            raise LookupError("ترازنامه‌ای پیدا نشد")
        ratios = fundamental.leverage_ratio(reports[0].row_code_df)
        if getattr(reports[0], "tracing_no", None):
            out.sources["balance"] = reports[0].tracing_no
        out.debt_to_assets_pct = ratios["debt_to_assets_pct"]
        out.debt_to_equity = ratios["debt_to_equity"]

    def dividend() -> None:
        row = dividends.get_dividends(symbol, max_years=1).iloc[-1]
        out.dps = float(row["dps_after_tax"])
        if row.get("tracing_no"):
            out.sources["dps"] = int(row["tracing_no"])
        out.dps_fiscal_year = row["fiscal_year_end"]
        if out.price:
            out.dividend_yield_pct = round(out.dps / out.price * 100, 2)

    def money_flow() -> None:
        clients = tsetmc.get_client_type_history(symbol)
        snapshot = tablou.tablou_series_snapshot(clients, history[0] if history else None)
        out.buyer_power_ratio = snapshot.get("buyer_power_ratio")
        out.net_real_value = snapshot.get("net_real_value")

    for name, func in (("price", price), ("ttm", profit), ("valuation", valuation),
                       ("balance", debt), ("dps", dividend), ("money_flow", money_flow)):
        part(name, func)
    return out


_LABELS = (
    ("price", "قیمت پایانی (ریال)"), ("price_date", "تاریخ قیمت"),
    ("ttm_period_end", "پایان دورهٔ TTM"), ("ttm_revenue", "درآمد ۱۲ ماهه (میلیون ریال)"),
    ("ttm_net_profit", "سود خالص ۱۲ ماهه (میلیون ریال)"), ("gross_margin_pct", "حاشیه ناخالص ٪"),
    ("net_margin_pct", "حاشیه خالص ٪"), ("eps_ttm", "EPS دوازده‌ماهه (ریال)"),
    ("pe_ttm", "P/E دوازده‌ماهه"), ("sector_pe", "P/E گروه"),
    ("debt_to_assets_pct", "بدهی به دارایی ٪"), ("debt_to_equity", "بدهی به حقوق مالکانه"),
    ("dps", "سود نقدی هر سهم (ریال)"), ("dps_fiscal_year", "سال مالی سود نقدی"),
    ("dividend_yield_pct", "بازده نقدی ٪"), ("buyer_power_ratio", "قدرت خریدار حقیقی"),
    ("net_real_value", "خالص پول حقیقی (ریال)"),
)


def format_summary(data: SymbolSummary) -> str:
    """متن خوانا برای چاپ یا ارسال در ربات."""
    lines = [f"{data.symbol} — {'تلفیقی' if data.consolidated else 'غیرتلفیقی'}"]
    for name, label in _LABELS:
        value = getattr(data, name)
        if value is None:
            value = "—"
        elif isinstance(value, float):
            value = f"{value:,.2f}".rstrip("0").rstrip(".")
        lines.append(f"{label}: {value}")
    names = {"ttm": "سود", "ttm_annual": "سال مالی قبل", "balance": "ترازنامه", "dps": "مجمع"}
    if data.sources:
        lines.append("اطلاعیه‌های مبنا: " + "، ".join(
            f"{names.get(k, k)} {v}" for k, v in data.sources.items()))
    lines += [f"⚠ {name}: {message}" for name, message in data.errors.items()]
    return "\n".join(lines)


__all__ = ["SymbolSummary", "symbol_summary", "format_summary"]
