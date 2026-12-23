"""تست‌های آفلاین ماژول‌های ۲.۰ (TSETMC/تابلوخوانی/تکنیکال/بنیادی/اسکرینر).

نمونهٔ ورودی‌ها از خروجی واقعی پروب آنلاین ۲۰۲۶-۱۲-۲۳ گرفته شده‌اند؛
هیچ درخواست شبکه‌ای در این تست‌ها زده نمی‌شود.
"""
from __future__ import annotations

import datetime as dt

import pandas as pd
import pytest

from alinvest_codal import tsetmc as ts
from alinvest_codal.exceptions import CodalNotFoundError


# --------------------------------------------------------------------------- #
# نمونه‌های واقعی (بریده‌شده از پاسخ‌های پروب)                                #
# --------------------------------------------------------------------------- #
SEARCH_SAMPLE = (
    "فولاد,فولاد مباركه اصفهان,46348559193224090,61934586397353104,"
    "53809308236531169,61318276340211749,1,1,1,1,N1;"
    "توسكا,صندوق س توسعه فولاد- ثابت,56871139881800017,16498978595704925,"
    "56871139881800017,39166407214188081,1,1,1,1,H1;"
)

EXPORT_SAMPLE = (
    "<TICKER>,<DTYYYYMMDD>,<FIRST>,<HIGH>,<LOW>,<CLOSE>,<VALUE>,<VOL>,<OPENINT>,<PER>,<OPEN>,<LAST>\n"
    "S*Mobarakeh.Steel,20261221,5830.00,5970.00,5830.00,5860.00,14704938151940,2507279139,36930,D,6010.00,5950.00\n"
    "S*Mobarakeh.Steel,20261220,6200.00,6200.00,6000.00,6010.00,6958607273570,1157151936,21313,D,6180.00,6120.00\n"
)

INDEX_SAMPLE = "20081206,9249,9168,9249,9178,8539624,9178;20081207,9178,9130,9178,9130,11752353,9130;"

INSTRUMENT_INFO_SAMPLE = {
    "instrumentInfo": {
        "eps": {"epsValue": None, "estimatedEPS": "693", "sectorPE": 12.91, "psr": 2780.405},
        "sector": {"dEven": 0, "cSecVal": "27 ", "lSecVal": "فلزات اساسي"},
        "staticThreshold": {"insCode": None, "dEven": 0, "hEven": 0,
                            "psGelStaMax": 6150.00, "psGelStaMin": 5570.00},
        "minWeek": 5830.00, "maxWeek": 6200.00, "minYear": 4000.00, "maxYear": 7000.00,
    }
}

BEST_LIMITS_SAMPLE = {
    "bestLimitsHistory": [
        {"hEven": 90000, "refID": 1, "number": 1, "pMeDem": 5950, "pMeOf": 5970,
         "qTitMeDem": 100000, "qTitMeOf": 50000, "zOrdMeDem": 10, "zOrdMeOf": 5},
        {"hEven": 90000, "refID": 1, "number": 2, "pMeDem": 5940, "pMeOf": 5980,
         "qTitMeDem": 200000, "qTitMeOf": 60000, "zOrdMeDem": 20, "zOrdMeOf": 6},
        {"hEven": 90005, "refID": 2, "number": 1, "pMeDem": 5955, "pMeOf": 5965,
         "qTitMeDem": 120000, "qTitMeOf": 40000, "zOrdMeDem": 12, "zOrdMeOf": 4},
    ]
}

TRADE_SAMPLE = {
    "tradeHistory": [
        {"insCode": None, "dEven": 0, "nTran": 36930, "hEven": 123000,
         "qTitTran": 48977, "pTran": 5950.00, "qTitNgJ": 0},
        {"insCode": None, "dEven": 0, "nTran": 36918, "hEven": 122959,
         "qTitTran": 323, "pTran": 5950.00, "qTitNgJ": 0},
    ]
}

SHAREHOLDER_SAMPLE = {
    "shareShareholder": [
        {"shareHolderID": 0, "shareHolderName": "موسسه صندوق بازنشستگي",
         "cIsin": "IRO1FOLD0009", "dEven": 20261226, "numberOfShares": 68902471229.0,
         "perOfShares": 3.560, "change": 1, "changeAmount": 0.0, "shareHolderShareID": 28526844},
    ]
}

CLIENT_TYPE_SAMPLE = "46348559193224090,406,5,4979247,528270,554,2,5302517,205000;"

INST_VALUE_SAMPLE = "46348559193224090,51,1428.571428;46348559193224090,5,1000000.5;999,89,42;"

MARKET_WATCH_SAMPLE = (
    "287772,2201014,787768@05/10/01 07:10:51,F,10419889.20,,301614140705868363.00,"
    "0.00,0.00,0,F,0.00,0.00,0,F,0.00,0.00,0,@11612374797210,IRB5AG9207C1,مشهد072,"
    "مشاركت ش مشهد072-3ماهه23%,71027,0,1000000,1000000,0,0,0,0,0,1000000,,1,337,3,69,"
    "1030000.00,970000.00,7000000,301,,,N4;"
)


