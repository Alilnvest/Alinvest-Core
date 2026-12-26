"""
Alinvest-Core — داده و تحلیل بازار سرمایهٔ ایران (کدال + TSETMC).

دو شیوهٔ ایمپورت، هر دو رسمی::

    import alinvest as cp                      # توابع پرکاربرد: cp.income_statement(...)
    from alinvest import tablou, technical     # کار تخصصی، بر اساس حوزه

حوزه‌ها: کدال (search, discovery, api, reports, monthly, sheets, funds, checks, audit,
ttm, dividends)، بازار (tsetmc, intraday, stream, bulk)، تحلیل (tablou, technical,
fundamental, quant, screening, summary)، اجرا (adjust, quality, events, backtest,
portfolio, warehouse, alerts, reporting) و ابزار (http, health, doctor, automation).

دادهٔ ناموجود هرگز با عدد ساختگی پر نمی‌شود.
"""
from ._version import __version__

# --- حوزه‌ها ---------------------------------------------------------------
from . import (
    adjust, alerts, api, audit, automation, backtest, bulk, checks, discovery,
    dividends, doctor, events, funds, fundamental, health, http, intraday, monthly,
    portfolio, quality, quant, reporting, reports, screening, search, sheets,
    stream, summary, tablou, technical, tsetmc, ttm, warehouse,
)

# --- خطاها، تنظیمات و مدل‌ها ------------------------------------------------
from .exceptions import (
    CodalError, CodalNetworkError, CodalNotFoundError, CodalParsingError, DataSourceError,
    ExcelParseError, NetworkError, NewerReportSkippedWarning, RateLimitError,
    SymbolNotFoundError,
)
from .http import (
    CodalHTTPClient, clear_cache, configure, fast_mode, reset_circuit_breaker,
    reset_symbol_pacing, safe_mode, symbol_pause,
)
from .cache import Cache
from .config import CodalConfig, DEFAULT_CONFIG
from .endpoints import BROWSER_HEADERS, CodalEndpoint
from .models import (
    BoardMember, Company, DataSourceResult, FinancialReport, FinancialSnapshot, Letter,
    PortfolioReport, ReportQuality, SubsidiaryCompany,
)
from .progress import ConsoleProgress, SearchProgress
from .letter_codes import LETTER_CODES, describe_letter_code
from .utils import validate_jdate

# --- کدال: جست‌وجو و اطلاعیه‌ها --------------------------------------------
from .search import get_letter, latest_letter, search_letters
from .discovery import find_annual_report, find_companies, find_interim_report, financial_years
from .datasource import fetch_report_html, get_datasource, get_datasource_result
from .sheets import SheetContent, SheetOption, list_sheets, parse_sheet_menu, read_sheet
from .frames import apply_row_code_map, cells_to_dataframe, cells_to_grid

# --- کدال: صورت‌های مالی ----------------------------------------------------
from .api import async_balance_sheet, async_income_statement, balance_sheet, income_statement
from .reports import (
    FULL_STATEMENT_SHEET_IDS, affiliated_companies, auditor_opinion_text, board_members,
    cash_flow_statement, compare_report_data, comprehensive_income_statement,
    equity_changes_statement, fetch_company_snapshot, fetch_excel_sheet,
    fetch_financial_reports, fetch_structured_sheet, financial_snapshot, fund_portfolio,
    latest_balance_sheet, latest_cash_flow, latest_income, list_affiliates,
    list_board_members, list_subsidiaries, looks_like_financial_report,
    looks_like_portfolio_report, monthly_activity, subsidiary_companies,
)

modern_income_statement = income_statement
modern_balance_sheet = balance_sheet

from .monthly import (
    find_monthly_letter, get_monthly_activity, get_monthly_materials,
    get_monthly_production_sales, latest_monthly_letter, list_monthly_letters,
)
from .funds import (
    FundStatement, find_fund_sheet, fund_cash_flow_statement, fund_income_statement,
    fund_net_assets, fund_net_assets_activity, fund_statement,
)
from .ttm import TTMIncome, compute_ttm, ttm_income
from .dividends import get_dividends
from .checks import (
    CheckResult, analyze_portfolio, analyze_set, analyze_statement, cash_flow_method,
    statement_kind,
)
from .audit import SymbolAudit, audit_symbol, audit_symbols, detect_kind, write_reports

