from __future__ import annotations

import numpy as np
import pandas as pd

from .backtest import backtest


def main() -> None:
    rng = np.random.default_rng(42)
    dates = pd.bdate_range("2023-01-01", periods=500)
    close = 100 * np.exp(np.cumsum(rng.normal(0.0002, 0.012, len(dates))))
    data = pd.DataFrame(
        {"open": close * rng.uniform(0.995, 1.005, len(dates)), "close": close},
        index=dates,
    )
    result = backtest(data)
    print("合成数据示例")
    print(f"累计收益率: {result['total_return']:.2%}")
    print(f"年化收益率: {result['annualized_return']:.2%}")
    print(f"最大回撤: {result['max_drawdown']:.2%}")
    print(f"夏普比率: {result['sharpe_ratio']:.2f}")
    print(f"交易次数: {len(result['trades'])}")


if __name__ == "__main__":
    main()
