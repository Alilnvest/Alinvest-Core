import inspect
import json

import pandas as pd
import pytest
import requests

from alinvest import etf, filters, live, notify, screening
from alinvest.exceptions import NetworkError


def _watch():
    base = {"yesterday_price": 100, "number_of_shares": 10, "value": 5, "volume": 1,
            "sector_code": "27", "pe": 5}
    buy = [{"n": 1, "pmd": 105, "qmd": 1000, "zmd": 3, "pmo": 0, "qmo": 0, "zmo": 0}]
    sell = [{"n": 1, "pmd": 0, "qmd": 0, "zmd": 0, "pmo": 95, "qmo": 200, "zmo": 2}]
    return pd.DataFrame([
        {**base, "symbol": "الف", "last_price": 105, "adj_close": 104, "max_price_allowed": 105,
         "min_price_allowed": 95, "order_book": buy},
        {**base, "symbol": "ب", "last_price": 95, "adj_close": 96, "max_price_allowed": 105,
         "min_price_allowed": 95, "order_book": sell, "pe": None},
    ])


def _strict(monkeypatch, module, name, result):
    signature = inspect.signature(getattr(module, name))

    def fake(*args, **kwargs):
        signature.bind(*args, **kwargs)
        return result()

    monkeypatch.setattr(module, name, fake)


def test_queue_uses_volume_not_order_count():
    out = live.enrich_market(_watch())
    assert list(out["queue_value"]) == [105_000, 19_000]
    assert screening._queue_volume_series(_watch(), "buy").iloc[0] == 1000


def test_filter_language():
    market = live.enrich_market(_watch())
    assert list(filters.filter_market(market, "pe < 8 and صف_خرید")["symbol"]) == ["الف"]
    assert list(filters.filter_market(market, "not صف_خرید")["symbol"]) == ["ب"]
    assert list(filters.filter_market(market, "ارزش_صف > 0.1 * میلیون")["symbol"]) == ["الف"]
    assert list(filters.filter_market(market, "not pe > 8")["symbol"]) == ["الف"]


@pytest.mark.parametrize("bad", [
    "__import__('os')", "pe.real > 1", "pe[0] > 1", "unknown > 1", "pe", "pe > 1 and pe",
    "pe ** 99 > 1", "'a' == 'a'", "", "(lambda: 1)() > 0",
])
def test_filter_rejects_anything_else(bad):
    with pytest.raises(filters.FilterError):
        filters.filter_market(live.enrich_market(_watch()), bad)


def test_client_filters_need_a_watchlist():
    with pytest.raises(filters.FilterError):
        filters.screen("قدرت_خریدار > 2")


def test_buyer_power_per_symbol(monkeypatch):
    clients = pd.DataFrame([{"individual_buy_volume": 300, "individual_buy_count": 1,
                             "individual_sell_volume": 100, "individual_sell_count": 1}])
    _strict(monkeypatch, live.tsetmc, "get_market_watch_json", _watch)
    _strict(monkeypatch, live.tsetmc, "get_client_types", lambda: clients)
    out = filters.screen("قدرت_خریدار > 2 and ورود_پول > 0", symbols=["الف"])
    assert list(out["buyer_power"]) == [3.0]


def test_industry_snapshot():
    row = live.industry_snapshot(live.enrich_market(_watch())).loc["27"]
    assert (row["advancers"], row["decliners"], row["buy_queues"], row["median_pe"]) == (1, 1, 1, 5)


def _reply(body):
    response = requests.Response()
    response.status_code, response._content = 200, json.dumps(body).encode()
    return response


def test_long_message_is_split_and_sent_to_bale(monkeypatch):
    sent = []
    monkeypatch.setattr(notify.requests, "post",
                        lambda url, **k: sent.append((url, k["json"]["text"])) or _reply({"ok": True}))
    assert notify.Notifier("SECRET", 1, pause=0).send("x" * 9000) == 3
    assert sent[0][0].startswith("https://tapi.bale.ai/botSECRET/")
    assert "".join(text for _, text in sent) == "x" * 9000


def test_token_never_appears_in_errors(monkeypatch):
    def down(url, **kwargs):
        raise requests.ConnectionError(url)

    monkeypatch.setattr(notify.requests, "post", down)
    bot = notify.Notifier("SECRET", 1, service="telegram")
    with pytest.raises(NetworkError) as info:
        bot.send("hi")
    assert "SECRET" not in str(info.value) + repr(bot) and info.value.__cause__ is None


def test_fund_bubble(monkeypatch):
    _strict(monkeypatch, etf.tsetmc, "resolve_symbol", lambda: type("I", (), {"inscode": "1"})())
    _strict(monkeypatch, etf.tsetmc, "_get_json",
            lambda: {"etf": {"pRedTran": 1000, "pSubTran": 1010, "deven": 20261226}})
    _strict(monkeypatch, etf.tsetmc, "get_closing_info", lambda: {"close": 1100})
    assert etf.get_fund_nav("x")["bubble_pct"] == 10.0
