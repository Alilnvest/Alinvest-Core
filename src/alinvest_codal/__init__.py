"""
Alinvest-Codal
=========
کتابخانهٔ پایتون برای جست‌وجو، دریافت و پردازش داده‌های منتشرشده در کدال.

اصول طراحی:
  - نماد همیشه زنده روی search.codal.ir چک می‌شه -> نمادهای تازه (توسن) از روز اول کار می‌کنن.
  - صورت‌هایِ مالیِ اصلی از متغیرِ جاواسکریپتِ `datasource` توی صفحه‌ی گزارش خونده می‌شن، نه از دانلودِ اکسل.
  - چندتا sheet (شرکت‌هایِ فرعی/وابسته، اعضایِ هیئت‌مدیره) اصلاً تویِ اون
    datasource نیستن -- برایِ اون‌ها ضمیمه‌ی اکسلِ خودِ اطلاعیه با تطابقِ
    دقیقِ اسمِ شیت خونده می‌شه (fetch_excel_sheet؛ نگاه کن به CHANGELOG ۰.۸.۹).
  - سرفصل‌ها با row_code ایندکس می‌شن (پایدارتر از تطبیقِ متنی).
  - ردیف‌های توضیحیِ بی‌مقدار (زیرِ جدول) به‌صورتِ پیش‌فرض حذف می‌شن.
  - قبل از گرفتنِ datasource، عنوانِ اطلاعیه چک می‌شه تا وقتِ اطلاعیه‌های غیرمالی هدر نره.
"""

from ._version import __version__

BRAND = "Alinvest"
DISTRIBUTION_NAME = "Alinvest-Codal"
from .exceptions import (
    CodalError,
    SymbolNotFoundError,
    DataSourceError,
    NetworkError,
    ExcelParseError,
    RateLimitError,
    NewerReportSkippedWarning,
)
from .http import reset_circuit_breaker, configure, clear_cache, safe_mode, fast_mode, symbol_pause, reset_symbol_pacing
from .letter_codes import LETTER_CODES, describe_letter_code
from .utils import validate_jdate
from .progress import ConsoleProgress, SearchProgress
from .models import Letter, Company, DataSourceResult, FinancialReport, PortfolioReport, ReportQuality, SubsidiaryCompany, BoardMember, FinancialSnapshot
from .search import search_letters, get_letter, latest_letter
from .datasource import get_datasource, get_datasource_result, fetch_report_html
from .sheets import SheetOption, SheetContent, parse_sheet_menu, list_sheets, read_sheet
from .frames import cells_to_dataframe, cells_to_grid, apply_row_code_map
from .reports import (
    fetch_financial_reports,
    fetch_structured_sheet,
    fetch_excel_sheet,
    fetch_company_snapshot,
    FULL_STATEMENT_SHEET_IDS,
    income_statement,
    balance_sheet,
    monthly_activity,
    cash_flow_statement,
    equity_changes_statement,
    comprehensive_income_statement,
    subsidiary_companies,
    affiliated_companies,
    board_members,
    latest_income,
    latest_balance_sheet,
    latest_cash_flow,
    list_subsidiaries,
    list_affiliates,
    list_board_members,
    financial_snapshot,
    compare_report_data,
    auditor_opinion_text,
    fund_portfolio,
    looks_like_financial_report,
    looks_like_portfolio_report,
)

from .checks import CheckResult, analyze_statement, analyze_set, analyze_portfolio, statement_kind, cash_flow_method
from .audit import SymbolAudit, audit_symbol, audit_symbols, write_reports, detect_kind
from .funds import (
    FundStatement,
    find_fund_sheet,
    fund_statement,
    fund_income_statement,
    fund_net_assets,
    fund_net_assets_activity,
    fund_cash_flow_statement,
)
__all__ = [
    "CheckResult", "analyze_statement", "analyze_set", "analyze_portfolio",
    "statement_kind", "cash_flow_method", "SymbolAudit", "audit_symbol", "audit_symbols",
    "write_reports", "detect_kind",
    "CodalError",
    "SymbolNotFoundError",
    "DataSourceError",
    "NetworkError",
    "ExcelParseError",
    "RateLimitError",
    "NewerReportSkippedWarning",
    "reset_circuit_breaker",
    "configure",
    "clear_cache",
    "safe_mode",
    "fast_mode",
    "symbol_pause",
    "reset_symbol_pacing",
    "LETTER_CODES",
    "describe_letter_code",
    "validate_jdate",
    "SearchProgress",
    "ConsoleProgress",
    "Letter",
    "Company",
    "DataSourceResult",
    "FinancialReport",
    "PortfolioReport",
    "ReportQuality",
    "SubsidiaryCompany",
    "BoardMember",
    "FinancialSnapshot",
    "search_letters",
    "get_letter",
    "latest_letter",
    "get_datasource",
    "get_datasource_result",
    "fetch_report_html",
    "SheetOption",
    "SheetContent",
    "parse_sheet_menu",
    "list_sheets",
    "read_sheet",
    "cells_to_dataframe",
    "cells_to_grid",
    "apply_row_code_map",
    "fetch_financial_reports",
    "fetch_structured_sheet",
    "fetch_excel_sheet",
    "fetch_company_snapshot",
    "FULL_STATEMENT_SHEET_IDS",
    "income_statement",
    "balance_sheet",
    "monthly_activity",
    "cash_flow_statement",
    "equity_changes_statement",
    "comprehensive_income_statement",
    "subsidiary_companies",
    "affiliated_companies",
    "board_members",
    "latest_income",
    "latest_balance_sheet",
    "latest_cash_flow",
    "list_subsidiaries",
    "list_affiliates",
    "list_board_members",
    "financial_snapshot",
    "compare_report_data",
    "auditor_opinion_text",
    "fund_portfolio",
    "FundStatement",
    "find_fund_sheet",
    "fund_statement",
    "fund_income_statement",
    "fund_net_assets",
    "fund_net_assets_activity",
    "fund_cash_flow_statement",
    "looks_like_financial_report",
    "looks_like_portfolio_report",
    "__version__",
    "BRAND",
    "DISTRIBUTION_NAME",
]


