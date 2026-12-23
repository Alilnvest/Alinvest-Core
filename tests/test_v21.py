"""تست‌های آفلاین نسخه ۲.۱ — نمونه‌ها از پاسخ واقعی پروب آنلاین ۲۰۲۶-۱۲-۲۳."""
from __future__ import annotations

import datetime as dt

import pandas as pd
import pytest

from alinvest_codal import tsetmc as ts
from alinvest_codal.exceptions import CodalNotFoundError


# --------------------------------------------------------------------------- #
# نمونه‌های واقعی پروب                                                        #
# --------------------------------------------------------------------------- #
CLIENT_HISTORY_SAMPLE = {
    "clientType": [
        {"recDate": 20261221, "insCode": "46348559193224090",
         "buy_I_Volume": 1327442535.0, "buy_N_Volume": 1179836604.0,
         "buy_I_Value": 7792807886250.0, "buy_N_Value": 6912130265690.0,
         "buy_N_Count": 69, "sell_I_Volume": 1502543666.0, "buy_I_Count": 11384.0,
         "sell_N_Volume": 1004735473.0, "sell_I_Value": 8811546678100.0,
         "sell_N_Value": 5893391473840.0, "sell_N_Count": 85, "sell_I_Count": 4590},
        {"recDate": 20081126, "insCode": "46348559193224090",
         "buy_I_Volume": 106338.0, "buy_N_Volume": 20010.0,
         "buy_I_Value": 248937258.0, "buy_N_Value": 46844120.0,
         "buy_N_Count": 2, "sell_I_Volume": 126338.0, "buy_I_Count": 14.0,
         "sell_N_Volume": 10.0, "sell_I_Value": 295757258.0, "sell_N_Value": 24120.0,
         "sell_N_Count": 1, "sell_I_Count": 4},
    ]
}

SHARE_CHANGE_SAMPLE = {
    "instrumentShareChange": [
        {"idn": 0, "insCode": "46348559193224090", "dEven": 20260330,
         "numberOfShareNew": 1935000000000.0, "numberOfShareOld": 1500000000000.0,
         "lVal30": None, "lVal18AFC": None},
        {"idn": 0, "insCode": "46348559193224090", "dEven": 20110214,
         "numberOfShareNew": 25800000000.0, "numberOfShareOld": 15800000000.0,
         "lVal30": None, "lVal18AFC": None},
    ]
}

DAILY_LIST_SAMPLE = {
    "closingPriceDaily": [
        {"priceChange": 0.0, "priceMin": 0.0, "priceMax": 0.0, "priceYesterday": 5860.0,
         "priceFirst": 0.0, "last": False, "id": 0, "insCode": "46348559193224090",
         "dEven": 20261222, "hEven": 71032, "pClosing": 5860.0, "iClose": False,
         "yClose": True, "pDrCotVal": 5950.0, "zTotTran": 0.0, "qTotTran5J": 0.0, "qTotCap": 0.0},
        {"priceChange": 10.0, "priceMin": 5800.0, "priceMax": 6000.0, "priceYesterday": 5860.0,
         "priceFirst": 5900.0, "last": False, "id": 0, "insCode": "46348559193224090",
         "dEven": 20261221, "hEven": 120000, "pClosing": 5860.0, "iClose": False,
         "yClose": True, "pDrCotVal": 5950.0, "zTotTran": 36930.0, "qTotTran5J": 2507279139.0,
         "qTotCap": 14704938151940.0},
        {"priceChange": 0.0, "priceMin": 1900.0, "priceMax": 1938.0, "priceYesterday": 1900.0,
         "priceFirst": 1900.0, "last": False, "id": 0, "insCode": "46348559193224090",
         "dEven": 20070311, "hEven": 120000, "pClosing": 1900.0, "iClose": False,
         "yClose": True, "pDrCotVal": 1900.0, "zTotTran": 7736.0, "qTotTran5J": 468077431.0,
         "qTotCap": 889437216900.0},
    ]
}

BEST_LIMITS_NOW_SAMPLE = {
    "bestLimits": [
        {"number": 1, "qTitMeDem": 1000, "zOrdMeDem": 1, "pMeDem": 5880.0,
         "pMeOf": 5970.0, "zOrdMeOf": 1, "qTitMeOf": 2000, "title": None, "insCode": None},
        {"number": 5, "qTitMeDem": 19559, "zOrdMeDem": 3, "pMeDem": 5820.0,
         "pMeOf": 6040.0, "zOrdMeOf": 1, "qTitMeOf": 200000, "title": None, "insCode": None},
    ]
}

