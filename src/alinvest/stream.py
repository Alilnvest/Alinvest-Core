"""استریمر بازار: تشخیص رویدادهای لحظه‌ای از اسنپ‌شات‌های دیده‌بان بازار.

این ماژول polling ساده روی ``tsetmc.get_market_watch_json`` است (نه سوکت
زنده)؛ برای هر اسنپ‌شات جدید، وضعیت هر نماد با اسنپ‌شات قبلی مقایسه می‌شود
و رویداد ساخت‌یافته تولید می‌گردد:
``BUY_QUEUE_LOCKED`` (قفل صف خرید)، ``BUY_QUEUE_BROKEN`` (شکستن صف خرید)،
``SELL_QUEUE_LOCKED``، ``SELL_QUEUE_BROKEN`` و ``VOLUME_SPIKE`` (جهش حجم).

استفادهٔ آفلاین هم ممکن است: ``MarketWatcher().process_snapshot(df)``
را با DataFrame دلخواه صدا بزنید.
"""
from __future__ import annotations

import datetime as dt
import os
import math
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable

import pandas as pd

__all__ = [
    "MarketEvent",
    "MarketWatcher",
    "is_market_open",
    "BUY_QUEUE_LOCKED", "BUY_QUEUE_BROKEN",
    "SELL_QUEUE_LOCKED", "SELL_QUEUE_BROKEN", "VOLUME_SPIKE",
]

BUY_QUEUE_LOCKED = "BUY_QUEUE_LOCKED"
BUY_QUEUE_BROKEN = "BUY_QUEUE_BROKEN"
SELL_QUEUE_LOCKED = "SELL_QUEUE_LOCKED"
SELL_QUEUE_BROKEN = "SELL_QUEUE_BROKEN"
VOLUME_SPIKE = "VOLUME_SPIKE"


@dataclass(frozen=True, slots=True)
class MarketEvent:
    """یک رویداد بازار: نوع، نماد، زمان تشخیص و دادهٔ همراه."""

    event_type: str
    inscode: str
    symbol: str
    timestamp: dt.datetime
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class _SymbolState:
    buy_locked: bool = False
    sell_locked: bool = False
    last_volume: float | None = None
    avg_delta: float = 0.0
    delta_count: int = 0


