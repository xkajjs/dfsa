from __future__ import annotations

import pandas as pd


def backtest(
    data: pd.DataFrame,
    fast: int = 20,
    slow: int = 60,
    initial_cash: float = 100_000.0,
    fee_bps: float = 3.0,
) -> dict:
    """Run a simple moving-average crossover backtest."""
    if fast <= 0 or slow <= 0 or fast >= slow:
        raise ValueError("fast and slow must be positive, and fast must be smaller than slow")

    frame = data.copy().sort_index()
    required = {"close"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"missing required columns: {sorted(missing)}")
    if len(frame) < slow:
        raise ValueError(f"need at least {slow} rows")

    frame["fast_ma"] = frame["close"].rolling(fast).mean()
    frame["slow_ma"] = frame["close"].rolling(slow).mean()
    frame["signal"] = (
        (frame["fast_ma"] > frame["slow_ma"])
        & (frame["fast_ma"].shift(1) <= frame["slow_ma"].shift(1))
    ).astype(int)
    frame["exit"] = (
        (frame["fast_ma"] < frame["slow_ma"])
        & (frame["fast_ma"].shift(1) >= frame["slow_ma"].shift(1))
    ).astype(int)

    cash = float(initial_cash)
    shares = 0.0
    fee_rate = fee_bps / 10_000.0
    equity_curve = []
    trades = []
    pending_action = None

    for date, row in frame.iterrows():
        execution_price = float(row["open"]) if "open" in frame.columns and pd.notna(row["open"]) else float(row["close"])

        if pending_action == "buy" and shares == 0:
            affordable = cash / (execution_price * (1 + fee_rate))
            shares = affordable
            cost = shares * execution_price
            cash -= cost + cost * fee_rate
            trades.append({"date": date, "side": "buy", "price": execution_price, "shares": shares})
        elif pending_action == "sell" and shares > 0:
            proceeds = shares * execution_price
            cash += proceeds - proceeds * fee_rate
            trades.append({"date": date, "side": "sell", "price": execution_price, "shares": shares})
            shares = 0.0
        pending_action = None

        if row["signal"] == 1 and shares == 0:
            pending_action = "buy"
        elif row["exit"] == 1 and shares > 0:
            pending_action = "sell'

        equity = cash + shares * float(row["close"])
        equity_curve.append(equity)

    final_equity = equity_curve[-1]
    returns = pd.Series(equity_curve, index=frame.index).pct_change().dropna()
    total_return = final_equity / initial_cash - 1
    annualized = (1 + total_return) ** (252 / len(frame)) - 1 if len(frame) else 0.0
    max_drawdown = 0.0
    peak = 0.0
    for value in equity_curve:
        peak = max(peak, value)
        if peak:
            max_drawdown = max(max_drawdown, (peak - value) / peak)
    sharpe = (returns.mean() / returns.std() * (252 ** 0.5)) if len(returns) and returns.std() else 0.0

    return {
        "initial_cash": initial_cash,
        "final_equity": final_equity,
        "total_return": total_return,
        "annualized_return": annualized,
        "max_drawdown": max_drawdown,
        "sharpe_ratio": sharpe,
        "trades": trades,
        "frame": frame,
        "equity_curve": pd.Series(equity_curve, index=frame.index),
    }