INDICES_LIVE_SAMPLE = {
    "indexB1": [
        {"insCode": "34408080767216529", "dEven": 0, "hEven": 92509,
         "xDrNivJIdx004": 2243664.27, "xPhNivJIdx004": 2243664.27, "xPbNivJIdx004": 2243664.27,
         "xVarIdxJRfV": 0.0, "last": False, "indexChange": 0.0, "lVal30": "01-زراعت",
         "c1": 0, "c2": 0, "c3": 0, "c4": 0},
    ]
}

INDEX_B2_SAMPLE = {
    "indexB2": [
        {"insCode": 32097828799138957, "dEven": 20081204,
         "xNivInuClMresIbs": 9248.9, "xNivInuPbMresIbs": 9233.2, "xNivInuPhMresIbs": 9248.9},
        {"insCode": 32097828799138957, "dEven": 20261222,
         "xNivInuClMresIbs": 10419889.2, "xNivInuPbMresIbs": 1041980.0, "xNivInuPhMresIbs": 1041980.0},
    ]
}

OVERVIEW_SAMPLE = {
    "marketOverview": {"lastDataDEven": 0, "lastDataHEven": 0, "indexLastValue": 10419889.2,
                       "indexChange": 0.0, "indexEqualWeightedLastValue": 3290924.69,
                       "indexEqualWeightedChange": 0.0, "marketActivityDEven": 20261222,
                       "marketActivityHEven": 71051, "marketActivityZTotTran": 0,
                       "marketActivityQTotCap": 0.0, "marketActivityQTotTran": 0.0,
                       "marketState": "F", "marketValue": 3.0161414070586835e+17,
                       "marketValueBase": 0.0, "marketStateTitle": "بسته"}
}

WATCH_JSON_SAMPLE = {
    "marketwatch": [
        {"lva": "مشهد072", "lvc": "مشاركت ش مشهد072-3ماهه23%", "eps": 0.0, "pe": None,
         "pmd": 1000000.0, "pmo": 0.0, "qtj": 0.0, "pdv": 1000000.0, "ztt": 0.0, "qtc": 0.0,
         "bv": 1.0, "pc": 0.0, "pcpc": 0.0, "pmn": 0.0, "pmx": 0.0, "py": 1000000.0, "pf": 0.0,
         "pcl": 1000000.0, "yVal": 301, "flow": 3, "vc": 331, "cGrValCot": "N4",
         "yMarNSC": "NO", "csv": "69 ", "insID": "IRB5AG9207C1", "pMax": 1030000.0,
         "pMin": 970000, "ztd": 7000000.0, "pRedTran": 0.0, "buyOP": 0,
         "blDs": [{"n": 1, "qmd": 0, "zmd": 100, "pmd": 1030000.0, "pmo": 0.0, "zmo": 0, "qmo": 0, "rid": 0}],
         "id": 0, "insCode": "11612374797210", "dEven": 0, "hEven": 71027, "pClosing": 0.0,
         "iClose": False, "yClose": False, "pDrCotVal": 0.0, "zTotTran": 0.0,
         "qTotTran5J": 0.0, "qTotCap": 0.0},
        {"lva": "پارتا", "lvc": "مجتمع صنعتي آرتاويل تاير", "eps": 1278.0, "pe": "29.1",
         "pmd": 37170.0, "pmo": 0.0, "qtj": 0.0, "pdv": 37170.0, "ztt": 0.0, "qtc": 0.0,
         "bv": 1.0, "pc": 0.0, "pcpc": 0.0, "pmn": 0.0, "pmx": 0.0, "py": 37170.0, "pf": 0.0,
         "pcl": 37170.0, "yVal": 303, "flow": 2, "vc": 17629, "cGrValCot": "Z1",
         "yMarNSC": "NO", "csv": "25 ", "insID": "IRO3ARTZ0001", "pMax": 39020.0,
         "pMin": 35320, "ztd": 6200000000.0, "pRedTran": 0.0, "buyOP": 0,
         "blDs": [{"n": 0, "qmd": 0, "zmd": 0, "pmd": 0.0, "pmo": 0.0, "zmo": 0, "qmo": 0, "rid": 0}],
         "id": 0, "insCode": "72044846109864381", "dEven": 0, "hEven": 70948, "pClosing": 0.0,
         "iClose": False, "yClose": False, "pDrCotVal": 0.0, "zTotTran": 0.0,
         "qTotTran5J": 0.0, "qTotCap": 0.0},
    ]
}


