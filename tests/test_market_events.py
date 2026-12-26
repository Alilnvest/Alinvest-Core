import inspect

import pytest

from alinvest import market_events as me
from alinvest.exceptions import CodalParsingError


def _source(monkeypatch, *payloads):
    signature = inspect.signature(me.tsetmc._get_json)
    queue = list(payloads)

    def fake(*args, **kwargs):
        signature.bind(*args, **kwargs)
        return queue.pop(0) if len(queue) > 1 else queue[0]

    monkeypatch.setattr(me.tsetmc, "_get_json", fake)


def _msg(number, day, title="اطلاعيه", text=""):
    return {"tseMsgIdn": number, "dEven": day, "hEven": 84634, "tseTitle": title, "tseDesc": text}


def test_messages_are_newest_first_and_classified(monkeypatch):
    _source(monkeypatch, {"msg": [
        _msg(1, 20260111), _msg(3, 20261219, "اختيار معامله", "مورد تأييد قرار نگرفت"),
        _msg(2, 20261216, "توقف نماد")]})
    out = me.get_supervisor_messages()
    assert list(out["id"]) == [3, 2, 1] and list(out["kind"]) == ["cancelled", "halt", "notice"]
    assert str(out.loc[0, "datetime"]) == "2026-12-19 08:46:34"


def test_alerts_send_only_new_messages(monkeypatch, tmp_path):
    old, new = _msg(1, 20261216), _msg(2, 20261219, "بازگشایی نماد فولاد")
    _source(monkeypatch, {"msg": [old]}, {"msg": [old, new]}, {"msg": [old, new]})
    state = tmp_path / "seen.json"
    assert me.supervisor_alerts(state) == []
    assert me.supervisor_alerts(state) == ["[بازگشایی] بازگشایی نماد فولاد\n"]
    assert me.supervisor_alerts(state) == []


def test_holder_changes(monkeypatch):
    item = {"insCode": "7", "name": "x", "firstDay": 100.0, "secondDay": 100.0,
            "thirdDay": 100.0, "fourthDay": 120.0, "fifthDay": 150.0}
    dates = [20261216, 20261219, 20261220, 20261221, 20261226]
    _source(monkeypatch, {"dates": dates, "shareHoldersChanges": [{"name": "h", "insList": [item]}]})
    row = me.get_holder_changes().iloc[0]
    assert (row["change"], row["last_day_change"], row["change_pct"]) == (50, 30, 50)
    _source(monkeypatch, {"dates": dates[::-1], "shareHoldersChanges": []})
    with pytest.raises(CodalParsingError):
        me.get_holder_changes()


def test_index_effect_sorted_by_size(monkeypatch):
    rows = [{"insCode": "1", "instrument": {"lVal18AFC": "الف"}, "instEffectValue": 10.0},
            {"insCode": "2", "instrument": {"lVal18AFC": "ب"}, "instEffectValue": -50.0}]
    _source(monkeypatch, {"instEffect": rows})
    assert list(me.get_index_effect()["symbol"]) == ["ب", "الف"]


def test_index_members(monkeypatch):
    _source(monkeypatch, {"indexCompany": [{
        "insCode": "5", "instrument": {"lVal18AFC": "آباد", "lVal30": "x"},
        "priceYesterday": 2000.0, "pClosing": 2100.0, "pDrCotVal": 0.0}]})
    row = me.get_index_members().iloc[0]
    assert row["symbol"] == "آباد" and row["close_change_pct"] == pytest.approx(5)
    with pytest.raises(ValueError):
        me.get_index_members("ناشناخته")
    _source(monkeypatch, {"other": []})
    with pytest.raises(CodalParsingError):
        me.get_index_members()


def test_title_wins_over_description():
    assert me.message_kind("توقف نماد (غبشهر1) به علت افشای اطلاعات", "بازگشایی روز بعد") == "halt"
    assert me.message_kind("اطلاعيه", "نماد متوقف شد") == "halt"
