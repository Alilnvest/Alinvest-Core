import importlib

import pandas as pd
import pytest

import alinvest
from alinvest import backtest, holdings


def test_old_name_is_the_same_library():
    import alinvest_codal
    from alinvest_codal.exceptions import CodalError

    assert importlib.import_module("alinvest_codal.tsetmc") is alinvest.tsetmc
    assert CodalError is alinvest.CodalError
    assert alinvest_codal.symbol_summary is alinvest.symbol_summary
    assert alinvest_codal.__version__ == alinvest.__version__
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("alinvest_codal.nothing")


def test_portfolio_average_cost_bonus_and_dividend(tmp_path):
    mine = holdings.Holdings()
    mine.add("buy", "فولاد", 100, 10, fee=100)
    mine.add("buy", "فولاد", 100, 12)
    mine.add("sell", "فولاد", 50, 20, fee=50)
    mine.add("bonus", "فولاد", 50)
    mine.add("dividend", "فولاد", price=300)
    row = mine.positions({"فولاد": 15}).iloc[0]
    assert (row["quantity"], row["cost"], row["realized"], row["dividends"]) == (200, 1725, 375, 300)
    assert row["value"] == 3000 and row["weight_pct"] == 100
    mine.save(tmp_path / "p.json")
    assert holdings.Holdings.load(tmp_path / "p.json").trades == mine.trades


def test_portfolio_rejects_bad_trades_and_missing_price():
    mine = holdings.Holdings()
    mine.add("buy", "فولاد", 10, 1)
    for bad in (("sell", "فولاد", 11, 1), ("gift", "فولاد", 1, 1), ("buy", "فولاد", -1, 1)):
        with pytest.raises(ValueError):
            mine.add(*bad)
    assert mine.summary({})["value"] is None


def test_slippage_worsens_both_sides():
    data = pd.DataFrame({"date": range(4), "open": [100.0] * 4})
    signals = pd.Series([1, -1, 0, 0])
    flat = backtest.run_backtest(data, signals, config=backtest.BacktestConfig(fee_pct=0))
    slipped = backtest.run_backtest(
        data, signals, config=backtest.BacktestConfig(fee_pct=0, slippage_pct=0.01))
    assert flat.stats["total_return_pct"] == 0 and slipped.stats["total_return_pct"] < -1.9
    with pytest.raises(ValueError):
        backtest.BacktestConfig(slippage_pct=1)


def test_monte_carlo_is_reproducible():
    rows = []
    for sell in (110, 90, 120, 95, 105):
        rows += [{"action": "BUY", "value": 100.0, "fee": 0.0},
                 {"action": "SELL", "value": float(sell), "fee": 0.0}]
    result = backtest.BacktestResult(trades=pd.DataFrame(rows))
    first = backtest.monte_carlo(result, runs=200, seed=1)
    assert first == backtest.monte_carlo(result, runs=200, seed=1)
    assert first["trades"] == 5 and first["return_pct_p5"] <= first["return_pct_p95"]
    with pytest.raises(ValueError):
        backtest.monte_carlo(backtest.BacktestResult(trades=pd.DataFrame(rows[:4])))
