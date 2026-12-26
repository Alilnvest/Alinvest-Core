import pandas as pd
import pytest

from alinvest import codal_watch, live, options
from alinvest.exceptions import NetworkError


def _row(symbol, kind, value, last, group="27"):
    return {"symbol": symbol, "paper_type": kind, "value": value, "volume": value,
            "yesterday_price": 100, "last_price": last, "adj_close": last, "number_of_shares": 1,
            "order_book": [], "max_price_allowed": 105, "min_price_allowed": 95, "pe": 5,
            "sector_code": group}


def test_breadth_counts_traded_stocks_only():
    market = live.enrich_market(pd.DataFrame([
        _row("سهم", 300, 10, 104), _row("راکد", 300, 0, 100), _row("صندوق", 305, 50, 90)]))
    assert pd.isna(market.loc[1, "change_pct"])
    stats = live.market_breadth(market)
    assert (stats["traded"], stats["advancers"], stats["decliners"]) == (1, 1, 0)
    assert (stats["value"], stats["total_value"]) == (10, 60)
    assert live.industry_snapshot(market).loc["27", "median_change_pct"] == pytest.approx(4)


def test_untraded_option_has_no_price():
    market = pd.DataFrame([
        {"symbol": "شستا", "name": "x", "last_price": 100.0, "volume": 5},
        {"symbol": "ضستا", "name": "اختيارخ شستا-50-1405/10/24", "last_price": 1.0, "volume": 0}])
    chain = options.option_chain("شستا", market=market, today=pd.Timestamp("2026-12-26").date())
    assert pd.isna(chain.loc[0, "price"]) and pd.isna(chain.loc[0, "iv"])


def _letter(number):
    return type("L", (), {"tracing_no": number, "symbol": "فولاد", "title": f"t{number}",
                          "publish_date_time": "1405/10/05", "url": "/Reports/x"})()


def test_codal_alerts_only_new_letters(monkeypatch, tmp_path):
    letters = [_letter(1)]
    monkeypatch.setattr(codal_watch, "search_letters", lambda *a, **k: iter(list(letters)))
    state = tmp_path / "s.json"
    assert codal_watch.codal_alerts(state, ["فولاد"]) == []
    letters.insert(0, _letter(2))
    assert codal_watch.codal_alerts(state, ["فولاد"]) == [
        "فولاد: t2\n1405/10/05\nhttps://www.codal.ir/Reports/x"]
    assert codal_watch.codal_alerts(state, ["فولاد"]) == []


def test_codal_alerts_keeps_state_when_offline(monkeypatch, tmp_path):
    def down(*args, **kwargs):
        raise NetworkError("down")

    monkeypatch.setattr(codal_watch, "search_letters", down)
    with pytest.raises(NetworkError):
        codal_watch.codal_alerts(tmp_path / "s.json", ["فولاد"])
    assert not (tmp_path / "s.json").exists()
