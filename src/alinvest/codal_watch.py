"""رصد اطلاعیه‌های تازهٔ کدال برای یک دیده‌بان."""
from __future__ import annotations

import json
import os
from collections.abc import Iterable
from pathlib import Path

from .search import search_letters
from .utils import normalize_fa

_BASE = "https://www.codal.ir"


def _text(letter) -> str:
    lines = [f"{letter.symbol}: {str(letter.title).strip()}", str(letter.publish_date_time or "")]
    url = str(letter.url or "")
    if url:
        lines.append(url if url.startswith("http") else _BASE + url)
    return "\n".join(line for line in lines if line)


def codal_alerts(state_file: str | Path, symbols: Iterable[str], *, limit: int = 20,
                 title_contains: str | None = None) -> list[str]:
    """اطلاعیه‌های تازه نسبت به ``state_file`` به‌صورت متن آمادهٔ ارسال.

    اولین بررسی هر نماد فقط وضعیت را ثبت می‌کند. خطای یک نماد وضعیت همان نماد
    را تغییر نمی‌دهد و بقیه بررسی می‌شوند؛ اگر همه ناموفق باشند خطا داده می‌شود.
    """
    names = list(dict.fromkeys(s.strip() for s in symbols if s and s.strip()))
    if not names:
        raise ValueError("دست‌کم یک نماد لازم است")
    path = Path(state_file)
    state: dict[str, list[int]] = (json.loads(path.read_text(encoding="utf-8"))
                                   if path.exists() else {})
    messages: list[str] = []
    errors: list[Exception] = []
    for name in names:
        try:
            letters = list(search_letters(name, limit=limit, title_contains=title_contains,
                                          progress=False, use_cache=False))
        except Exception as exc:
            errors.append(exc)
            continue
        key = normalize_fa(name)
        if key in state:
            seen = set(state[key])
            messages += [_text(x) for x in reversed(letters) if x.tracing_no not in seen]
        state[key] = sorted(set(state.get(key, [])) | {x.tracing_no for x in letters})[-500:]
    if len(errors) == len(names):
        raise errors[0]
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    os.replace(temporary, path)
    return messages


__all__ = ["codal_alerts"]
