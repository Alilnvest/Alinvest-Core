"""زبان فیلتر امن روی جدول بازار. هیچ کدی اجرا نمی‌شود.

مجاز: نام ستون‌ها، عدد، ``and or not``، مقایسه و ``+ - * /``.
نمادی که در یکی از ستون‌های به‌کاررفته داده ندارد، در نتیجه نمی‌آید.
"""
from __future__ import annotations

import ast
import operator

import pandas as pd

ALIASES = {
    "صف_خرید": "buy_queue", "صف_فروش": "sell_queue", "ارزش_صف": "queue_value",
    "درصد": "change_pct", "درصد_پایانی": "close_change_pct", "حجم": "volume",
    "ارزش": "value", "قیمت": "last_price", "پایانی": "adj_close",
    "قدرت_خریدار": "buyer_power", "ورود_پول": "net_real_value",
    "ارزش_بازار": "market_cap",
}
CONSTANTS = {"هزار": 1e3, "میلیون": 1e6, "میلیارد": 1e9}
_COMPARE = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt,
            ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne}
_MATH = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
         ast.Div: operator.truediv}


class FilterError(ValueError):
    """عبارت فیلتر نامعتبر است."""


def _parse(expression: str) -> ast.expr:
    if not expression or len(expression) > 500:
        raise FilterError("عبارت فیلتر خالی یا بیش از ۵۰۰ نویسه است")
    try:
        return ast.parse(expression, mode="eval").body
    except (SyntaxError, ValueError, RecursionError) as exc:
        raise FilterError(f"نحو عبارت درست نیست: {expression}") from exc


def used_columns(expression: str) -> set[str]:
    """ستون‌هایی که عبارت به آن‌ها نیاز دارد."""
    names = {n.id for n in ast.walk(_parse(expression)) if isinstance(n, ast.Name)}
    return {ALIASES.get(n, n) for n in names if n not in CONSTANTS}


def filter_market(market: pd.DataFrame, expression: str) -> pd.DataFrame:
    """ردیف‌هایی از ``market`` که عبارت برایشان درست است."""
    tree = _parse(expression)
    columns = used_columns(expression)
    unknown = columns - set(market.columns)
    if unknown:
        raise FilterError(f"ستون ناشناخته: {', '.join(sorted(unknown))}")

    def boolean(node: ast.expr) -> pd.Series:
        value = run(node)
        if not isinstance(value, pd.Series) or value.dtype != bool:
            raise FilterError("دو طرف and/or/not باید شرط باشند")
        return value

    def run(node: ast.expr):
        if isinstance(node, ast.BoolOp):
            join = operator.and_ if isinstance(node.op, ast.And) else operator.or_
            result = boolean(node.values[0])
            for item in node.values[1:]:
                result = join(result, boolean(item))
            return result
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return ~boolean(node.operand)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -run(node.operand)
        if isinstance(node, ast.Compare):
            left, result = run(node.left), None
            for op, item in zip(node.ops, node.comparators):
                if type(op) not in _COMPARE:
                    raise FilterError("این مقایسه پشتیبانی نمی‌شود")
                right = run(item)
                part = _COMPARE[type(op)](left, right)
                result, left = (part if result is None else result & part), right
            return result
        if isinstance(node, ast.BinOp) and type(node.op) in _MATH:
            return _MATH[type(node.op)](run(node.left), run(node.right))
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            series = market[ALIASES.get(node.id, node.id)]
            return series if series.dtype == bool else pd.to_numeric(series, errors="coerce")
        raise FilterError("فقط نام ستون، عدد، مقایسه، and/or/not و + - * / مجاز است")

    mask = boolean(tree)
    if columns:
        mask &= market[sorted(columns)].notna().all(axis=1)
    return market[mask]


def screen(expression: str, *, symbols=None, use_cache: bool = True) -> pd.DataFrame:
    """گرفتن نمای زنده و اعمال فیلتر در یک گام."""
    from .live import live_market

    needs_clients = bool(used_columns(expression) & {"buyer_power", "net_real_value"})
    if needs_clients and symbols is None:
        raise FilterError("برای قدرت خریدار یا ورود پول، فهرست symbols (دیده‌بان) بدهید")
    market = live_market(symbols=symbols, client_types=needs_clients, use_cache=use_cache)
    return filter_market(market, expression)


__all__ = ["FilterError", "filter_market", "used_columns", "screen"]