def _f(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _queue_volumes(row: Any) -> tuple[float, float]:
    """جمع حجم صف خرید/فروش از ستون order_book (blDs) یک سطر دیده‌بان JSON."""
    book = None
    try:
        book = row.get("order_book") if hasattr(row, "get") else None
    except Exception:
        book = None
    if book is None:
        return 0.0, 0.0
    if isinstance(book, dict):
        levels: Iterable[Any] = [book]
    elif isinstance(book, str):
        return 0.0, 0.0
    else:
        try:
            levels = list(book)
        except TypeError:
            return 0.0, 0.0
    buy = sell = 0.0
    for level in levels:
        if isinstance(level, dict):
            buy += _f(level.get("qmd")) or 0.0
            sell += _f(level.get("qmo")) or 0.0
        else:
            buy += _f(getattr(level, "qmd", None)) or 0.0
            sell += _f(getattr(level, "qmo", None)) or 0.0
    return buy, sell


# سه‌شنبه ۸ دی ۱۴۰۵: پایان معاملات پیوسته از ۱۲:۳۰ به ۱۳:۰۰ می‌رود.
EXTENDED_HOURS_FROM = dt.date.fromisoformat(
    os.getenv("ALINVEST_EXTENDED_FROM") or "2026-12-29")


def is_market_open(now: dt.datetime | None = None) -> bool:
    """آیا بازار در ساعت معاملاتی است؟ شنبه تا چهارشنبه، ۹:۰۰ تا ۱۳:۰۰ تهران (پیش از ۸ دی ۱۴۰۵ تا ۱۲:۳۰).

    معاملات پیوستهٔ سهام ملاک است؛ تعطیلات رسمی و ساعت ویژهٔ برخی صندوق‌ها
    در نظر گرفته نمی‌شود.

    زمان بدون tzinfo، ساعت تهران فرض می‌شود. اگر ``zoneinfo`` در دسترس
    نباشد از آفست ثابت ‎+۰۳:۳۰ استفاده می‌شود.
    """
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo("Asia/Tehran")
    except Exception:  # pragma: no cover
        tz = dt.timezone(dt.timedelta(hours=3, minutes=30), "IRST")
    current = now or dt.datetime.now(tz)
    if current.tzinfo is None:
        current = current.replace(tzinfo=tz)
    current = current.astimezone(tz)
    if current.weekday() not in {5, 6, 0, 1, 2}:  # شنبه=۵ ... چهارشنبه=۲
        return False
    close = dt.time(13, 0) if current.date() >= EXTENDED_HOURS_FROM else dt.time(12, 30)
    return dt.time(9, 0) <= current.time() <= close


class MarketWatcher:
    """رصد اسنپ‌شات‌های بازار و صدور رویداد هنگام تغییر وضعیت نمادها.

    Args:
        on_event: کال‌بک اختیاری که برای هر رویداد صدا زده می‌شود.
        spike_multiplier: جهش حجم وقتی رخ می‌دهد که افزایش حجم این اسنپ‌شات
            نسبت به میانگین افزایش‌های قبلی حداقل این ضریب باشد (و حداقل
            ۳ مشاهدهٔ قبلی وجود داشته باشد).
        only_market_open: اگر True باشد، ``watch()`` خارج از ساعت بازار
            اسنپ‌شات نمی‌گیرد.
    """

    def __init__(self, on_event: Callable[[MarketEvent], None] | None = None, *,
                 spike_multiplier: float = 3.0, only_market_open: bool = False) -> None:
        self._on_event = on_event
        self.spike_multiplier = float(spike_multiplier)
        self.only_market_open = bool(only_market_open)
        self._state: dict[str, _SymbolState] = {}

    def on_event(self, callback: Callable[[MarketEvent], None]) -> Callable[[MarketEvent], None]:
        """ثبت کال‌بک رویداد (برای استفاده به‌صورت دکوراتور هم ممکن است)."""
        self._on_event = callback
        return callback

    def reset(self) -> None:
        """پاک‌کردن وضعیت همهٔ نمادها (شروع تازه)."""
        self._state.clear()

    def _emit(self, events: list[MarketEvent]) -> list[MarketEvent]:
        if self._on_event is not None:
            for event in events:
                self._on_event(event)
        return events

    def process_snapshot(self, snapshot: pd.DataFrame,
                         now: dt.datetime | None = None) -> list[MarketEvent]:
        """یک اسنپ‌شات دیده‌بان JSON را پردازش و رویدادهای جدید را برمی‌گرداند."""
        if snapshot is None or snapshot.empty:
            return []
        stamp = now or dt.datetime.now(dt.timezone.utc)
        events: list[MarketEvent] = []
        for _, row in snapshot.iterrows():
            inscode = str(row.get("inscode", "") or "")
            symbol = str(row.get("symbol", "") or "")
            close = _f(row.get("last_price"))
            adj_close = _f(row.get("adj_close"))
            tmax = _f(row.get("max_price_allowed"))
            tmin = _f(row.get("min_price_allowed"))
            volume = _f(row.get("volume"))
            buy_vol, sell_vol = _queue_volumes(row)
            state = self._state.setdefault(inscode, _SymbolState())

            buy_now = bool(tmax and close is not None and close >= tmax and buy_vol > 0)
            sell_now = bool(tmin and close is not None and close <= tmin and sell_vol > 0)
            payload: dict[str, Any] = {
                "close": close, "adj_close": adj_close, "tmax": tmax, "tmin": tmin,
                "buy_queue_volume": buy_vol, "sell_queue_volume": sell_vol,
                "volume": volume,
            }
            if buy_now and not state.buy_locked:
                events.append(MarketEvent(BUY_QUEUE_LOCKED, inscode, symbol, stamp, dict(payload)))
            elif state.buy_locked and not buy_now:
                events.append(MarketEvent(BUY_QUEUE_BROKEN, inscode, symbol, stamp, dict(payload)))
            if sell_now and not state.sell_locked:
                events.append(MarketEvent(SELL_QUEUE_LOCKED, inscode, symbol, stamp, dict(payload)))
            elif state.sell_locked and not sell_now:
                events.append(MarketEvent(SELL_QUEUE_BROKEN, inscode, symbol, stamp, dict(payload)))
            state.buy_locked = buy_now
            state.sell_locked = sell_now

            if volume is not None and state.last_volume is not None:
                delta = volume - state.last_volume
                if delta > 0:
                    if state.delta_count >= 3 and state.avg_delta > 0:
                        if delta >= state.avg_delta * self.spike_multiplier:
                            spike_payload = dict(payload)
                            spike_payload.update({"delta": delta, "avg_delta": state.avg_delta})
                            events.append(MarketEvent(VOLUME_SPIKE, inscode, symbol, stamp, spike_payload))
                    state.avg_delta = (state.avg_delta * state.delta_count + delta) / (state.delta_count + 1)
                    state.delta_count += 1
            if volume is not None:
                state.last_volume = volume
        return self._emit(events)

    def watch(self, *, interval_seconds: float = 30.0, max_snapshots: int | None = None,
              use_cache: bool = False) -> list[MarketEvent]:
        """حلقهٔ polling روی دیده‌بان بازار؛ همهٔ رویدادها را برمی‌گرداند.

        برای اجرای بی‌نهایت ``max_snapshots=None`` بگذارید و با Ctrl+C متوقف
        کنید؛ خطای یک اسنپ‌شات (قطعی شبکه) حلقه را نمی‌شکند.
        """
        import time

        from . import tsetmc as _tsetmc

        all_events: list[MarketEvent] = []
        taken = 0
        while max_snapshots is None or taken < max_snapshots:
            if self.only_market_open and not is_market_open():
                time.sleep(min(float(interval_seconds), 60.0))
                continue
            try:
                snapshot = _tsetmc.get_market_watch_json(use_cache=use_cache)
                all_events.extend(self.process_snapshot(snapshot))
            except Exception:
                pass  # قطع موقت شبکه نباید رصد را بکشد
            taken += 1
            if max_snapshots is None or taken < max_snapshots:
                time.sleep(max(0.0, float(interval_seconds)))
        return all_events
