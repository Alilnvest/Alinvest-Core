from alinvest import tsetmc


def test_market_watch_asks_for_data_and_order_book():
    url = tsetmc._URL_MARKET_WATCH_JSON
    for part in ("market=0", "paperTypes%5B0%5D=1", "paperTypes%5B8%5D=9", "withBestLimits=true",
                 "showTraded=false", "hEven=0", "RefID=0"):
        assert part in url
