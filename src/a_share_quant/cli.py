from __future__ import annotations

import argparse

from .backtest import backtest
from .data import load_akshare, load_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="A-share moving-average backtest")
    parser.add_argument("--symbol", default="600519")
    parser.add_argument("--source", choices=("akshare", "csv"))
    parser.add_argument("--csv")
    parser.add_argument("--start", default="20200101")
    parser.add_argument("--end", default="20241231")
    parser.add_argument("--fast", type=int, default=20)
    parser.add_argument("--slow", type=int, default=60)
    parser.add_argument("--fee-bps", type=float, default=3.0)
    parser.add_argument("--cash", type=float, default=100_000.0)
    args = parser.parse_args()

    source = args.source or ("csv" if args.csv else "akshare")
    try:
        data = load_csv(args.csv) if source == "csv" else load_akshare(args.symbol, args.start, args.end)
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    result = backtest(data, args.fast, args.slow, args.cash, args.fee_bps)

    print(f"策略区间: {data.index.min().date()} 至 {data.index.max().date()}")
    print(f"初始资金: {result['initial_cash']:,.2f}")
    print(f"最终权益: {result['final_equity']:,.2f}")
    print(f"累计收益率: {result['total_return']:.2%}")
    print(f"年化收益率: {result['annualized_return']:.2%}")
    print(f"最大回撤: {result['max_drawdown']:.2%}")
    print(f"夏普比率: {result['sharpe_ratio']:.2f}")
    print(f"交易次数: {len(result['trades'])}")


if __name__ == "__main__":
    main()
