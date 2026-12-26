import datetime as dt

from alinvest.stream import is_market_open


def test_old_hours_until_the_change():
    assert not is_market_open(dt.datetime(2026, 12, 28, 12, 45))
    assert is_market_open(dt.datetime(2026, 12, 28, 12, 30))


def test_new_hours_from_8_dey():
    assert is_market_open(dt.datetime(2026, 12, 29, 12, 45))
    assert is_market_open(dt.datetime(2027, 1, 2, 13, 0))
    assert not is_market_open(dt.datetime(2027, 1, 2, 13, 1))
