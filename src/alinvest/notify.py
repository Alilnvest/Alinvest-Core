"""ارسال پیام و هشدار به بله و تلگرام (Bot API)."""
from __future__ import annotations

import time
from collections.abc import Iterable
from typing import Any

import requests

from .exceptions import NetworkError

_BASES = {"bale": "https://tapi.bale.ai", "telegram": "https://api.telegram.org"}
_MAX_LENGTH = 4000


class Notifier:
    """فرستندهٔ پیام. توکن هرگز در خطا یا ``repr`` نمایش داده نمی‌شود.

    ``base_url`` برای واسطهٔ خودتان و ``proxies`` برای پروکسی (تلگرام) است.
    """

    def __init__(self, token: str, chat_id: int | str, *, service: str = "bale",
                 base_url: str | None = None, proxies: dict[str, str] | None = None,
                 timeout: float = 30.0, pause: float = 1.0) -> None:
        if service not in _BASES:
            raise ValueError("service باید bale یا telegram باشد")
        if not token or chat_id in (None, ""):
            raise ValueError("token و chat_id لازم‌اند")
        self._token = token
        self.chat_id, self.service = chat_id, service
        self._base = (base_url or _BASES[service]).rstrip("/")
        self._proxies, self._timeout, self.pause = proxies, timeout, pause

    def __repr__(self) -> str:
        return f"Notifier(service={self.service!r}, chat_id={self.chat_id!r})"

    def _post(self, text: str) -> None:
        url = f"{self._base}/bot{self._token}/sendMessage"
        try:
            response = requests.post(url, json={"chat_id": self.chat_id, "text": text},
                                     proxies=self._proxies, timeout=self._timeout)
            body: Any = response.json()
        except (requests.RequestException, ValueError) as exc:
            # متن استثنای requests نشانی همراه توکن را دارد؛ فقط نوع آن گزارش می‌شود.
            raise NetworkError(f"ارسال به {self.service} ناموفق بود ({type(exc).__name__})") from None
        if not body.get("ok"):
            detail = str(body.get("description", response.status_code)).replace(self._token, "***")
            raise NetworkError(f"{self.service} پیام را نپذیرفت: {detail}")

    def send(self, text: str) -> int:
        """متن بلند چند تکه می‌شود؛ تعداد پیام‌های فرستاده‌شده برمی‌گردد."""
        parts, current = [], ""
        for line in str(text).splitlines(keepends=True):
            while len(line) > _MAX_LENGTH:
                line, rest = line[:_MAX_LENGTH], line[_MAX_LENGTH:]
                parts, current = parts + ([current] if current else []) + [line], ""
                line = rest
            if len(current) + len(line) > _MAX_LENGTH:
                parts.append(current)
                current = ""
            current += line
        parts.append(current)
        parts = [p for p in parts if p.strip()]
        for number, part in enumerate(parts):
            if number:
                time.sleep(self.pause)
            self._post(part)
        return len(parts)

    def send_alerts(self, alerts: Iterable[Any]) -> int:
        """خروجی ``AlertEngine.evaluate`` را در کمترین تعداد پیام می‌فرستد."""
        text = "\n".join(str(alert) for alert in alerts)
        return self.send(text) if text else 0


__all__ = ["Notifier"]
