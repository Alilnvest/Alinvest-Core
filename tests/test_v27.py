import requests

from alinvest import compare, datasource, pagecache, summary


def _page(text):
    response = requests.Response()
    response.status_code, response.encoding = 200, "utf-8"
    response._content = text.encode()
    return response


def _fetch(monkeypatch, tmp_path, body):
    calls = []
    monkeypatch.setattr(pagecache, "_path", tmp_path / "pages.db")
    monkeypatch.setattr(datasource, "report_request", lambda *a: ("https://codal.ir/r", {"a": ["1"]}))
    monkeypatch.setattr(datasource.http, "get", lambda *a, **k: calls.append(1) or _page(body))
    letter = type("L", (), {"url": "x", "tracing_no": 1})()
    texts = [datasource.fetch_report_html(letter)[0] for _ in range(2)]
    return len(calls), texts


def test_report_page_is_downloaded_once(monkeypatch, tmp_path):
    calls, texts = _fetch(monkeypatch, tmp_path, "<script>var datasource = {};</script>")
    assert calls == 1 and texts[0] == texts[1]


def test_error_page_is_never_stored(monkeypatch, tmp_path):
    assert _fetch(monkeypatch, tmp_path, "<html>maintenance</html>")[0] == 2


def test_compare_one_row_per_symbol(monkeypatch, tmp_path):
    def fake(symbol, *, consolidated=False):
        data = summary.SymbolSummary(symbol=symbol, price=10.0)
        if symbol == "ب":
            data.errors["ttm"] = "x"
        return data

    monkeypatch.setattr(compare.summary, "symbol_summary", fake)
    table = compare.compare_symbols(["الف", "ب", "الف"])
    assert list(table.index) == ["الف", "ب"] and table.loc["ب", "errors"] == "ttm"
    assert compare.save_comparison(table, tmp_path / "a.csv").exists()


def test_summary_lists_the_letter_behind_each_number():
    data = summary.SymbolSummary(symbol="x", sources={"ttm": 11, "balance": 12})
    text = summary.format_summary(data)
    assert "11" in text and "12" in text
