import pytest

from alinvest import live, tsetmc

# رکورد واقعی ضبط‌شده در ساعت بازار (۵ دی ۱۴۰۵)
ROW = {"lva": "فولاد", "lvc": "فولاد مباركه اصفهان", "eps": 693.0, "pe": "8.8", "pmd": 6150.0,
       "pmo": 6160.0, "qtj": 720227999.0, "pdv": 6150.0, "ztt": 11546.0, "qtc": 4395646735770.0,
       "py": 5860.0, "pMax": 6150.0, "pMin": 5570, "ztd": 1935000000000.0, "csv": "27 ",
       "flow": 1, "insCode": "46348559193224090", "pcl": 6100.0, "pClosing": 0.0,
       "pDrCotVal": 0.0, "zTotTran": 0.0, "qTotTran5J": 0.0, "qTotCap": 0.0,
       "blDs": [{"n": 1, "qmd": 13802386, "zmd": 57, "pmd": 6150.0, "pmo": 6160.0, "zmo": 3,
                 "qmo": 603359}]}


def test_live_field_names_are_read():
    row = live.enrich_market(tsetmc._parse_market_watch_json({"marketwatch": [ROW]})).iloc[0]
    assert (row["last_price"], row["adj_close"], row["count"]) == (6150, 6100, 11546)
    assert (row["volume"], row["value"]) == (720227999, 4395646735770)
    assert row["change_pct"] == pytest.approx(4.95, abs=0.01)
    assert row["buy_queue"] and row["queue_value"] == 13802386 * 6150


def test_old_field_names_still_work():
    old = {"lva": "x", "insCode": "1", "pDrCotVal": 10.0, "pClosing": 9.0, "qTotTran5J": 5.0}
    row = tsetmc._parse_market_watch_json({"marketwatch": [old]}).iloc[0]
    assert (row["last_price"], row["adj_close"], row["volume"]) == (10, 9, 5)