# --------------------------------------------------------------------------- #
# پارسرهای جدید                                                               #
# --------------------------------------------------------------------------- #
def test_parse_client_type_history():
    df = ts._parse_client_type_history(CLIENT_HISTORY_SAMPLE)
    assert len(df) == 2
    assert list(df["date"].dt.strftime("%Y%m%d")) == ["20081126", "20261221"]
    last = df.iloc[-1]
    assert last["individual_buy_volume"] == 1327442535.0
    assert last["corporate_buy_count"] == 69
    assert last["individual_sell_count"] == 4590


def test_parse_share_changes():
    df = ts._parse_share_changes(SHARE_CHANGE_SAMPLE)
    assert len(df) == 2
    assert df.iloc[-1]["shares_new"] == 1935000000000.0
    assert df.iloc[-1]["shares_old"] == 1500000000000.0


def test_parse_daily_list_drops_non_trading_rows():
    df = ts._parse_daily_list(DAILY_LIST_SAMPLE)
    assert len(df) == 2  # ردیف 20261222 با حجم صفر حذف شد
    assert list(df["date"].dt.strftime("%Y%m%d")) == ["20070311", "20261221"]
    assert df.iloc[-1]["adj_close"] == 5860.0
    assert df.iloc[-1]["yesterday"] == 5860.0


def test_parse_best_limits_now():
    df = ts._parse_best_limits_now(BEST_LIMITS_NOW_SAMPLE) if hasattr(ts, "_parse_best_limits_now") else None
    if df is None:
        # پارسر داخل get_best_limits_now است؛ با شبیه‌سازی _get_json تست می‌شود
        pytest.skip("parser inline")
    assert df.iloc[0]["bid_price"] == 5880.0


def test_get_best_limits_now_via_mock():
    import alinvest_codal.tsetmc as m
    orig = m._get_json
    m._get_json = lambda url, **kw: BEST_LIMITS_NOW_SAMPLE  # type: ignore
    try:
        df = m.get_best_limits_now("46348559193224090")
    finally:
        m._get_json = orig  # type: ignore
    assert len(df) == 2
    assert df.iloc[0]["bid_price"] == 5880.0
    assert df.iloc[0]["ask_volume"] == 2000


def test_parse_indices_live_and_b2_and_overview():
    live = ts._parse_indices_live(INDICES_LIVE_SAMPLE) if hasattr(ts, "_parse_indices_live") else None
    if live is None:
        import alinvest_codal.tsetmc as m
        orig = m._get_json
        m._get_json = lambda url, **kw: INDICES_LIVE_SAMPLE  # type: ignore
        try:
            live = m.get_indices_live()
        finally:
            m._get_json = orig  # type: ignore
    assert len(live) == 1
    assert live.iloc[0]["name"] == "01-زراعت"
    assert live.iloc[0]["value"] == pytest.approx(2243664.27)

    import alinvest_codal.tsetmc as m
    orig = m._get_json
    m._get_json = lambda url, **kw: INDEX_B2_SAMPLE  # type: ignore
    try:
        b2 = m.get_index_b2_history("شاخص کل")
    finally:
        m._get_json = orig  # type: ignore
    assert b2.iloc[-1]["close"] == pytest.approx(10419889.2)

    m._get_json = lambda url, **kw: OVERVIEW_SAMPLE  # type: ignore
    try:
        ov = m.get_market_overview()
    finally:
        m._get_json = orig  # type: ignore
    assert ov["market_state_title"] == "بسته"
    assert ov["index_value"] == pytest.approx(10419889.2)


def test_parse_market_watch_json_keeps_order_book():
    df = ts._parse_market_watch_json(WATCH_JSON_SAMPLE)
    assert len(df) == 2
    assert df.iloc[0]["symbol"] == "مشهد072"
    assert df.iloc[0]["order_book"][0]["zmd"] == 100
    assert df.iloc[1]["pe"] == pytest.approx(29.1)


def test_get_dps_404_becomes_not_found():
    import alinvest_codal.tsetmc as m
    orig = m._get_json
    def boom(url, **kw):
        raise RuntimeError("HTTP 404")
    m._get_json = boom  # type: ignore
    try:
        with pytest.raises(CodalNotFoundError):
            m.get_dps("46348559193224090")
    finally:
        m._get_json = orig  # type: ignore


