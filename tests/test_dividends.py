import pandas as pd
import pytest

from alinvest_codal import dividends
from alinvest_codal.exceptions import CodalNotFoundError
from alinvest_codal.sheets import SheetContent

TEXT = ("براساس اطلاعیه منتشره در تاریخ\n1405/04/29\nراُس ساعت 09:00 روز یکشنبه مورخ\n"
        "1405/05/11\nبرگزار گردید")


def _content(dps="۵۵", text=TEXT):
    rows = [["RowName", "شرح", "سال منتهی به 1404/12/29"],
            ["EarningsPerShareAfterTax", "سود (زیان) خالص هر سهم- ریال", "۱,۴۳۴"]]
    if dps is not None:
        rows.append(["DividendPerShare", "سود نقدی هر سهم (ریال)", dps])
    return SheetContent(sheet_id=None, kind="html", tables=[pd.DataFrame(rows)], text=text)


class _Letter:
    def __init__(self, number, title, published="1405/06/01"):
        self.tracing_no, self.title, self.publish_date_time = number, title, published


def test_parse_uses_meeting_date_not_notice_date():
    row = dividends.parse_dividend(_content())
    assert (row["dps_after_tax"], row["eps"], row["jdate"]) == (55.0, 1434.0, "1405/05/11")


def test_newest_annual_letter_per_year_wins(monkeypatch):
    letters = [
        _Letter(5, "آگهی ثبت تصمیمات مجمع عمومی عادی دوره منتهی به ۱۴۰۴/۱۲/۲۹"),
        _Letter(4, "تصمیمات مجمع عمومی عادی به طور فوق العاده دوره منتهی به ۱۴۰۵/۱۲/۲۹"),
        _Letter(3, "تصمیمات مجمع عمومی عادی سالیانه دوره منتهی به ۱۴۰۴/۱۲/۲۹(اصلاحیه)"),
        _Letter(2, "تصمیمات مجمع عمومی عادی سالیانه دوره منتهی به ۱۴۰۴/۱۲/۲۹"),
        _Letter(1, "تصمیمات مجمع عمومی عادی سالیانه دوره منتهی به ۱۴۰۳/۱۲/۳۰", "1404/05/01"),
    ]
    read = []
    monkeypatch.setattr(dividends, "search_letters", lambda *a, **k: iter(letters))
    monkeypatch.setattr(dividends, "read_sheet",
                        lambda letter, *a, **k: read.append(letter.tracing_no) or _content())
    out = dividends.get_dividends("فولاد")
    assert read == [3, 1]
    assert list(out["fiscal_year_end"]) == ["1403/12/30", "1404/12/29"]


def test_missing_field_is_not_zero(monkeypatch):
    letter = _Letter(1, "تصمیمات مجمع عمومی عادی سالیانه دوره منتهی به ۱۴۰۴/۱۲/۲۹")
    monkeypatch.setattr(dividends, "search_letters", lambda *a, **k: iter([letter]))
    monkeypatch.setattr(dividends, "read_sheet", lambda *a, **k: _content(dps=None))
    with pytest.raises(CodalNotFoundError):
        dividends.get_dividends("فولاد")
