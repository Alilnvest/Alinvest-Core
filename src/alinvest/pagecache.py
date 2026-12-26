"""کش ماندگار صفحه‌های گزارش کدال (اختیاری، پیش‌فرض خاموش).

اصلاحیهٔ هر اطلاعیه شمارهٔ و نشانی تازه دارد، پس صفحهٔ منتشرشده دوباره دانلود
نمی‌شود. فقط صفحهٔ سالم گزارش ذخیره می‌شود؛ صفحهٔ خطا یا مسدودی هرگز.
خرابی کش هیچ‌وقت دریافت داده را متوقف نمی‌کند.
"""
from __future__ import annotations

import os
import sqlite3
import zlib
from contextlib import closing
from pathlib import Path
from urllib.parse import urlencode

import requests

_DEFAULT = Path.home() / ".alinvest" / "codal_pages.db"
_MARKERS = ("var datasource", "ddlTable")
_path: Path | None = Path(os.environ["CODAL_PAGE_CACHE"]) if os.getenv("CODAL_PAGE_CACHE") else None


def _connect() -> sqlite3.Connection:
    assert _path is not None
    _path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(_path, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS pages (key TEXT PRIMARY KEY, body BLOB NOT NULL)")
    return db


def enable_page_cache(path: str | os.PathLike | None = None) -> Path:
    """کش را روشن می‌کند و مسیر فایل آن را برمی‌گرداند."""
    global _path
    _path = Path(path) if path else _DEFAULT
    return _path


def disable_page_cache() -> None:
    global _path
    _path = None


def clear_page_cache() -> None:
    """همهٔ صفحه‌های ذخیره‌شده را پاک می‌کند."""
    if _path is not None and _path.exists():
        with closing(_connect()) as db, db:
            db.execute("DELETE FROM pages")


def _key(url: str, params: dict | None) -> str:
    return url + "?" + urlencode(sorted((params or {}).items()), doseq=True)


def load(url: str, params: dict | None) -> requests.Response | None:
    if _path is None:
        return None
    try:
        with closing(_connect()) as db:
            row = db.execute("SELECT body FROM pages WHERE key = ?", (_key(url, params),)).fetchone()
        if row is None:
            return None
        response = requests.Response()
        response.status_code, response.encoding, response.url = 200, "utf-8", _key(url, params)
        response._content = zlib.decompress(row[0])
        return response
    except (sqlite3.Error, OSError, zlib.error):
        return None


def save(url: str, params: dict | None, response: object) -> None:
    if _path is None or getattr(response, "status_code", None) != 200:
        return
    text = getattr(response, "text", "")
    if not any(marker in text for marker in _MARKERS):
        return
    try:
        with closing(_connect()) as db, db:
            db.execute("INSERT OR REPLACE INTO pages VALUES (?, ?)",
                       (_key(url, params), zlib.compress(text.encode("utf-8"))))
    except (sqlite3.Error, OSError):
        pass


__all__ = ["enable_page_cache", "disable_page_cache", "clear_page_cache"]