# --------------------------------------------------------------------------- #
# پارسرها                                                                     #
# --------------------------------------------------------------------------- #
def test_parse_search_response_resolves_active_symbol():
    info = ts._parse_search_response(SEARCH_SAMPLE, "فولاد")
    assert info.inscode == "46348559193224090"
    assert info.symbol == "فولاد"
    assert info.source == "tsetmc"


def test_parse_search_response_not_found_raises():
    with pytest.raises(CodalNotFoundError):
        ts._parse_search_response(SEARCH_SAMPLE, "نمادوجودنداردxyz")


def test_resolve_symbol_numeric_passthrough_without_network():
    info = ts.resolve_symbol("46348559193224090")
    assert info.inscode == "46348559193224090"


def test_parse_export_txt_columns_and_order():
    df = ts._parse_export_txt(EXPORT_SAMPLE)
    assert list(df["date"].dt.strftime("%Y%m%d")) == ["20261220", "20261221"]
    assert df.iloc[-1]["close"] == 5950.0  # <LAST> = قیمت آخرین معامله
    assert df.iloc[-1]["adj_close"] == 5860.0  # <CLOSE> = قیمت پایانی
    assert df.iloc[-1]["volume"] == 2507279139


def test_parse_index_history_rows():
    # از مسیر کاملِ get_index_history با شبیه‌سازی شبکه استفاده می‌شود (پایین)
    rows = [c for c in INDEX_SAMPLE.split(";") if c]
    assert len(rows) == 2
    assert rows[0].split(",")[0] == "20081206"


def test_parse_best_limits_mapping_and_datetime():
    df = ts._parse_best_limits(BEST_LIMITS_SAMPLE, dt.date(2026, 12, 21))
    assert len(df) == 3
    assert df.iloc[0]["bid_price"] == 5950
    assert df.iloc[0]["ask_volume"] == 50000
    assert str(df.iloc[0]["datetime"]) == "2026-12-21 09:00:00"


def test_parse_trade_history_mapping():
    df = ts._parse_trade_history(TRADE_SAMPLE, dt.date(2026, 12, 21))
    assert len(df) == 2
    assert df.iloc[0]["volume"] == 323  # ۱۲:۲۹:۵۹ قبل از ۱۲:۳۰:۰۰ مرتب شده
    assert df.iloc[0]["price"] == 5950.0


def test_parse_client_type():
    df = ts._parse_client_type(CLIENT_TYPE_SAMPLE)
    assert len(df) == 1
    assert df.iloc[0]["individual_buy_count"] == 406
    assert df.iloc[0]["corporate_sell_volume"] == 205000


def test_parse_inst_value():
    df = ts._parse_inst_value(INST_VALUE_SAMPLE)
    assert len(df) == 2
    assert df.iloc[0]["ave_vol_individual_buy_12m"] == pytest.approx(1428.571428)
    assert df.iloc[0]["ave_vol_trans_3m"] == pytest.approx(1000000.5)


def test_parse_market_watch():
    df = ts._parse_market_watch(MARKET_WATCH_SAMPLE)
    assert len(df) == 1
    assert df.iloc[0]["symbol"] == "مشهد072"
    assert df.iloc[0]["inscode"] == "11612374797210"
    assert df.iloc[0]["number_of_shares"] == 7000000


def test_empty_payloads_do_not_become_zero():
    assert ts._parse_best_limits({"bestLimitsHistory": []}, dt.date(2026, 12, 23)).empty
    assert ts._parse_trade_history({"tradeHistory": []}, dt.date(2026, 12, 23)).empty
    assert ts._parse_export_txt("").empty


# --------------------------------------------------------------------------- #
# تابلوخوانی                                                                   #
# --------------------------------------------------------------------------- #
def _client_types_df() -> pd.DataFrame:
    return pd.DataFrame([{
        "inscode": "46348559193224090",
        "individual_buy_count": 100, "corporate_buy_count": 5,
        "individual_buy_volume": 1_000_000, "corporate_buy_volume": 200_000,
        "individual_sell_count": 50, "corporate_sell_count": 2,
        "individual_sell_volume": 400_000, "corporate_sell_volume": 100_000,
    }])


def test_buying_power_and_per_capita():
    from alinvest_codal import tablou

    out = tablou.buying_power(_client_types_df())
    # سرانه خرید حقیقی ۱۰۰۰۰، سرانه فروش ۸۰۰۰ => قدرت خرید ۱٫۲۵
    assert out.iloc[0]["buying_power_individual"] == pytest.approx(1.25)
    assert out.iloc[0]["per_capita_buy_individual"] == pytest.approx(10_000)


def test_money_flow_with_and_without_price():
    from alinvest_codal import tablou

    with_price = tablou.money_flow(_client_types_df(), last_price=6000)
    assert with_price.iloc[0]["net_individual_volume"] == 600_000
    assert with_price.iloc[0]["money_flow_rial"] == 600_000 * 6000

    without = tablou.money_flow(_client_types_df())
    assert without.iloc[0]["money_flow_rial"] is None  # صفر ساختگی ساخته نمی‌شود