# --------------------------------------------------------------------------- #
# تعدیل قیمت                                                                  #
# --------------------------------------------------------------------------- #
def test_apply_gap_adjustment():
    df = pd.DataFrame([
        {"date": pd.Timestamp("2026-01-01"), "open": 100.0, "high": 100.0, "low": 100.0,
         "close": 100.0, "adj_close": 100.0, "yesterday": 100.0, "volume": 10},
        {"date": pd.Timestamp("2026-01-02"), "open": 100.0, "high": 100.0, "low": 100.0,
         "close": 100.0, "adj_close": 100.0, "yesterday": 90.0, "volume": 10},
    ])
    out = ts.apply_gap_adjustment(df)
    assert out.iloc[0]["adj_close"] == pytest.approx(90.0)
    assert out.iloc[1]["adj_close"] == pytest.approx(100.0)
    assert df.iloc[0]["adj_close"] == 100.0  # ورودی دست نخورد


def test_apply_capital_adjustment():
    df = pd.DataFrame([
        {"date": pd.Timestamp("2026-01-01"), "open": 100.0, "high": 100.0, "low": 100.0,
         "close": 100.0, "adj_close": 100.0, "yesterday": 100.0, "volume": 10},
        {"date": pd.Timestamp("2026-03-30"), "open": 100.0, "high": 100.0, "low": 100.0,
         "close": 100.0, "adj_close": 100.0, "yesterday": 100.0, "volume": 10},
    ])
    changes = pd.DataFrame([
        {"date": pd.Timestamp("2026-03-30"), "shares_old": 100.0, "shares_new": 200.0},
    ])
    out = ts.apply_capital_adjustment(df, changes)
    assert out.iloc[0]["open"] == pytest.approx(50.0)
    assert out.iloc[1]["open"] == pytest.approx(100.0)  # هم‌روز رویداد تعدیل نمی‌شود


# --------------------------------------------------------------------------- #
# پول هوشمند، قدرت حرکت، زیگزاگ                                               #
# --------------------------------------------------------------------------- #
def _flow_frame(n: int = 30) -> pd.DataFrame:
    return pd.DataFrame({
        "date": pd.date_range("2026-01-01", periods=n, freq="D"),
        "adj_close": [100.0] * n,
        "close": [100.0] * n,
        "volume": [1000.0] * (n - 1) + [3000.0],
        "individual_buy_volume": [500.0] * (n - 1) + [2500.0],
        "individual_sell_volume": [500.0] * n,
        "individual_buy_count": [10.0] * (n - 1) + [10.0],
        "individual_sell_count": [10.0] * n,
        "corporate_buy_volume": [100.0] * n,
        "corporate_sell_volume": [100.0] * n,
        "corporate_buy_count": [2.0] * n,
        "corporate_sell_count": [2.0] * n,
    })


def test_compute_money_flow_smart_money_entry():
    from alinvest_codal.quant import compute_money_flow

    out = compute_money_flow(_flow_frame())
    last = out.iloc[-1]
    assert last["buyer_power_ratio"] == pytest.approx(5.0)
    assert last["net_real_value"] == pytest.approx(2000 * 100)
    assert bool(last["smart_money_entry"]) is True
    assert bool(out.iloc[0]["smart_money_entry"]) is False


def test_compute_money_flow_zero_count_is_nan_not_zero():
    from alinvest_codal.quant import compute_money_flow

    df = _flow_frame(5)
    df.loc[0, "individual_buy_count"] = 0
    out = compute_money_flow(df)
    assert pd.isna(out.iloc[0]["real_buy_per_capita"])


def test_movement_power_uptrend_positive():
    from alinvest_codal.quant import compute_movement_power

    df = pd.DataFrame({
        "close": [100.0 + i for i in range(80)],
        "volume": [1000.0] * 80,
    })
    out = compute_movement_power(df)
    assert out["movement_power_score"].iloc[-1] > 0
    assert -100 <= out["movement_power_score"].iloc[-1] <= 100
    assert "er_5" in out.columns and "er_20" in out.columns and "er_60" in out.columns


def test_detect_swing_legs():
    from alinvest_codal.quant import detect_swing_legs

    prices = [100, 110, 120, 110, 100, 90, 100, 115, 130]
    df = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=len(prices), freq="D"),
                       "close": prices, "volume": [100] * len(prices)})
    legs = detect_swing_legs(df, reversal_pct=5.0)
    assert len(legs) >= 2
    assert legs.iloc[0]["direction"] == 1
    assert legs.iloc[0]["leg_return_pct"] == pytest.approx(20.0)
    assert legs.iloc[1]["direction"] == -1
    assert pd.isna(legs.iloc[0]["leg_volume_expansion"])


