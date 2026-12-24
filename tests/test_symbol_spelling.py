import requests

from alinvest_codal import discovery, search


def _response(body):
    response = requests.Response()
    response.status_code, response._content = 200, body.encode()
    return response


def _company(symbol):
    return type("C", (), {"symbol": symbol})()


def test_empty_result_retries_with_official_spelling(monkeypatch):
    sent = []

    def get(url, params=None, **kwargs):
        sent.append(params["Symbol"])
        if params["Symbol"] != "نیرو ترانسفو":
            return _response('{"Letters": [], "Page": 0}')
        return _response('{"Letters": [{"TracingNo": 1, "Symbol": "نیرو ترانسفو"}], "Page": 1}')

    monkeypatch.setattr(search.http, "get", get)
    monkeypatch.setattr(discovery, "find_companies", lambda *a, **k: [_company("نیرو ترانسفو")])
    found = list(search.search_letters("نیروترانسفو", progress=False))
    assert [x.tracing_no for x in found] == [1] and sent == ["نیروترانسفو", "نیرو ترانسفو"]


def test_ambiguous_spelling_is_not_guessed(monkeypatch):
    monkeypatch.setattr(discovery, "find_companies",
                        lambda *a, **k: [_company("ال ف"), _company("الف ")])
    assert search.resolve_codal_symbol("الف") == "الف"
