import pytest
import requests

from alinvest import http
from alinvest.exceptions import NetworkError


def _prepare(monkeypatch, outcomes):
    calls = []

    def get(*args, **kwargs):
        calls.append(1)
        outcome = outcomes[min(len(calls), len(outcomes)) - 1]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    for name in ("MIN_DELAY", "MAX_DELAY", "CIRCUIT_COOLDOWN_SECONDS"):
        monkeypatch.setattr(http, name, 0.0)
    monkeypatch.setattr(http, "MAX_RETRIES", 1)
    monkeypatch.setattr(http, "CONNECT_RETRIES", 2)
    monkeypatch.setattr(http.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(http._session, "get", get)
    return calls


def test_connection_is_tried_again(monkeypatch):
    ok = requests.Response()
    ok.status_code, ok._content = 200, b"[]"
    calls = _prepare(monkeypatch, [requests.exceptions.ConnectTimeout("x"), ok])
    assert http.get("https://example.invalid/a", use_cache=False) is ok and len(calls) == 2


def test_gives_up_after_the_limit(monkeypatch):
    calls = _prepare(monkeypatch, [requests.exceptions.ConnectTimeout("x")])
    with pytest.raises(NetworkError):
        http.get("https://example.invalid/b", use_cache=False)
    assert len(calls) == 3


def test_slow_reply_is_not_repeated_at_a_single_timeout(monkeypatch):
    calls = _prepare(monkeypatch, [requests.exceptions.ReadTimeout("x")])
    monkeypatch.setattr(http, "TIMEOUT", 20.0)
    with pytest.raises(NetworkError):
        http.get("https://example.invalid/c", use_cache=False)
    assert len(calls) == 1


@pytest.mark.parametrize("error", [requests.exceptions.ConnectTimeout, requests.exceptions.ReadTimeout])
def test_timeout_starts_at_120_then_180(monkeypatch, error):
    used = []
    _prepare(monkeypatch, [])
    monkeypatch.setattr(http, "TIMEOUT", 180.0)
    monkeypatch.setattr(http, "CONNECT_RETRIES", 2)

    def get(url, timeout, **kwargs):
        used.append(timeout)
        raise error("x")

    monkeypatch.setattr(http._session, "get", get)
    with pytest.raises(NetworkError):
        http.get("https://example.invalid/ladder", use_cache=False)
    connect = error is requests.exceptions.ConnectTimeout
    assert used == ([120, 180, 180] if connect else [120, 180])


def test_dns_failure_is_tried_again(monkeypatch):
    calls = _prepare(monkeypatch, [requests.exceptions.ConnectionError("name resolution")])
    with pytest.raises(NetworkError):
        http.get("https://example.invalid/dns", use_cache=False)
    assert len(calls) == 3
