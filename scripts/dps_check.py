#!/usr/bin/env python3
"""نمایش DPS نمادها برای تطبیق دستی با اطلاعیهٔ مجمع در کدال.

اجرا: python scripts/dps_check.py فولاد فملی
"""
from __future__ import annotations

import sys

from alinvest_codal import tsetmc
from alinvest_codal.exceptions import CodalError


def main(symbols: list[str]) -> int:
    failures = 0
    columns = ["fiscal_year_end", "jdate", "dps_after_tax", "eps", "tracing_no"]
    for symbol in symbols:
        print(f"== {symbol}")
        try:
            print(tsetmc.get_dps(symbol)[columns].to_string(index=False))
        except CodalError as exc:
            failures += 1
            print(f"{type(exc).__name__}: {exc}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["فولاد", "فملی"]))
