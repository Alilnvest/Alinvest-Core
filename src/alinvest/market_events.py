"""پیام‌های ناظر بازار، اعضای شاخص‌ها و تغییرات سهامداران عمده (TSETMC)."""
from __future__ import annotations

import datetime as dt
import json
import os
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import pandas as pd

from . import tsetmc
from .exceptions import CodalParsingError
from .utils import normalize_fa

_BASE = "https://cdn.tsetmc.com/api/"
_KINDS = (  # ترتیب مهم است
    ("cancelled", ("تایید قرار نگرف", "عدم تایید", "ابطال")),
    ("reopen", ("بازگشایی",)),
    ("halt", ("توقف", "متوقف", "تعلیق")),
)
_KIND_LABELS = {"cancelled": "ابطال معاملات", "reopen": "بازگشایی", "halt": "توقف",
                "notice": "اطلاعیه"}


def _fetch(path: str, key: str, *, cache_ttl: float, use_cache: bool) -> tuple[list, dict]:
    payload = tsetmc._get_json(_BASE + path, cache_ttl=cache_ttl, use_cache=use_cache)
    if not isinstance(payload, dict) or not isinstance(payload.get(key), list):
        raise CodalParsingError(f"ساختار پاسخ TSETMC تغییر کرده (فیلد {key})", url=_BASE + path)
    return payload[key], payload


def _date(value: Any) -> dt.date | None:
    try:
        return dt.datetime.strptime(str(int(value)), "%Y%m%d").date()
    except (TypeError, ValueError):
        return None


def _datetime(day: Any, clock: Any) -> pd.Timestamp:
    date = _date(day)
    if date is None:
        return pd.NaT
    text = f"{int(clock or 0):06d}"
    try:
        return pd.Timestamp(dt.datetime.combine(
            date, dt.time(int(text[:2]), int(text[2:4]), int(text[4:]))))
    except ValueError:
        return pd.Timestamp(date)


def message_kind(title: str, description: str = "") -> str:
    """``cancelled``، ``reopen``، ``halt`` یا ``notice`` از متن پیام."""
    for part in (title, description):
        text = normalize_text(part)
        for kind, words in _KINDS:
            if any(word in text for word in words):
                return kind
    return "notice"


def normalize_text(text: str) -> str:
    return str(text).replace("ي", "ی").replace("ك", "ک").replace("أ", "ا")


def get_supervisor_messages(symbol: str | None = None, *, flow: int = 1, top: int = 100,
                            use_cache: bool = True) -> pd.DataFrame:
    """پیام‌های ناظر بازار (``flow``: ۱ بورس، ۲ فرابورس) یا یک نماد؛ جدیدترین اول."""
    if symbol:
        inscode = tsetmc.resolve_symbol(symbol, use_cache=use_cache).inscode
        path = f"Msg/GetMsgByInsCode/{inscode}"
    else:
        path = f"Msg/GetMsgByFlow/{int(flow)}/{int(top)}"
    rows, _ = _fetch(path, "msg", cache_ttl=60, use_cache=use_cache)
    out = pd.DataFrame(
        [{"id": r.get("tseMsgIdn"), "datetime": _datetime(r.get("dEven"), r.get("hEven")),
          "title": str(r.get("tseTitle") or "").strip(),
          "description": str(r.get("tseDesc") or "").strip()} for r in rows],
        columns=["id", "datetime", "title", "description"])
    out["kind"] = [message_kind(t, d) for t, d in zip(out["title"], out["description"])]
    return out.sort_values(["datetime", "id"], ascending=False).reset_index(drop=True)


def supervisor_alerts(state_file: str | Path, *, symbols: Iterable[str] | None = None,
                      flow: int = 1, kinds: Iterable[str] | None = None) -> list[str]:
    """فقط پیام‌های تازه نسبت به ``state_file`` به‌صورت متن آمادهٔ ارسال.

    اجرای اول فقط وضعیت را ثبت می‌کند تا پیام‌های قدیمی ارسال نشوند. اگر خطای
    شبکه رخ دهد وضعیت تغییر نمی‌کند.
    """
    path = Path(state_file)
    tables = ([get_supervisor_messages(s, use_cache=False) for s in symbols] if symbols
              else [get_supervisor_messages(flow=flow, use_cache=False)])
    records = [r for table in tables for r in table.to_dict("records")]
    first_run = not path.exists()
    seen = set() if first_run else set(json.loads(path.read_text(encoding="utf-8")))
    wanted = set(kinds) if kinds else None
    fresh = {r["id"]: r for r in records if r["id"] not in seen}
    seen.update(fresh)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(sorted(seen)), encoding="utf-8")
    os.replace(temporary, path)
    if first_run:
        return []
    ordered = sorted(fresh.values(), key=lambda r: (r["datetime"], r["id"]))
    return [f"[{_KIND_LABELS[r['kind']]}] {r['title']}\n{r['description']}"
            for r in ordered if wanted is None or r["kind"] in wanted]