# 1.0 additions; the imports above intentionally remain for 0.9 compatibility.
from .api import (
    async_balance_sheet,
    async_income_statement,
    balance_sheet as modern_balance_sheet,
    income_statement as modern_income_statement,
)
from .cache import Cache
from .config import CodalConfig, DEFAULT_CONFIG
from .endpoints import BROWSER_HEADERS, CodalEndpoint
from .http import CodalHTTPClient
from .exceptions import CodalNetworkError, CodalNotFoundError, CodalParsingError
from .codal import Codal
from .health import health_check
from .automation import CodalRun, CodalBot, OperationResult, fetch_since
from .store import SQLiteStore, StoredDatasource
from .monthly import (
    list_monthly_letters, find_monthly_letter, latest_monthly_letter,
    get_monthly_activity, get_monthly_production_sales, get_monthly_materials,
)
from .discovery import find_companies, financial_years, find_annual_report, find_interim_report
from .ttm import TTMIncome, compute_ttm, ttm_income

# New names are aliases at the package boundary; the legacy names above retain
# their richer optional arguments and historical report types.
__all__ += [
    "CodalConfig", "DEFAULT_CONFIG", "Cache", "CodalEndpoint", "BROWSER_HEADERS",
    "CodalHTTPClient", "CodalNetworkError", "CodalNotFoundError", "CodalParsingError",
    "async_income_statement", "async_balance_sheet", "modern_income_statement", "modern_balance_sheet", "Codal", "health_check", "CodalRun", "CodalBot", "OperationResult", "fetch_since",
    "SQLiteStore", "StoredDatasource",
    "list_monthly_letters", "find_monthly_letter", "latest_monthly_letter",
    "get_monthly_activity", "get_monthly_production_sales", "get_monthly_materials",
    "find_companies", "financial_years", "find_annual_report",
    "find_interim_report", "TTMIncome", "compute_ttm", "ttm_income",
]
# The stable 1.0 API must win at the package boundary.  The underlying legacy
# implementation is still available as reports.income_statement and retains
# its historical optional arguments.
income_statement = modern_income_statement  # noqa: F811 — legacy name intentionally replaced at package boundary
balance_sheet = modern_balance_sheet  # noqa: F811 — legacy name intentionally replaced at package boundary


# --- 2.0: بازار (TSETMC)، تابلوخوانی، تکنیکال، بنیادی و اسکرینر ---
# این بخش فقط اضافه شده است؛ همهٔ نام‌های 1.x بالا بدون تغییر باقی مانده‌اند.
from . import tsetmc as _tsetmc_module
from . import tablou as _tablou_module
from . import technical as _technical_module
from . import fundamental as _fundamental_module
from . import screening as _screening_module

tsetmc = _tsetmc_module
tablou = _tablou_module
technical = _technical_module
fundamental = _fundamental_module
screening = _screening_module

from .tsetmc import (
    SymbolInfo,
    resolve_symbol,
    search_symbols,
    last_trade_day,
    get_instrument_info,
    get_price_history,
    get_index_history,
    get_orderbook,
    get_trade_details,
    get_shareholders,
    get_client_types,
    get_market_watch,
    get_key_stats,
)
from .technical import add_indicators as technical_add_indicators, analyze as technical_analyze
from .tablou import tablou_snapshot, screen_tablou
from .fundamental import peer_comparison, screen_fundamental
from .screening import scan_market, save_scan

__all__ += [
    "tsetmc", "tablou", "technical", "fundamental", "screening",
    "SymbolInfo", "resolve_symbol", "search_symbols", "last_trade_day",
    "get_instrument_info", "get_price_history", "get_index_history",
    "get_orderbook", "get_trade_details", "get_shareholders",
    "get_client_types", "get_market_watch", "get_key_stats",
    "technical_add_indicators", "technical_analyze",
    "tablou_snapshot", "screen_tablou", "peer_comparison",
    "screen_fundamental", "scan_market", "save_scan",
]


