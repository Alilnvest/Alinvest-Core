import datetime as dt

import pandas as pd

from alinvest import daily


def test_daily_report_covers_watchlist_and_todays_halts(monkeypatch):
    market = pd.DataFrame([{"symbol": "فولاد", "last_price": 6150.0, "change_pct": 4.95,
                            "buy_queue": True, "sell_queue": False}])
    messages = pd.DataFrame([
        {"datetime": pd.Timestamp("2026-12-26 10:00"), "kind": "halt", "title": "توقف الف"},
        {"datetime": pd.Timestamp("2026-12-21 10:00"), "kind": "halt", "title": "توقف قدیمی"}])
    monkeypatch.setattr(daily.live, "live_market", lambda **k: market)
    monkeypatch.setattr(daily.live, "market_report", lambda m: "بازار")
    monkeypatch.setattr(daily.market_events, "get_supervisor_messages", lambda **k: messages)
    text = daily.daily_report(["فولاد", "نیست"], today=dt.date(2026, 12, 26))
    assert "6,150 (+4.95٪) | صف خرید" in text and "نیست: پیدا نشد" in text
    assert text.count("توقف الف") == 1 and "قدیمی" not in text


def test_one_source_down_still_reports(monkeypatch):
    def down(**kwargs):
        raise OSError("down")

    monkeypatch.setattr(daily.live, "live_market", down)
    monkeypatch.setattr(daily.market_events, "get_supervisor_messages", down)
    assert daily.daily_report().count("⚠") == 2
