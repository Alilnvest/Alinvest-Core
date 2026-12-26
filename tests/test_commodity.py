import json

import pandas as pd
import pytest
import requests

from alinvest import commodity, live, options
from alinvest.exceptions import CodalParsingError


def _reply(body):
    response = requests.Response()
    response.status_code, response.encoding = 200, "utf-8"
    response._content = json.dumps(body, ensure_ascii=False).encode()
    return response


def test_ime_payload_is_json_inside_json(monkeypatch):
    row = {key: "1" for key in commodity._IME_COLUMNS}
    row.update(date="1405/09/30", GoodsName="ورق", Price=None, TotalPrice="1,500")
    sent = {}

    def post(url, **kwargs):
        sent.update(kwargs["json"])
        return _reply({"d": json.dumps([row], ensure_ascii=False)})

    monkeypatch.setattr(commodity.requests, "post", post)
    monkeypatch.setattr(commodity.time, "sleep", lambda s: None)
    out = commodity.get_commodity_trades("1405/09/30")
    assert sent["GregorianFromDate"] == sent["GregorianToDate"] == "1405/09/30"
    assert out.loc[0, "total_value"] == 1500 and pd.isna(out.loc[0, "price"])


def test_energy_pages_and_changed_structure(monkeypatch):
    row = {key: "2,000" for key in commodity._IEE_COLUMNS}
    pages = [_reply({"results": [row], "pagedMetaData": [{"hasNext": True}]}),
             _reply({"results": [row], "pagedMetaData": [{"hasNext": False}]})]
    monkeypatch.setattr(commodity.http, "get", lambda *a, **k: pages.pop(0))
    out = commodity.get_energy_trades("1405/09/30")
    assert len(out) == 2 and out.loc[0, "volume"] == 2000
    monkeypatch.setattr(commodity.http, "get", lambda *a, **k: _reply({"results": [{"x": 1}]}))
    with pytest.raises(CodalParsingError):
        commodity.get_energy_trades("1405/09/30")


def test_reversed_range_is_rejected():
    with pytest.raises(ValueError):
        commodity.get_commodity_trades("1405/09/30", "1405/09/01")


def test_zero_or_negative_pe_means_no_pe():
    frame = pd.DataFrame([{"symbol": s, "yesterday_price": 1, "last_price": 1, "adj_close": 1,
                           "number_of_shares": 1, "order_book": [], "max_price_allowed": 2,
                           "min_price_allowed": 0, "pe": pe} for s, pe in
                          (("a", "0"), ("b", "-3"), ("c", "5"))])
    out = live.enrich_market(frame)
    assert list(out["pe"].notna()) == [False, False, True]


def test_option_spot_falls_back_to_closing_price():
    market = pd.DataFrame([
        {"symbol": "شستا", "name": "x", "last_price": 0.0, "adj_close": 1100.0,
         "yesterday_price": 1090.0},
        {"symbol": "ضستا", "name": "اختيارخ شستا-1000-1405/10/24", "last_price": 0.0},
    ])
    chain = options.option_chain("شستا", market=market, today=pd.Timestamp("2026-12-26").date())
    assert chain.loc[0, "spot"] == 1100.0 and pd.isna(chain.loc[0, "price"])