# --------------------------------------------------------------------------- #
# اسکرینر صف و جهش تیک                                                        #
# --------------------------------------------------------------------------- #
def test_filter_buy_sell_queue_and_tick_surge():
    from alinvest_codal.screening import (
        filter_buy_queue, filter_positive_tick_surge, filter_sell_queue,
    )

    watch = ts._parse_market_watch_json(WATCH_JSON_SAMPLE)
    # مشهد072: pMax=1030000 ولی last_price(pDrCotVal)=0 است پس صف خرید قفل‌شده نیست
    assert len(filter_buy_queue(watch)) == 0

    synthetic = pd.DataFrame([
        {"symbol": "الف", "inscode": "1", "last_price": 1000, "adj_close": 950,
         "max_price_allowed": 1000, "min_price_allowed": 900,
         "order_book": [{"zmd": 500, "zmo": 0}]},
        {"symbol": "ب", "inscode": "2", "last_price": 900, "adj_close": 900,
         "max_price_allowed": 1000, "min_price_allowed": 900,
         "order_book": [{"zmd": 0, "zmo": 300}]},
        {"symbol": "ج", "inscode": "3", "last_price": 1020, "adj_close": 1000,
         "max_price_allowed": 1100, "min_price_allowed": 900,
         "order_book": [{"zmd": 0, "zmo": 0}]},
    ])
    assert list(filter_buy_queue(synthetic)["symbol"]) == ["الف"]
    assert list(filter_sell_queue(synthetic)["symbol"]) == ["ب"]
    surge = filter_positive_tick_surge(synthetic, min_diff_pct=1.5)
    assert list(surge["symbol"]) == ["الف", "ج"]


# --------------------------------------------------------------------------- #
# استریمر                                                                    #
# --------------------------------------------------------------------------- #
def test_market_watcher_events_and_market_open():
    from alinvest_codal.stream import MarketWatcher, is_market_open

    saturday_10am = dt.datetime(2026, 10, 31, 10, 0)  # شنبه
    friday_10am = dt.datetime(2026, 10, 30, 10, 0)  # جمعه
    assert is_market_open(saturday_10am) is True
    assert is_market_open(friday_10am) is False

    seen = []
    watcher = MarketWatcher(on_event=seen.append)
    snap1 = pd.DataFrame([{
        "inscode": "1", "symbol": "الف", "last_price": 1000, "adj_close": 990,
        "max_price_allowed": 1000, "min_price_allowed": 900, "volume": 1000,
        "order_book": [{"zmd": 500, "zmo": 0}],
    }])
    snap2 = pd.DataFrame([{
        "inscode": "1", "symbol": "الف", "last_price": 980, "adj_close": 990,
        "max_price_allowed": 1000, "min_price_allowed": 900, "volume": 1500,
        "order_book": [{"zmd": 0, "zmo": 10}],
    }])
    e1 = watcher.process_snapshot(snap1)
    e2 = watcher.process_snapshot(snap2)
    assert [e.event_type for e in e1] == ["BUY_QUEUE_LOCKED"]
    assert [e.event_type for e in e2] == ["BUY_QUEUE_BROKEN"]
    assert len(seen) == 2


# --------------------------------------------------------------------------- #
# بنیادی: بازده نقدی و سازگاری کلی                                            #
# --------------------------------------------------------------------------- #
def test_dividend_yield():
    from alinvest_codal.fundamental import dividend_yield

    dps = pd.DataFrame([{"date": pd.Timestamp("2026-05-01"), "dps_after_tax": 200.0}])
    out = dividend_yield(dps, price=1000)
    assert out["yield_pct"] == pytest.approx(20.0)
    assert dividend_yield(None, price=1000)["yield_pct"] is None


def test_package_v21_exports_and_backcompat():
    import alinvest_codal as pkg

    assert pkg.__version__ == "2.3.0"
    for name in ("quant", "stream", "get_client_type_history", "get_share_changes",
                 "get_dps", "get_daily_list", "apply_gap_adjustment",
                 "compute_money_flow", "compute_movement_power", "detect_swing_legs",
                 "MarketWatcher", "is_market_open", "filter_buy_queue",
                 "dividend_yield", "get_market_watch_json", "get_indices_live"):
        assert hasattr(pkg, name), name
    for name in ("income_statement", "Codal", "tsetmc", "tablou", "technical"):
        assert hasattr(pkg, name), name
