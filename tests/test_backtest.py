import pandas as pd
import pytest

from a_share_quant.backtest import backtest


def test_backtest_runs_and_returns_metrics():
    close = [100 + i * 0.2 for i in range(100)] + [120 - i * 0.5 for i in range(30)]
    frame = pd.DataFrame(
        {"open": close, "close": close},
        index=pd.bdate_range("2024-01-01", periods=len(close)),
    )

    result = backtest(frame, fast=5, slow=10, initial_cash=100_000, fee_bps=3)

    assert result["final_equity"] > 0
    assert len(result["equity_curve"]) == len(frame)
    assert 0 <= result["max_drawdown"] <= 1


def test_invalid_ma_settings_are_rejected():
    frame = pd.DataFrame(
        {"close": range(100)},
        index=pd.bdate_range("2024-01-01", periods=100),
    )

    with pytest.raises(ValueError):
        backtest(frame, fast=10, slow=10)


def test_trade_executes_on_next_trading_day_open():
    close = [100.0] * 10 + [110.0] * 10 + [90.0] * 10
    frame = pd.DataFrame(
        {
            "open": [price + 1.0 for price in close],
            "close": close,
        },
        index=pd.bdate_range("2024-01-01", periods=len(close)),
    )
    frame.loc[frame.index[10], "open"] = 111.0
    frame.loc[frame.index[10], "close"] = 110.0

    result = backtest(frame, fast=3, slow=5, initial_cash=100_000, fee_bps=0)

    assert result["trades"]
    first_buy = next(trade for trade in result["trades"] if trade["side"] == "buy")
    expected_date = frame.index[11]
    assert first_buy["date"] == expected_date
    assert first_buy["price"] == frame.loc[expected_date, "open"]
