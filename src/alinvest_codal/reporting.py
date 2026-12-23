"""گزارش‌ساز خروجی — Excel چندشیتی و HTML خودایستا از نتایج اسکرینر/بک‌تست.

- ``export_report_excel``: چند DataFrame در یک فایل Excel با شیت جدا
  (با openpyxl که وابستگی اصلی کتابخانه است).
- ``export_report_html``: یک صفحهٔ HTML خودایستا (بدون فایل خارجی) با
  جدول‌ها و آمار خلاصه؛ برای باز کردن در مرورگر یا اشتراک‌گذاری.

هر دو تابع فقط داده‌ای را که شما می‌دهید می‌نویسند؛ هیچ داده‌ای ساخته
یا از شبکه گرفته نمی‌شود.
"""
from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import pandas as pd

__all__ = ["export_report_excel", "export_report_html"]


def _safe_sheet(name: str, used: set[str]) -> str:
    clean = "".join(ch for ch in str(name) if ch not in "[]:*?/\\")[:31] or "Sheet"
    candidate, n = clean, 1
    while candidate in used:
        n += 1
        candidate = f"{clean[:28]}_{n}"
    used.add(candidate)
    return candidate


def export_report_excel(frames: dict[str, pd.DataFrame], path: str | Path, *,
                        title: str = "") -> Path:
    """نوشتن چند DataFrame در شیت‌های جدا در یک فایل Excel؛ مسیر فایل برمی‌گردد."""
    if not frames:
        raise ValueError("حداقل یک جدول برای گزارش لازم است")
    out = Path(path).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    used: set[str] = set()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        if title:
            meta = pd.DataFrame([{"title": title}])
            meta.to_excel(writer, sheet_name=_safe_sheet("خلاصه", used), index=False)
        for name, frame in frames.items():
            sheet = _safe_sheet(name, used)
            data = frame if isinstance(frame, pd.DataFrame) else pd.DataFrame(frame)
            data.to_excel(writer, sheet_name=sheet, index=False)
    return out


def _table_html(frame: pd.DataFrame, *, max_rows: int = 200) -> str:
    if frame is None or len(frame) == 0:
        return "<p>داده‌ای نیست.</p>"
    view = frame.head(max_rows)
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in view.columns)
    body_rows = []
    for _, row in view.iterrows():
        cells = "".join(f"<td>{html.escape('' if pd.isna(v) else str(v))}</td>" for v in row.tolist())
        body_rows.append(f"<tr>{cells}</tr>")
    note = f"<p class='note'>نمایش {len(view)} از {len(frame)} ردیف</p>" if len(frame) > max_rows else ""
    return (f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body_rows)}</tbody></table>{note}")


def export_report_html(frames: dict[str, pd.DataFrame], path: str | Path, *,
                       title: str = "گزارش Alinvest-Core",
                       summary: dict[str, Any] | None = None) -> Path:
    """نوشتن یک صفحهٔ HTML خودایستا از چند جدول و خلاصهٔ آماری؛ مسیر برمی‌گردد."""
    out = Path(path).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    summary_html = ""
    if summary:
        items = "".join(
            f"<div class='stat'><span>{html.escape(str(k))}</span><strong>{html.escape(str(v))}</strong></div>"
            for k, v in summary.items()
        )
        summary_html = f"<section class='stats'>{items}</section>"
    sections = "".join(
        f"<section><h2>{html.escape(str(name))}</h2>{_table_html(frame)}</section>"
        for name, frame in frames.items()
    )
    page = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
body{{font-family:Tahoma,sans-serif;background:#0f172a;color:#e2e8f0;margin:24px}}
h1{{color:#38bdf8}} h2{{color:#7dd3fc;margin-top:28px}}
table{{border-collapse:collapse;width:100%;background:#1e293b}}
th,td{{border:1px solid #334155;padding:6px 10px;text-align:right;font-size:13px}}
th{{background:#0ea5e9;color:#fff}}
.stats{{display:flex;gap:12px;flex-wrap:wrap}}
.stat{{background:#1e293b;border:1px solid #334155;border-radius:8px;padding:10px 16px}}
.stat span{{display:block;color:#94a3b8;font-size:12px}}
.note{{color:#94a3b8;font-size:12px}}
</style></head><body>
<h1>{html.escape(title)}</h1>
{summary_html}
{sections}
</body></html>"""
    out.write_text(page, encoding="utf-8")
    return out
