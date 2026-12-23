#!/usr/bin/env python3
"""نمایش ستون‌های گزارش و نتیجهٔ TTM برای تطبیق دستی با صفحهٔ کدال.

اجرا: python scripts/ttm_check.py [نماد]
"""
from __future__ import annotations

import sys

import alinvest_codal as cp
from alinvest_codal.checks import column_layout


def main(symbol: str) -> int:
    reports = cp.income_statement(symbol, consolidated=False, max_reports=1, progress=False)
    if not reports:
        print("گزارشی پیدا نشد")
        return 1
    report = reports[0]
    print(report.title.strip())
    print(f"TracingNo={report.tracing_no} | پایان دوره={report.period_end} | period={report.raw.get('period')}")
    for seq, column in sorted(column_layout(report.raw).items()):
        print(f"  ستون {seq}: date={column['period']!r} hidden={column['hidden']} header={column['header']}")
    try:
        result = cp.compute_ttm(report)
    except cp.DataSourceError as exc:
        print(f"TTM: {exc}")
        return 1
    print(result.table.to_string(index=False, float_format=lambda v: f"{v:,.0f}"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "فولاد"))