# --- 2.1: تعدیل قیمت، تاریخچه حقیقی/حقوقی، پول هوشمند، قدرت حرکت، زیگزاگ،
# اسکرینر صف، رویدادهای شرکتی (DPS/افزایش سرمایه)، داده زنده جدید و استریمر ---
from . import quant as _quant_module
from . import stream as _stream_module

quant = _quant_module
stream = _stream_module

from .tsetmc import (
    get_client_type_history,
    get_share_changes,
    get_dps,
    get_daily_list,
    get_closing_info,
    get_trade_intraday,
    get_best_limits_now,
    get_indices_live,
    get_index_b2_history,
    get_market_overview,
    get_market_watch_json,
    apply_gap_adjustment,
    apply_capital_adjustment,
)
from .quant import compute_money_flow, compute_movement_power, detect_swing_legs
from .stream import MarketEvent, MarketWatcher, is_market_open
from .tablou import compute_money_flow_series, tablou_series_snapshot
from .screening import filter_buy_queue, filter_sell_queue, filter_positive_tick_surge
from .fundamental import dividend_yield

__all__ += [
    "quant", "stream",
    "get_client_type_history", "get_share_changes", "get_dps", "get_daily_list",
    "get_closing_info", "get_trade_intraday", "get_best_limits_now",
    "get_indices_live", "get_index_b2_history", "get_market_overview",
    "get_market_watch_json", "apply_gap_adjustment", "apply_capital_adjustment",
    "compute_money_flow", "compute_movement_power", "detect_swing_legs",
    "MarketEvent", "MarketWatcher", "is_market_open",
    "compute_money_flow_series", "tablou_series_snapshot",
    "filter_buy_queue", "filter_sell_queue", "filter_positive_tick_surge",
    "dividend_yield",
]


# --- 2.2: تعدیل کامل، کیفیت داده، تقویم رویدادها، بک‌تست، انبار داده، هشدار ---
from . import adjust as _adjust_module
from . import quality as _quality_module
from . import events as _events_module
from . import backtest as _backtest_module
from . import warehouse as _warehouse_module
from . import alerts as _alerts_module

adjust = _adjust_module
quality = _quality_module
events = _events_module
backtest = _backtest_module
warehouse = _warehouse_module
alerts = _alerts_module

from .adjust import apply_full_adjustment, adjustment_factors
from .quality import validate_history, flag_price_anomalies, detect_trading_halts, freshness_report, quality_score
from .events import build_event_calendar, events_between
from .backtest import BacktestConfig, BacktestResult, run_backtest, signals_from_money_flow, signals_from_movement_power
from .warehouse import DataWarehouse, warehouse_available_formats
from .alerts import Alert, AlertRule, AlertEngine, queue_alerts, smart_money_alerts, volume_spike_alerts
from .fundamental import earnings_quality, cash_flow_ratios, dupont_decomposition

__all__ += [
    "adjust", "quality", "events", "backtest", "warehouse", "alerts",
    "apply_full_adjustment", "adjustment_factors",
    "validate_history", "flag_price_anomalies", "detect_trading_halts",
    "freshness_report", "quality_score",
    "build_event_calendar", "events_between",
    "BacktestConfig", "BacktestResult", "run_backtest",
    "signals_from_money_flow", "signals_from_movement_power",
    "DataWarehouse", "warehouse_available_formats",
    "Alert", "AlertRule", "AlertEngine", "queue_alerts",
    "smart_money_alerts", "volume_spike_alerts",
    "earnings_quality", "cash_flow_ratios", "dupont_decomposition",
]


# --- 2.3: دانلود یکجا، کندل دقیقه‌ای، بک‌تست پرتفوی/walk-forward،
# رویدادهای کدال، امتیازهای Piotroski/Altman و گزارش‌ساز Excel/HTML ---
from . import bulk as _bulk_module
from . import intraday as _intraday_module
from . import portfolio as _portfolio_module
from . import reporting as _reporting_module

bulk = _bulk_module
intraday = _intraday_module
portfolio = _portfolio_module
reporting = _reporting_module

from .bulk import BulkDownloadReport, download_symbols, download_market
from .intraday import ticks_to_candles, get_intraday_candles
from .portfolio import PortfolioResult, run_portfolio_backtest, walk_forward
from .reporting import export_report_excel, export_report_html
from .events import codal_events
from .fundamental import piotroski_score, altman_z_score

__all__ += [
    "bulk", "intraday", "portfolio", "reporting",
    "BulkDownloadReport", "download_symbols", "download_market",
    "ticks_to_candles", "get_intraday_candles",
    "PortfolioResult", "run_portfolio_backtest", "walk_forward",
    "export_report_excel", "export_report_html",
    "codal_events", "piotroski_score", "altman_z_score",
]

from .summary import SymbolSummary, format_summary, symbol_summary

__all__ += ["SymbolSummary", "symbol_summary", "format_summary"]