def get_index_members(index: str = "شاخص کل", *, use_cache: bool = True) -> pd.DataFrame:
    """نمادهای عضو یک شاخص (نام شاخص از ``tsetmc.INDEX_IDS`` یا کد عددی آن)."""
    code = tsetmc.INDEX_IDS.get(index, index)
    if not str(code).isdigit():
        raise ValueError(f"شاخص ناشناخته: {index}؛ گزینه‌ها: {', '.join(tsetmc.INDEX_IDS)}")
    rows, _ = _fetch(f"ClosingPrice/GetIndexCompany/{code}", "indexCompany",
                     cache_ttl=300, use_cache=use_cache)
    records = []
    for row in rows:
        instrument = row.get("instrument") or {}
        base = row.get("priceYesterday") or None
        last = row.get("pDrCotVal") or None
        closing = row.get("pClosing") or None
        records.append({
            "symbol": instrument.get("lVal18AFC"), "name": instrument.get("lVal30"),
            "inscode": str(row.get("insCode") or instrument.get("insCode")),
            "yesterday_price": base, "last_price": last, "adj_close": closing,
            "close_change_pct": (closing / base - 1) * 100 if closing and base else None,
        })
    return pd.DataFrame(records)


def get_index_effect(*, flow: int = 1, top: int = 10, use_cache: bool = True) -> pd.DataFrame:
    """نمادهای اثرگذار بر شاخص کل (``flow``: ۱ بورس، ۲ فرابورس)، بزرگ‌ترین قدر مطلق اول.

    ``effect`` به واحد شاخص است؛ منفی یعنی شاخص را پایین کشیده است.
    """
    rows, _ = _fetch(f"Index/GetInstEffect/0/{int(flow)}/{int(top)}", "instEffect",
                     cache_ttl=60, use_cache=use_cache)
    records = []
    for row in rows:
        instrument = row.get("instrument") or {}
        records.append({
            "symbol": instrument.get("lVal18AFC"), "name": instrument.get("lVal30"),
            "inscode": str(row.get("insCode")), "adj_close": row.get("pClosing"),
            "effect": row.get("instEffectValue"),
        })
    out = pd.DataFrame(records, columns=["symbol", "name", "inscode", "adj_close", "effect"])
    out["effect"] = pd.to_numeric(out["effect"], errors="coerce")
    return out.sort_values("effect", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)


def get_holder_changes(symbol: str | None = None, *, use_cache: bool = True) -> pd.DataFrame:
    """تغییر سهام سهامداران عمده در پنج روز معاملاتی اخیر.

    ``change`` تفاوت آخرین روز با اولین روز است و ``last_day_change`` با روز
    قبل. نام ابزار، نام کامل TSETMC است.
    """
    rows, payload = _fetch("Shareholder/GetShareHolderChanges/false", "shareHoldersChanges",
                           cache_ttl=300, use_cache=use_cache)
    dates = [_date(d) for d in payload.get("dates") or []]
    fields = ("firstDay", "secondDay", "thirdDay", "fourthDay", "fifthDay")
    if len(dates) != len(fields) or None in dates or dates != sorted(dates):
        raise CodalParsingError("تاریخ‌های پاسخ تغییرات سهامداران معتبر نیست", url=_BASE)
    inscode = tsetmc.resolve_symbol(symbol, use_cache=use_cache).inscode if symbol else None
    records = []
    for holder in rows:
        for item in holder.get("insList") or []:
            if inscode and str(item.get("insCode")) != str(inscode):
                continue
            values = [item.get(f) for f in fields]
            if any(v is None for v in values):
                continue
            first, previous, last = values[0], values[-2], values[-1]
            records.append({
                "holder": str(holder.get("name") or "").strip(),
                "instrument": str(item.get("name") or "").strip(),
                "inscode": str(item.get("insCode")), "from_date": dates[0], "to_date": dates[-1],
                "first_shares": first, "last_shares": last, "change": last - first,
                "last_day_change": last - previous,
                "change_pct": (last / first - 1) * 100 if first else None,
            })
    out = pd.DataFrame(records, columns=[
        "holder", "instrument", "inscode", "from_date", "to_date", "first_shares",
        "last_shares", "change", "last_day_change", "change_pct"])
    return out.sort_values("change", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)


__all__ = ["get_supervisor_messages", "supervisor_alerts", "message_kind", "get_index_members",
           "get_index_effect",
           "get_holder_changes"]
