"""بک‌تست سبک و بدون look-ahead برای سیگنال‌های روزانه.

قواعد اجرا (محافظه‌کارانه و صریح):
- سیگنال در پایان روز ``t`` ساخته می‌شود و معامله در **بازشدن روز بعد**
  انجام می‌شود؛ هیچ اطلاعاتی از آینده وارد تصمیم نمی‌شود.
- هزینهٔ معامله (کارمزد + مالیات) درصدی روی ارزش معامله اعمال می‌شود.
- اگر روز اجرا حجم صفر/قیمت ناموجود داشته باشد معامله انجام نمی‌شود و در
  گزارش با دلیل ثبت می‌شود (توقف نماد).
- خروجی: جدول معاملات، منحنی ارزش پرتفوی و آمار عملکرد (بازده کل،
  بازده سالانه‌شده، نوسان، نسبت شارپ، حداکثر افت و تعداد معامله).

این موتور عمداً ساده است: یک نماد، موقعیت خرید/فروش کامل (all-in/all-out)،
بدون اهرم. برای استراتژی‌های چندنمادی، سیگنال هر نماد را جدا بک‌تست کنید.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

__all__ = ["BacktestConfig", "BacktestResult", "run_backtest", "monte_carlo", "signals_from_money_flow",
           "signals_from_movement_power"]


@dataclass(frozen=True)
class BacktestConfig:
    """تنظیمات بک‌تست."""

    initial_capital: float = 100_000_000.0
    fee_pct: float = 0.0035  # ۰٫۳۵٪ کارمزد+مالیات تقریبی هر طرف
    allow_short: bool = False
    slippage_pct: float = 0.0  # لغزش قیمت هر طرف، کسری (۰٫۰۰۵ = نیم درصد)

    def __post_init__(self) -> None:
        if not 0 <= self.slippage_pct < 1:
            raise ValueError("slippage_pct باید بین صفر و یک باشد")


@dataclass
class BacktestResult:
    """نتیجهٔ بک‌تست: معاملات، منحنی ارزش و آمار عملکرد."""

    trades: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(
        columns=["date", "action", "price", "shares", "value", "fee", "reason"]))
    equity_curve: pd.DataFrame = field(default_factory=lambda: pd.DataFrame(
        columns=["date", "equity", "position"]))
    stats: dict[str, Any] = field(default_factory=dict)
    config: BacktestConfig = field(default_factory=BacktestConfig)


def _performance_stats(equity: pd.Series, trades: pd.DataFrame, initial: float) -> dict[str, Any]:
    if equity is None or len(equity) < 2 or initial <= 0:
        return {"total_return_pct": None, "n_trades": int(len(trades))}
    final = float(equity.iloc[-1])
    total_return = (final / initial - 1.0) * 100.0
    rets = equity.pct_change().dropna()
    trading_days = max(1, len(equity) - 1)
    years = trading_days / 252.0
    ann_return = ((final / initial) ** (1.0 / years) - 1.0) * 100.0 if final > 0 else None
    vol = float(rets.std() * (252 ** 0.5) * 100.0) if len(rets) > 1 else None
    sharpe = None
    if vol and vol > 0 and ann_return is not None:
        sharpe = round(float(ann_return) / vol, 3)
    running_max = equity.cummax()
    drawdown = (equity / running_max - 1.0) * 100.0
    return {
        "initial_capital": float(initial),
        "final_equity": final,
        "total_return_pct": round(float(total_return), 2),
        "annualized_return_pct": None if ann_return is None else round(float(ann_return), 2),
        "annualized_volatility_pct": None if vol is None else round(vol, 2),
        "sharpe_ratio": sharpe,
        "max_drawdown_pct": round(float(drawdown.min()), 2) if len(drawdown) else None,
        "n_trades": int(len(trades)),
        "n_days": int(len(equity)),
    }


def run_backtest(df: pd.DataFrame, signals: pd.Series | pd.DataFrame,
                 *, config: BacktestConfig | None = None,
                 price_col: str = "open") -> BacktestResult:
    """اجرای بک‌تست روی دادهٔ روزانهٔ یک نماد.

    ``signals`` یا سری با مقادیر ۱ (خرید/نگهداری)، ‎-۱ (فروش/خروج) و ۰
    (بدون تغییر) است، یا DataFrame با ستون ``signal``. سیگنال روز t در
    بازشدن روز t+1 اجرا می‌شود (بدون look-ahead). ستون قیمت اجرا
    ``price_col`` است (پیش‌فرض open)؛ ستون ``volume`` برای تشخیص توقف
    در صورت وجود استفاده می‌شود.
    """
    cfg = config or BacktestConfig()
    if df is None or df.empty:
        return BacktestResult(config=cfg, stats={"total_return_pct": None, "n_trades": 0})
    work = df.copy()
    if "date" in work.columns:
        work = work.sort_values("date", kind="mergesort").reset_index(drop=True)
    if price_col not in work.columns:
        raise KeyError(f"ستون قیمت اجرا «{price_col}» در داده نیست")
    if isinstance(signals, pd.DataFrame):
        if "signal" not in signals.columns:
            raise KeyError("DataFrame سیگنال باید ستون signal داشته باشد")
        sig = pd.to_numeric(signals["signal"], errors="coerce").fillna(0)
    else:
        sig = pd.to_numeric(signals, errors="coerce").fillna(0)
    if len(sig) != len(work):
        # هم‌ترازی بر مبنای ایندکس مشترک؛ سیگنال کوتاه‌تر با صفر پر می‌شود
        sig = sig.reindex(range(len(work))).fillna(0) if sig.index.equals(work.index) or len(sig) < len(work) else sig.reset_index(drop=True)
        if len(sig) != len(work):
            raise ValueError("طول سیگنال با داده برابر نیست")

    prices = pd.to_numeric(work[price_col], errors="coerce")
    volumes = pd.to_numeric(work["volume"], errors="coerce") if "volume" in work.columns else pd.Series([pd.NA] * len(work))
    dates = work["date"] if "date" in work.columns else pd.Series(range(len(work)))

    cash = float(cfg.initial_capital)
    shares = 0.0
    in_position = False
    last_price = 0.0
    trades: list[dict[str, Any]] = []
    equity_rows: list[dict[str, Any]] = []

    for i in range(len(work)):
        price = prices.iloc[i]
        vol = volumes.iloc[i]
        tradable = pd.notna(price) and float(price) > 0 and not (pd.notna(vol) and float(vol) == 0)
        # اجرای سیگنال روز قبل در بازشدن امروز
        if i > 0:
            prev_signal = float(sig.iloc[i - 1])
            if tradable and prev_signal > 0 and not in_position:
                usable = cash / (1.0 + cfg.fee_pct)
                price = float(price) * (1.0 + cfg.slippage_pct)
                bought = usable / float(price)
                fee = cash - bought * float(price)
                shares = bought
                cash = 0.0
                in_position = True
                trades.append({"date": dates.iloc[i], "action": "BUY", "price": float(price),
                               "shares": bought, "value": bought * float(price),
                               "fee": fee, "reason": "signal"})
                price = prices.iloc[i]  # ارزش‌گذاری با قیمت بازار
            elif tradable and prev_signal < 0 and in_position:
                price = float(price) * (1.0 - cfg.slippage_pct)
                value = shares * float(price)
                fee = value * cfg.fee_pct
                cash = value - fee
                trades.append({"date": dates.iloc[i], "action": "SELL", "price": float(price),
                               "shares": shares, "value": value, "fee": fee, "reason": "signal"})
                shares = 0.0
                in_position = False
                price = prices.iloc[i]  # ارزش‌گذاری با قیمت بازار
            elif not tradable and prev_signal != 0:
                trades.append({"date": dates.iloc[i], "action": "SKIP", "price": None,
                               "shares": 0.0, "value": 0.0, "fee": 0.0,
                               "reason": "halt_or_no_price"})
        # روز بدون قیمت با آخرین قیمت معتبر ارزش‌گذاری می‌شود، نه صفر.
        if pd.notna(price) and float(price) > 0:
            last_price = float(price)
        mark = last_price
        equity_rows.append({"date": dates.iloc[i], "equity": cash + shares * mark,
                            "position": shares})

    equity_curve = pd.DataFrame(equity_rows, columns=["date", "equity", "position"])
    trades_df = pd.DataFrame(trades, columns=["date", "action", "price", "shares", "value", "fee", "reason"])
    stats = _performance_stats(equity_curve["equity"], trades_df[trades_df["action"] != "SKIP"], cfg.initial_capital)
    return BacktestResult(trades=trades_df, equity_curve=equity_curve, stats=stats, config=cfg)


def signals_from_money_flow(flow: pd.DataFrame) -> pd.Series:
    """سیگنال خرید از پرچم ورود پول هوشمند و فروش از پرچم خروج (خروجی money_flow)."""
    if flow is None or flow.empty:
        return pd.Series(dtype="float64")
    out = pd.Series(0, index=flow.index, dtype="int8")
    if "smart_money_entry" in flow.columns:
        out.loc[flow["smart_money_entry"].fillna(False).astype(bool)] = 1
    if "smart_money_exit" in flow.columns:
        out.loc[flow["smart_money_exit"].fillna(False).astype(bool)] = -1
    return out


def signals_from_movement_power(scored: pd.DataFrame, *, buy_threshold: float = 30.0,
                                sell_threshold: float = -30.0) -> pd.Series:
    """سیگنال از امتیاز قدرت حرکت: خرید بالای آستانه، فروش زیر آستانهٔ منفی."""
    if scored is None or scored.empty or "movement_power_score" not in scored.columns:
        return pd.Series(dtype="float64")
    score = pd.to_numeric(scored["movement_power_score"], errors="coerce")
    out = pd.Series(0, index=scored.index, dtype="int8")
    out.loc[score >= float(buy_threshold)] = 1
    out.loc[score <= float(sell_threshold)] = -1
    return out


def monte_carlo(result: BacktestResult, *, runs: int = 1000,
                seed: int | None = None) -> dict[str, float]:
    """بازنمونه‌گیری معاملات بسته‌شده: دامنهٔ بازده و بیشترین افت محتمل.

    فرض می‌کند معاملات از هم مستقلند؛ پیش‌بینی آینده نیست. دست‌کم ۵ معاملهٔ
    کامل لازم است. افت فقط در پایان هر معامله سنجیده می‌شود.
    """
    returns, paid = [], None
    for row in result.trades.to_dict("records"):
        if row["action"] == "BUY":
            paid = row["value"] + row["fee"]
        elif row["action"] == "SELL" and paid:
            returns.append((row["value"] - row["fee"]) / paid - 1.0)
            paid = None
    if len(returns) < 5:
        raise ValueError(f"برای مونت‌کارلو دست‌کم ۵ معاملهٔ کامل لازم است (موجود: {len(returns)})")
    if runs < 1:
        raise ValueError("runs باید مثبت باشد")
    random = np.random.default_rng(seed)
    paths = np.cumprod(1.0 + random.choice(np.array(returns), size=(runs, len(returns))), axis=1)
    paths = np.hstack([np.ones((runs, 1)), paths])
    final = (paths[:, -1] - 1.0) * 100.0
    drawdown = (paths / np.maximum.accumulate(paths, axis=1) - 1.0).min(axis=1) * 100.0
    out = {"trades": len(returns), "runs": runs,
           "loss_probability_pct": round(float((final < 0).mean() * 100), 1),
           "max_drawdown_pct_p5": round(float(np.percentile(drawdown, 5)), 2)}
    for percent in (5, 50, 95):
        out[f"return_pct_p{percent}"] = round(float(np.percentile(final, percent)), 2)
    return out