# --- بازار (TSETMC) --------------------------------------------------------
from .tsetmc import (
    SymbolInfo, apply_capital_adjustment, apply_gap_adjustment, get_best_limits_now,
    get_client_type_history, get_client_types, get_closing_info, get_daily_list, get_dps,
    get_index_b2_history, get_index_history, get_indices_live, get_instrument_info,
    get_key_stats, get_market_overview, get_market_watch, get_market_watch_json,
    get_orderbook, get_price_history, get_share_changes, get_shareholders,
    get_trade_details, get_trade_intraday, last_trade_day, resolve_symbol, search_symbols,
)
from .intraday import get_intraday_candles, ticks_to_candles
from .stream import MarketEvent, MarketWatcher, is_market_open
from .bulk import BulkDownloadReport, download_market, download_symbols

# --- تابلوخوانی و پول هوشمند ------------------------------------------------
from .tablou import (
    buying_power, compute_money_flow_series, liquidity_score, money_flow, per_capita,
    screen_tablou, suspicious_volume, tablou_series_snapshot, tablou_snapshot,
)
from .quant import compute_money_flow, compute_movement_power, detect_swing_legs

# --- تکنیکال، بنیادی و اسکرینر ----------------------------------------------
from .technical import add_indicators as technical_add_indicators
from .technical import analyze as technical_analyze
from .technical import movement_power, support_resistance, swing_legs, trend_label
from .fundamental import (
    altman_z_score, cash_flow_ratios, dividend_yield, dupont_decomposition,
    earnings_quality, growth_rates, leverage_ratio, peer_comparison, piotroski_score,
    profitability_margins, screen_fundamental, valuation_ratios,
)
from .screening import (
    filter_buy_queue, filter_positive_tick_surge, filter_sell_queue, save_scan,
    scan_market, summarize_scan,
)
from .summary import SymbolSummary, format_summary, symbol_summary
from .compare import compare_symbols, save_comparison
from .pagecache import clear_page_cache, disable_page_cache, enable_page_cache
from .live import industry_snapshot, live_market
from .filters import FilterError, filter_market, screen
from .notify import Notifier
from .etf import get_fund_nav
from .daily import daily_report
from .codal_watch import codal_alerts
from .live import stocks_only
from .market_events import get_index_effect
from .holdings import Holdings, Trade
from .backtest import monte_carlo
from .market_events import (
    get_holder_changes, get_index_members, get_supervisor_messages, supervisor_alerts,
)
from .commodity import (
    get_commodity_trades, get_energy_offers, get_energy_trades, get_listed_instruments,
)
from .live import market_breadth, market_report, sector_names
from .options import black_scholes, implied_volatility, option_chain, parse_option_name

# --- اجرا: تعدیل، کیفیت، رویداد، بک‌تست، انبار و هشدار ----------------------
from .adjust import adjustment_factors, apply_full_adjustment
from .quality import (
    detect_trading_halts, flag_price_anomalies, freshness_report, quality_score,
    validate_history,
)
from .events import build_event_calendar, codal_events, events_between
from .backtest import (
    BacktestConfig, BacktestResult, run_backtest, signals_from_money_flow,
    signals_from_movement_power,
)
from .portfolio import PortfolioResult, run_portfolio_backtest, walk_forward
from .warehouse import DataWarehouse, warehouse_available_formats
from .alerts import (
    Alert, AlertEngine, AlertRule, queue_alerts, smart_money_alerts, volume_spike_alerts,
)
from .reporting import export_report_excel, export_report_html

# --- ابزارها ---------------------------------------------------------------
from .codal import Codal
from .health import health_check
from .automation import CodalBot, CodalRun, OperationResult, fetch_since
from .store import SQLiteStore, StoredDatasource

BRAND = "Alinvest"
DISTRIBUTION_NAME = "Alinvest-Core"

# همهٔ نام‌های عمومیِ تعریف‌شده در بالا، شامل نام حوزه‌ها.
__all__ = sorted(
    name for name in globals() if not name.startswith("_")
) + ["__version__"]
