"""هشدارهای شرطی روی اسنپ‌شات بازار و رویدادهای استریمر.

یک لایهٔ نازک روی ``stream.MarketWatcher`` و دیده‌بان بازار: قواعدی مثل
«ورود پول هوشمند»، «شکستن صف خرید» یا «جهش حجم» را تعریف می‌کنید و هر
اسنپ‌شات تازه ارزیابی می‌شود. خروجی هر هشدار یک ``Alert`` ساخت‌یافته است
که هم قابل چاپ است و هم قابل ارسال به هر کانال دلخواه (لاگ، فایل، بات…).
ارسال شبکه‌ای در خود کتابخانه انجام نمی‌شود.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Any, Callable

import pandas as pd

__all__ = ["Alert", "AlertRule", "AlertEngine", "queue_alerts",
           "smart_money_alerts", "volume_spike_alerts"]

AlertCallback = Callable[["Alert"], None]


@dataclass
class Alert:
    """یک هشدار فعال‌شده: قاعده، نماد، زمان و جزئیات."""

    rule: str
    inscode: str
    symbol: str
    message: str
    timestamp: dt.datetime = field(default_factory=lambda: dt.datetime.now(dt.timezone.utc))
    data: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"[{self.rule}] {self.symbol}: {self.message}"


@dataclass
class AlertRule:
    """قاعدهٔ هشدار روی اسنپ‌شات دیده‌بان.

    ``condition`` یک تابع روی ردیف (Series) نماد است که True/False برمی‌گرداند.
    اگر ``once`` فعال باشد، هر نماد برای این قاعده حداکثر یک‌بار هشدار می‌دهد.
    """

    name: str
    condition: Callable[[pd.Series], bool]
    message: Callable[[pd.Series], str] | str = ""
    once: bool = False


def _queue_volume(row: pd.Series, side: str) -> float:
    from .stream import _queue_volumes
    buy, sell = _queue_volumes(row)
    return buy if side == "buy" else sell


def queue_alerts(*, on_lock: bool = True, on_break: bool = True) -> list[AlertRule]:
    """قواعد آمادهٔ صف: قفل و شکستن صف خریدوفروش بر اساس سقف/کف مجاز و حجم صف."""
    rules: list[AlertRule] = []

    def buy_locked(row: pd.Series) -> bool:
        tmax = pd.to_numeric(pd.Series([row.get("max_price_allowed")]), errors="coerce").iloc[0]
        close = pd.to_numeric(pd.Series([row.get("last_price")]), errors="coerce").iloc[0]
        return bool(pd.notna(tmax) and pd.notna(close) and tmax > 0 and close >= tmax and _queue_volume(row, "buy") > 0)

    def sell_locked(row: pd.Series) -> bool:
        tmin = pd.to_numeric(pd.Series([row.get("min_price_allowed")]), errors="coerce").iloc[0]
        close = pd.to_numeric(pd.Series([row.get("last_price")]), errors="coerce").iloc[0]
        return bool(pd.notna(tmin) and pd.notna(close) and tmin > 0 and close <= tmin and _queue_volume(row, "sell") > 0)

    if on_lock:
        rules.append(AlertRule("BUY_QUEUE_LOCKED", buy_locked,
                               lambda r: f"صف خرید قفل شد (حجم صف {_queue_volume(r, 'buy'):,.0f})", once=True))
        rules.append(AlertRule("SELL_QUEUE_LOCKED", sell_locked,
                               lambda r: f"صف فروش قفل شد (حجم صف {_queue_volume(r, 'sell'):,.0f})", once=True))
    if on_break:
        # شکستن صف یعنی نماد قبلاً قفل بوده و الان نیست؛ AlertEngine با
        # حافظهٔ وضعیت داخلی این را مدیریت می‌کند (نگاه کنید به evaluate).
        rules.append(AlertRule("BUY_QUEUE_BROKEN", lambda r: False, "", once=False))
        rules.append(AlertRule("SELL_QUEUE_BROKEN", lambda r: False, "", once=False))
    return rules


def smart_money_alerts(*, min_buyer_power: float = 1.5) -> list[AlertRule]:
    """قواعد آمادهٔ پول هوشمند روی ستون‌های خروجی money_flow در اسنپ‌شات."""
    def entry(row: pd.Series) -> bool:
        power = pd.to_numeric(pd.Series([row.get("buyer_power_ratio")]), errors="coerce").iloc[0]
        flag = row.get("smart_money_entry")
        return bool(flag is True or (isinstance(flag, str) and flag.lower() == "true")
                    or (pd.notna(power) and power >= float(min_buyer_power)))

    return [AlertRule("SMART_MONEY_ENTRY", entry,
                      lambda r: f"ورود پول هوشمند (قدرت خریدار {r.get('buyer_power_ratio')})")]


def volume_spike_alerts(*, min_ratio: float = 2.0) -> list[AlertRule]:
    """قاعدهٔ جهش حجم: حجم امروز حداقل ``min_ratio`` برابر میانگین ۲۰روزهٔ ستون avg_volume."""
    def spike(row: pd.Series) -> bool:
        vol = pd.to_numeric(pd.Series([row.get("volume")]), errors="coerce").iloc[0]
        avg = pd.to_numeric(pd.Series([row.get("avg_volume")]), errors="coerce").iloc[0]
        return bool(pd.notna(vol) and pd.notna(avg) and avg > 0 and vol >= float(min_ratio) * avg)

    return [AlertRule("VOLUME_SPIKE", spike,
                      lambda r: f"جهش حجم (نسبت به میانگین {r.get('vol_ratio')})")]


class AlertEngine:
    """ارزیاب قواعد هشدار روی اسنپ‌شات‌های دیده‌بان بازار.

    وضعیت قفل صف هر نماد را نگه می‌دارد تا رویداد «شکستن صف» هم صادر شود:
    وقتی نمادی که قبلاً قفل بوده دیگر قفل نباشد، قاعدهٔ ``*_QUEUE_BROKEN``
    (اگر در قواعد باشد) فعال می‌شود.
    """

    def __init__(self, rules: list[AlertRule] | None = None,
                 on_alert: AlertCallback | None = None) -> None:
        self.rules: list[AlertRule] = list(rules or [])
        self._on_alert = on_alert
        self._fired: set[tuple[str, str]] = set()
        self._buy_locked: dict[str, bool] = {}
        self._sell_locked: dict[str, bool] = {}

    def add_rule(self, rule: AlertRule) -> AlertRule:
        self.rules.append(rule)
        return rule

    def on_alert(self, callback: AlertCallback) -> AlertCallback:
        self._on_alert = callback
        return callback

    def reset(self) -> None:
        self._fired.clear()
        self._buy_locked.clear()
        self._sell_locked.clear()

    def evaluate(self, snapshot: pd.DataFrame, now: dt.datetime | None = None) -> list[Alert]:
        """ارزیابی همهٔ قواعد روی یک اسنپ‌شات؛ هشدارهای تازه برمی‌گردند."""
        if snapshot is None or snapshot.empty:
            return []
        stamp = now or dt.datetime.now(dt.timezone.utc)
        alerts: list[Alert] = []
        broken_rules = {r.name: r for r in self.rules if r.name.endswith("_QUEUE_BROKEN")}
        for _, row in snapshot.iterrows():
            inscode = str(row.get("inscode", "") or "")
            symbol = str(row.get("symbol", "") or "")
            for rule in self.rules:
                if rule.name.endswith("_QUEUE_BROKEN"):
                    continue  # با منطق وضعیت مدیریت می‌شود
                try:
                    fired = bool(rule.condition(row))
                except Exception:
                    fired = False
                if fired:
                    key = (rule.name, inscode)
                    if rule.once and key in self._fired:
                        continue
                    self._fired.add(key)
                    message = rule.message(row) if callable(rule.message) else str(rule.message)
                    alert = Alert(rule.name, inscode, symbol, message or rule.name, stamp,
                                  data={str(k): row.get(k) for k in snapshot.columns if k != "order_book"})
                    alerts.append(alert)
                    if self._on_alert is not None:
                        self._on_alert(alert)
            # وضعیت قفل صف برای تشخیص شکستن
            tmax = pd.to_numeric(pd.Series([row.get("max_price_allowed")]), errors="coerce").iloc[0]
            tmin = pd.to_numeric(pd.Series([row.get("min_price_allowed")]), errors="coerce").iloc[0]
            close = pd.to_numeric(pd.Series([row.get("last_price")]), errors="coerce").iloc[0]
            buy_now = bool(pd.notna(tmax) and pd.notna(close) and tmax > 0 and close >= tmax and _queue_volume(row, "buy") > 0)
            sell_now = bool(pd.notna(tmin) and pd.notna(close) and tmin > 0 and close <= tmin and _queue_volume(row, "sell") > 0)
            if self._buy_locked.get(inscode) and not buy_now and "BUY_QUEUE_BROKEN" in broken_rules:
                alerts.append(Alert("BUY_QUEUE_BROKEN", inscode, symbol,
                                    "صف خرید شکسته شد", stamp, data={"close": close}))
                if self._on_alert is not None:
                    self._on_alert(alerts[-1])
            if self._sell_locked.get(inscode) and not sell_now and "SELL_QUEUE_BROKEN" in broken_rules:
                alerts.append(Alert("SELL_QUEUE_BROKEN", inscode, symbol,
                                    "صف فروش شکسته شد", stamp, data={"close": close}))
                if self._on_alert is not None:
                    self._on_alert(alerts[-1])
            self._buy_locked[inscode] = buy_now
            self._sell_locked[inscode] = sell_now
        return alerts
