import pytest
import alinvest_codal as cp
from alinvest_codal import discovery
from alinvest_codal.frames import cells_to_dataframe
from alinvest_codal.models import FinancialReport


def _report(periods, rows, months=6, end="1405/06/31"):
    cells = []
    for col, period in enumerate(periods, start=2):
        cells.append({"rowCode": 0, "rowSequence": 1, "columnSequence": col,
                      "value": f"دوره منتهی به {period}", "cellGroupName": "Header",
                      "periodEndToDate": period})
    for number, (label, *values) in enumerate(rows, start=1):
        for col, value in enumerate([label, *values], start=1):
            cells.append({"rowCode": number, "rowSequence": number + 1,
                          "columnSequence": col, "value": value})
    raw = {"period": months, "sheets": [{"tables": [{"cells": cells}]}]}
    return FinancialReport(
        tracing_no=1, symbol="فولاد", company_name="x", title="t", sent_date_time=None,
        publish_date_time=None, is_audited=False, is_consolidated=False,
        period_end_to_date=end, year_end_to_date="1405/12/29",
        row_code_df=cells_to_dataframe(cells), raw=raw,
    )


PERIODS = ["1405/06/31", "1404/06/31", "1404/12/29"]


def test_ttm_is_last_year_plus_current_minus_prior():
    result = cp.compute_ttm(_report(PERIODS, [
        ("درآمدهای عملیاتی", "600", "400", "1,000"),
        ("سود (زیان) خالص", "-50", "100", "300"),
        ("سود پایه هر سهم", "10", "20", "60"),
        ("سرمایه", "5", "5", "5"),
    ]))
    assert list(result.table["ttm"]) == [1200, 150]


@pytest.mark.parametrize("periods", [
    PERIODS[:2],
    ["1405/06/31", "1404/06/31", "1404/09/30"],
    PERIODS + ["1404/12/29"],
])
def test_ttm_refuses_to_guess(periods):
    values = ["1"] * len(periods)
    with pytest.raises(cp.DataSourceError):
        cp.compute_ttm(_report(periods, [("درآمدهای عملیاتی", *values)]))


def test_annual_report_is_its_own_ttm():
    report = _report(["1404/12/29", "1403/12/30"], [("درآمدهای عملیاتی", "9", "7")],
                     months=12, end="1404/12/29")
    assert list(cp.compute_ttm(report).table["ttm"]) == [9]


def test_interim_search_uses_period_length(monkeypatch):
    seen = {}
    monkeypatch.setattr(discovery, "_income_statement", lambda s, **k: seen.update(k) or [])
    assert cp.find_interim_report("فولاد", "1405/06/31", 6) is None
    assert (seen["period_months"], seen["period_end"]) == (6, "1405/06/31")
    with pytest.raises(ValueError):
        cp.find_interim_report("فولاد", "1405/12/29", 12)


def test_eps_sub_rows_are_not_summed():
    result = cp.compute_ttm(_report(PERIODS, [
        ("درآمدهای عملیاتی", "6", "4", "10"),
        ("ناشی از عملیات در حال تداوم", "308", "132", "522"),
        ("ناشی از عملیات متوقف شده", "0", "0", "0"),
    ]))
    assert list(result.table["label"]) == ["درآمدهای عملیاتی"]


def test_all_zero_comparative_column_is_rejected():
    with pytest.raises(cp.DataSourceError):
        cp.compute_ttm(_report(PERIODS, [("درآمد کارمزد", "259", "161", "0")]))
