"""بررسی سلامت زندهٔ منابع داده: ``alinvest-core doctor``.

هیچ داده‌ای تغییر نمی‌کند؛ هر بررسی مستقل است و خطای یکی بقیه را متوقف نمی‌کند.
"""
from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass
from typing import Any, Callable

from . import _version, discovery, search, tsetmc
from .stream import is_market_open

OK, WARN, FAIL = "OK", "WARN", "FAIL"
_STALE_DAYS = 10
_TOLERANCE = 0.005


@dataclass(frozen=True)
class Check:
    status: str
    name: str
    detail: str = ""


def _run(name: str, func: Callable[[], tuple[str, str]]) -> Check:
    try:
        status, detail = func()
    except Exception as exc:  # هر خطا فقط همین بررسی را ناموفق می‌کند
        return Check(FAIL, name, f"{type(exc).__name__}: {exc}")
    return Check(status, name, detail)


def _count(items: Any) -> tuple[str, str]:
    size = len(items)
    return (OK, f"{size} مورد") if size else (FAIL, "خروجی خالی است")


def _prices(symbol: str) -> tuple[str, str]:
    history = tsetmc.get_price_history(symbol, use_cache=False)
    if len(history) == 0:
        return FAIL, "سابقهٔ قیمت خالی است"
    last = history["date"].max().date()
    age = (_dt.date.today() - last).days
    status = WARN if age > _STALE_DAYS else OK
    return status, f"{len(history)} ردیف، آخرین تاریخ {last}"


def _watch() -> tuple[str, str]:
    table = tsetmc.get_market_watch_json(use_cache=False)
    if len(table) == 0:
        return FAIL, "دیده‌بان خالی است"
    traded = int((table["volume"] > 0).sum())
    if not traded and is_market_open():
        return WARN, "بازار باید باز باشد ولی هیچ نمادی معامله ندارد (یا امروز تعطیل است)"
    return OK, f"{len(table)} نماد، {traded} معامله‌شده"


def _index(name: str, code: str, live_codes: set[str]) -> tuple[str, str]:
    if code not in live_codes:
        return FAIL, f"شناسهٔ {code} در فهرست زندهٔ شاخص‌ها نیست"
    history = tsetmc.get_index_b2_history(name, include_jdate=False, use_cache=False)
    row = history.iloc[-1]
    close, high, low = row["close"], row["high"], row["low"]
    if high < close * (1 - _TOLERANCE) or low > close * (1 + _TOLERANCE):
        return WARN, f"high/low دادهٔ خام TSETMC با close ناسازگار است ({high:,.0f} / {low:,.0f} / {close:,.0f})"
    return OK, f"{len(history)} ردیف"


def run(symbol: str = "فولاد") -> list[Check]:
    """همهٔ بررسی‌ها را روی ``symbol`` اجرا می‌کند."""
    checks = [
        Check(OK, "نسخه", _version.__version__),
        _run("کدال: جست‌وجوی اطلاعیه", lambda: _count(list(
            search.search_letters(symbol, limit=1, progress=False, use_cache=False)))),
        _run("کدال: فهرست شرکت‌ها", lambda: _count(discovery.find_companies(symbol))),
        _run("کدال: سال‌های مالی", lambda: _count(discovery.financial_years(symbol))),
        _run("TSETMC: حل نماد", lambda: (OK, tsetmc.resolve_symbol(symbol, use_cache=False).inscode)),
        _run("TSETMC: سابقهٔ قیمت", lambda: _prices(symbol)),
    ]
    checks.append(_run("TSETMC: دیده‌بان زنده", _watch))
    live: set[str] = set()

    def indices() -> tuple[str, str]:
        live.update(tsetmc.get_indices_live(use_cache=False)["inscode"].astype(str))
        return _count(live)

    checks.append(_run("TSETMC: شاخص‌های زنده", indices))
    if live:
        for name, code in tsetmc.INDEX_IDS.items():
            checks.append(_run(f"شاخص: {name}", lambda n=name, c=code: _index(n, c, live)))
    return checks


def report(checks: list[Check]) -> int:
    """چاپ نتیجه؛ کد خروج ۱ فقط وقتی دست‌کم یک بررسی ناموفق باشد."""
    for check in checks:
        print(f"{check.status:<5} {check.name}: {check.detail}")
    failed = sum(c.status == FAIL for c in checks)
    warned = sum(c.status == WARN for c in checks)
    print(f"\n{len(checks)} بررسی | ناموفق: {failed} | هشدار: {warned}")
    return 1 if failed else 0


__all__ = ["Check", "run", "report"]
