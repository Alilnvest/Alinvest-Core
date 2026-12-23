"""بک‌تست پرتفوی چندنمادی و walk-forward — روی همان قواعد تک‌نمادی ۲.۲.

قواعد اجرا بدون تغییرند: سیگنال پایان روز t، اجرا در بازشدن t+1، کارمزد
درصدی، و رد معامله در روز توقف/نبود قیمت. در حالت پرتفوی، هر نماد سهمی
مساوی از سرمایه می‌گیرد (وزن برابر بین نمادهای دارای سیگنال خرید در هر
روز) و منحنی ارزش کل پرتفوی برگردانده می‌شود.

Walk-forward: بازهٔ داده به پنجره‌های متوالی تقسیم می‌شود؛ در هر پنجره
استراتژی روی بخش آموزش ارزیابی و نتیجهٔ بخش آزمون ثبت می‌شود تا
پایداری سیگنال خارج از نمونه دیده شود. این ماژول پارامتر بهینه‌سازی
نمی‌کند؛ فقط اجرای صادقانه و گزارش پنجره‌ها را می‌دهد.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import pandas as pd

from .backtest import BacktestConfig, _performance_stats

__all__ = ["PortfolioResult", "run_portfolio_backtest", "walk_forward"]


@dataclass
class PortfolioResult:
    """نتیجهٔ بک‌تست پرتفوی: منحنی ارزش کل، معاملات هر نماد و آمار."""

    equity_curve: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(columns=["date", "equity"]))
    trades: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(
        columns=["date", "symbol", "action", "price", "shares", "value", "fee", "reason"]))
    stats: dict[str, Any] = field(default_factory=dict)
    config: BacktestConfig = field(default_factory=BacktestConfig)


def _normalize_frame(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    if "date" in work.columns:
        work["date"] = pd.to_datetime(work["date"], errors="coerce")
        work = work.dropna(subset=["date"]).sort_values("date", kind="mergesort").reset_index(drop=True)
    return work


def run_portfolio_backtest(prices: dict[str, pd.DataFrame],
                           signals: dict[str, pd.Series | pd.DataFrame],
                           *, config: BacktestConfig | None = None,
                           price_col: str = "open") -> PortfolioResult:
    """بک‌تست پرتفوی با وزن برابر بین نمادهای سیگنال‌خرید هر روز.

    ``prices`` و ``signals`` دیکشنری نماد → داده/سیگنال‌اند (همان قالب
    تک‌نمادی ۲.۲). سرمایه در هر روز بین نمادهایی که سیگنال خرید فعال
    دارند به‌تساوی تقسیم می‌شود؛ نماد با سیگنال فروش از پرتفوی خارج و
    نقد می‌شود. قیمت‌گذاری روزانه با آخرین قیمت پایانی هر نماد انجام
    می‌شود و نماد توقف‌شده با آخرین قیمت معلوم ارزش‌گذاری می‌شود.
    """
    cfg = config or BacktestConfig()
    if not prices:
        return PortfolioResult(config=cfg, stats={"total_return_pct": None, "n_trades": 0})

    prepared: dict[str, pd.DataFrame] = {}
    sig_map: dict[str, pd.Series] = {}
    all_dates: set[Any] = set()
    for symbol, frame in prices.items():
        work = _normalize_frame(frame)
        if work.empty or price_col not in work.columns:
            continue
        prepared[symbol] = work
        raw = signals.get(symbol)
        if raw is None:
            sig = pd.Series(0, index=range(len(work)))
        elif isinstance(raw, pd.DataFrame):
            sig = pd.to_numeric(raw["signal"], errors="coerce").fillna(0).reset_index(drop=True) if "signal" in raw.columns else pd.Series(0, index=range(len(work)))
        else:
            sig = pd.to_numeric(raw, errors="coerce").fillna(0).reset_index(drop=True)
        if len(sig) != len(work):
            sig = sig.reindex(range(len(work))).fillna(0)
        sig_map[symbol] = sig
        if "date" in work.columns:
            all_dates.update(work["date"].tolist())
    if not prepared:
        return PortfolioResult(config=cfg, stats={"total_return_pct": None, "n_trades": 0})

    dates_sorted = sorted(all_dates) if all_dates else []
    date_index = {d: i for i, d in enumerate(dates_sorted)}

    # برای هر نماد: قیمت اجرا و قیمت ارزش‌گذاری به‌ازای تاریخ سراسری
    exec_price: dict[str, dict[Any, float | None]] = {}
    mark_price: dict[str, dict[Any, float | None]] = {}
    tradable: dict[str, dict[Any, bool]] = {}
    for symbol, work in prices.items():
        if symbol not in prepared:
            continue
        frame = prepared[symbol]
        exec_price[symbol] = {}
        mark_price[symbol] = {}
        tradable[symbol] = {}
        vol = pd.to_numeric(frame["volume"], errors="coerce") if "volume" in frame.columns else pd.Series([pd.NA] * len(frame))
        px = pd.to_numeric(frame[price_col], errors="coerce")
        close_col = "close" if "close" in frame.columns else price_col
        closes = pd.to_numeric(frame[close_col], errors="coerce")
        for i in range(len(frame)):
            d = frame["date"].iloc[i] if "date" in frame.columns else i
            p = px.iloc[i]
            exec_price[symbol][d] = float(p) if pd.notna(p) and float(p) > 0 else None
            c = closes.iloc[i]
            mark_price[symbol][d] = float(c) if pd.notna(c) and float(c) > 0 else None
            v = vol.iloc[i]
            tradable[symbol][d] = bool(pd.notna(p) and float(p) > 0 and not (pd.notna(v) and float(v) == 0))

    cash = float(cfg.initial_capital)
    positions: dict[str, float] = {}
    last_mark: dict[str, float] = {}
    trades: list[dict[str, Any]] = []
    equity_rows: list[dict[str, Any]] = []

    for pos, current in enumerate(dates_sorted):
        # ۱) اجرای سیگنال‌های دیروز در بازشدن امروز
        if pos > 0:
            prev = dates_sorted[pos - 1]
            # نمادهایی که سیگنال فروش دارند نقد می‌شوند
            for symbol in list(positions):
                idx = _symbol_row_index(prepared[symbol], prev, date_index)
                signal = float(sig_map[symbol].iloc[idx]) if idx is not None and idx < len(sig_map[symbol]) else 0.0
                if signal < 0:
                    price = exec_price.get(symbol, {}).get(current)
                    if price and tradable.get(symbol, {}).get(current, False):
                        shares = positions.pop(symbol)
                        value = shares * price
                        fee = value * cfg.fee_pct
                        cash += value - fee
                        trades.append({"date": current, "symbol": symbol, "action": "SELL",
                                       "price": price, "shares": shares, "value": value,
                                       "fee": fee, "reason": "signal"})
                    else:
                        trades.append({"date": current, "symbol": symbol, "action": "SKIP",
                                       "price": None, "shares": 0.0, "value": 0.0,
                                       "fee": 0.0, "reason": "halt_or_no_price"})
            # نمادهای خرید جدید با وزن برابر بین خریداران فعال
            buyers = []
            for symbol in prepared:
                if symbol in positions:
                    continue
                idx = _symbol_row_index(prepared[symbol], prev, date_index)
                signal = float(sig_map[symbol].iloc[idx]) if idx is not None and idx < len(sig_map[symbol]) else 0.0
                if signal > 0:
                    buyers.append(symbol)
            if buyers and cash > 0:
                allocation = cash / len(buyers)
                for symbol in buyers:
                    price = exec_price.get(symbol, {}).get(current)
                    if price and tradable.get(symbol, {}).get(current, False):
                        usable = allocation / (1.0 + cfg.fee_pct)
                        bought = usable / price
                        fee = allocation - bought * price
                        positions[symbol] = bought
                        cash -= allocation
                        trades.append({"date": current, "symbol": symbol, "action": "BUY",
                                       "price": price, "shares": bought, "value": bought * price,
                                       "fee": fee, "reason": "signal"})
                    else:
                        trades.append({"date": current, "symbol": symbol, "action": "SKIP",
                                       "price": None, "shares": 0.0, "value": 0.0,
                                       "fee": 0.0, "reason": "halt_or_no_price"})
        # ۲) ارزش‌گذاری پایان روز
        equity = cash
        for symbol, shares in positions.items():
            mark = mark_price.get(symbol, {}).get(current) or last_mark.get(symbol)
            if mark:
                last_mark[symbol] = mark
                equity += shares * mark
        equity_rows.append({"date": current, "equity": equity})

    equity_curve = pd.DataFrame(equity_rows, columns=["date", "equity"])
    trades_df = pd.DataFrame(trades, columns=["date", "symbol", "action", "price", "shares", "value", "fee", "reason"])
    real_trades = trades_df[trades_df["action"] != "SKIP"] if not trades_df.empty else trades_df
    stats = _performance_stats(equity_curve["equity"], real_trades, cfg.initial_capital) if not equity_curve.empty else {"total_return_pct": None, "n_trades": 0}
    stats["n_symbols"] = len(prepared)
    return PortfolioResult(equity_curve=equity_curve, trades=trades_df, stats=stats, config=cfg)


def _symbol_row_index(frame: pd.DataFrame, date_value: Any, _global_index: dict[Any, int]) -> int | None:
    if "date" not in frame.columns:
        return None
    matches = frame.index[frame["date"] == date_value]
    if len(matches) == 0:
        # آخرین ردیف قبل از تاریخ (برای روزهای تعطیل نماد)
        before = frame["date"] <= date_value
        if before.any():
            return int(frame.index[before][-1]) if isinstance(frame.index[before][-1], int) else int(before[before].index[-1])
        return None
    pos = int(matches[0])
    return pos if isinstance(pos, int) else list(frame.index).index(matches[0])


def walk_forward(df: pd.DataFrame, signal_fn: Callable[[pd.DataFrame], pd.Series],
                 *, train_days: int = 250, test_days: int = 60,
                 config: BacktestConfig | None = None) -> pd.DataFrame:
    """ارزیابی walk-forward: پنجره‌های متوالی آموزش/آزمون روی یک نماد.

    در هر پنجره ``signal_fn`` با داده تا پایان همان پنجره فراخوانی و فقط
    سیگنال بخش آزمون با ``run_backtest`` اجرا می‌شود؛ خودِ ``signal_fn``
    نباید داخل پنجره از روزهای بعدی استفاده کند. خروجی هر پنجره: بازه آزمون، بازده، شارپ، حداکثر افت و
    تعداد معامله.
    """
    from .backtest import run_backtest

    columns = ["window", "test_start", "test_end", "total_return_pct",
               "sharpe_ratio", "max_drawdown_pct", "n_trades"]
    if df is None or df.empty or train_days <= 0 or test_days <= 0:
        return pd.DataFrame(columns=columns)
    work = _normalize_frame(df)
    rows: list[dict[str, Any]] = []
    start = int(train_days)
    window = 0
    while start < len(work):
        end = min(len(work), start + int(test_days))
        test = work.iloc[start:end].reset_index(drop=True)
        if test.empty:
            break
        # سیگنال فقط با داده تا پایان همین پنجره ساخته می‌شود (نه داده‌های آینده).
        all_signals = signal_fn(work.iloc[:end].reset_index(drop=True))
        if isinstance(all_signals, pd.DataFrame):
            all_signals = all_signals["signal"]
        test_signals = pd.Series(all_signals).iloc[start:end].reset_index(drop=True)
        stats = run_backtest(test, test_signals, config=config).stats
        date_col = work["date"] if "date" in work.columns else pd.Series(range(len(work)))
        rows.append({
            "window": window + 1,
            "test_start": date_col.iloc[start],
            "test_end": date_col.iloc[end - 1],
            "total_return_pct": stats.get("total_return_pct"),
            "sharpe_ratio": stats.get("sharpe_ratio"),
            "max_drawdown_pct": stats.get("max_drawdown_pct"),
            "n_trades": stats.get("n_trades"),
        })
        window += 1
        start += int(test_days)
    return pd.DataFrame(rows, columns=columns)
