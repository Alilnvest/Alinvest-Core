import datetime as dt

import pandas as pd
import pytest

from alinvest import live, options, tsetmc


def test_recorded_watch_payload_has_yesterday_price_and_sector():
    frame = tsetmc._parse_market_watch_json({"marketwatch": [
        {"insCode": "1", "lva": "الف", "py": 1000.0, "pDrCotVal": 0.0, "pClosing": 0.0,
         "csv": "27 ", "cGrValCot": "N1", "ztd": 5.0, "qTotCap": 0.0, "blDs": []}]})
    assert frame.loc[0, "yesterday_price"] == 1000 and frame.loc[0, "sector_code"] == "27"
    out = live.enrich_market(frame)
    assert pd.isna(out.loc[0, "change_pct"]) and live.market_breadth(out)["traded"] == 0
    assert "بازار بسته" in live.market_report(out)


@pytest.mark.parametrize("name", [
    "اختيارخ شستا-1000-1405/10/24", "اختیارخ شستا-1000-14051024", "اختيارخ شستا-1000-05/10/24",
])
def test_option_name_formats(name):
    spec = options.parse_option_name(name)
    assert (spec["type"], spec["underlying"], spec["strike"], spec["expiry_jalali"]) == (
        "call", "شستا", 1000.0, "1405/10/24")


@pytest.mark.parametrize("name", ["فولاد مباركه", "اختيارخ شستا-1000", "اختيارخ شستا-0-1405/10/24",
                                  "اختيارخ شستا-1000-1405/13/01", None])
def test_unreadable_option_name_is_not_guessed(name):
    assert options.parse_option_name(name) is None


def test_black_scholes_known_value_and_parity():
    call = options.black_scholes(100, 100, 1, 0.05, 0.2)
    put = options.black_scholes(100, 100, 1, 0.05, 0.2, "put")
    assert call["price"] == pytest.approx(10.4506, abs=1e-3)
    assert call["price"] - put["price"] == pytest.approx(100 - 100 * 2.718281828 ** -0.05, abs=1e-6)
    assert options.implied_volatility(call["price"], 100, 100, 1, 0.05) == pytest.approx(0.2, abs=1e-4)
    assert options.implied_volatility(0.01, 200, 100, 1, 0.05) is None


def test_option_chain():
    market = pd.DataFrame([
        {"symbol": "شستا", "name": "سرمایه گذاری", "last_price": 1100.0, "volume": 1, "value": 1},
        {"symbol": "ضستا", "name": "اختيارخ شستا-1000-1405/10/24", "last_price": 150.0,
         "volume": 1, "value": 1},
        {"symbol": "طستا", "name": "اختيارف شستا-1000-1405/10/24", "last_price": 0.0,
         "volume": 0, "value": 0},
    ])
    chain = options.option_chain("شستا", market=market, today=dt.date(2026, 12, 26)).set_index("symbol")
    call = chain.loc["ضستا"]
    assert (call["breakeven"], call["time_value"]) == (1150.0, 50.0)
    assert call["iv"] > 0 and 0 < call["delta"] < 1
    assert pd.isna(chain.loc["طستا", "iv"])