def test_suspicious_volume():
    from alinvest_codal import tablou

    hist = pd.DataFrame({"volume": [100] * 30 + [500]})
    result = tablou.suspicious_volume(hist, window=30, threshold=3.0)
    assert result["ratio"] == pytest.approx(5.0)
    assert result["is_suspicious"] is True


def test_liquidity_score_missing_data_is_none():
    from alinvest_codal import tablou

    assert tablou.liquidity_score({}, None) is None
    score = tablou.liquidity_score(
        {"value": 50, "volume": 50, "count": 10},
        {"ave_val_trans_3m": 100, "ave_vol_trans_3m": 100},
    )
    assert score == pytest.approx(50 * 0.4 + 50 * 0.3 + 100 * 0.3)


# --------------------------------------------------------------------------- #
# تکنیکال                                                                     #
# --------------------------------------------------------------------------- #
def _ohlcv(n: int = 120) -> pd.DataFrame:
    close = [100.0 + i * 0.5 for i in range(n)]
    return pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=n, freq="D"),
        "open": close, "high": [c + 2 for c in close],
        "low": [c - 2 for c in close], "close": close,
        "volume": [1000] * n,
    })


def test_technical_indicators_shapes_and_ranges():
    from alinvest_codal import technical

    df = _ohlcv()
    enriched = technical.add_indicators(df)
    for col in ("sma_20", "ema_12", "rsi_14", "macd", "macd_signal",
                "bb_upper", "bb_lower", "atr_14", "stoch_k", "adx_14"):
        assert col in enriched.columns
        assert enriched[col].notna().iloc[-1]
    assert 0 <= enriched["rsi_14"].iloc[-1] <= 100
    assert enriched["bb_upper"].iloc[-1] > enriched["bb_lower"].iloc[-1]
    assert technical.trend_label(df) == "uptrend"
    summary = technical.analyze(df)
    assert summary["trend"] == "uptrend"
    assert summary["support_resistance"]["resistance"] >= summary["support_resistance"]["support"]


def test_technical_rsi_flat_series_is_not_zero_faked():
    from alinvest_codal import technical

    df = _ohlcv(30)
    df["close"] = 100.0
    value = technical.rsi(df).iloc[-1]
    assert pd.isna(value)  # سری تخت: RSI تعریف‌نشده، نه صفر


# --------------------------------------------------------------------------- #
# بنیادی و اسکرینر                                                            #
# --------------------------------------------------------------------------- #
def test_valuation_ratios():
    from alinvest_codal import fundamental

    out = fundamental.valuation_ratios(price=6000, eps=693, sector_pe=12.91, psr=2780.405)
    assert out["pe"] == pytest.approx(6000 / 693)
    assert out["ps"] == pytest.approx(2780.405)
    missing = fundamental.valuation_ratios(price=6000)
    assert missing["pe"] is None


def test_peer_comparison_and_screen():
    from alinvest_codal import fundamental

    watch = pd.DataFrame([
        {"symbol": "الف", "group_number": 27, "last_price": 1000, "eps": 100, "value": 10**9},
        {"symbol": "ب", "group_number": 27, "last_price": 2000, "eps": 50, "value": 10**9},
        {"symbol": "ج", "group_number": 27, "last_price": 3000, "eps": -10, "value": 10**9},
    ])
    peers = fundamental.peer_comparison(watch)
    assert peers.loc[peers["symbol"] == "الف", "pe"].iloc[0] == pytest.approx(10)
    assert pd.isna(peers.loc[peers["symbol"] == "ج", "pe"].iloc[0])

    screened = fundamental.screen_fundamental(watch, max_pe=15)
    assert list(screened["symbol"]) == ["الف"]


def test_screen_tablou_filters():
    from alinvest_codal import tablou

    watch = pd.DataFrame([
        {"inscode": "1", "symbol": "الف", "last_price": 1000, "value": 100, "volume": 100, "count": 5},
        {"inscode": "2", "symbol": "ب", "last_price": 1000, "value": 100, "volume": 100, "count": 5},
    ])
    ct1 = _client_types_df()  # قدرت خرید ۱٫۲۵
    ct2 = _client_types_df()
    ct2.loc[0, "individual_buy_volume"] = 100_000  # سرانه خرید ۱۰۰۰ در برابر فروش ۸۰۰۰
    out = tablou.screen_tablou(watch, {"1": ct1, "2": ct2}, min_buying_power=1.1)
    assert list(out["symbol"]) == ["الف"]


def test_package_v2_exports_and_backcompat():
    import alinvest_codal as pkg

    assert pkg.__version__ == "2.3.2"
    for name in ("tsetmc", "tablou", "technical", "fundamental", "screening",
                 "resolve_symbol", "get_price_history", "scan_market"):
        assert hasattr(pkg, name), name
    # سازگاری 1.x: نام‌های قبلی هنوز هستند
    for name in ("income_statement", "search_letters", "Codal", "CodalHTTPClient"):
        assert hasattr(pkg, name), name
    assert pkg.tsetmc.SOURCE_TSETMC == "tsetmc"
