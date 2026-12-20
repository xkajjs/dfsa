from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_csv(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "date" not in frame.columns or "close" not in frame.columns:
        raise ValueError("CSV must contain date and close columns")
    frame["date"] = pd.to_datetime(frame["date"])
    return frame.set_index("date").sort_index()


def load_akshare(symbol: str, start: str, end: str) -> pd.DataFrame:
    import akshare as ak

    try:
        frame = ak.stock_zh_a_hist_em(
            symbol=symbol,
            period="daily",
            start_date=start,
            end_date=end,
            adjust="qfq",
        )
    except Exception as exc:
        raise RuntimeError(
            "无法连接到数据源，请检查网络或改用 --source csv 加载本地数据"
        ) from exc
    if frame is None or frame.empty:
        raise ValueError(f"no data returned for {symbol}")

    rename = {
        "日期": "date",
        "开盘": "open",
        "最高": "high",
        "最低": "low",
        "收盘": "close",
        "成交量": "volume",
    }
    frame = frame.rename(columns=rename)
    frame["date"] = pd.to_datetime(frame["date"])
    numeric = [column for column in ("open", "high", "low", "close", "volume") if column in frame.columns]
    frame[numeric] = frame[numeric].apply(pd.to_numeric, errors="coerce")
    return frame.set_index("date").sort_index()
