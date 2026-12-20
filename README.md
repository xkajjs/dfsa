# A 股量化入门项目

一个可运行的双均线回测项目。支持从 CSV 读取数据，或通过 AkShare 下载个股日线数据。

## 安装

```bash
cd /root/a-share-quant
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

## 一键示例

```bash
.venv/bin/python -m a_share_quant.demo
```

示例使用本地合成数据，不依赖网络。

## 回测真实 A 股数据

```bash
.venv/bin/python -m a_share_quant.cli --symbol 600519 --source akshare --start 20200101 --end 20241231
```

命令支持可选参数：

- `--fast`：快速均线周期，默认 20
- `--slow`：慢速均线周期，默认 60
- `--fee-bps`：单边手续费（基点），默认 3
- `--cash`：初始资金，默认 100000
- `--csv`：使用本地 CSV 时的数据文件路径

使用本地 CSV 示例：

```bash
.venv/bin/python -m a_share_quant.cli --csv data.csv --start 2024-01-01 --end 2024-12-31
```

CSV 至少需要 `date` 和 `close` 列，也可包含 `open`、`high`、`low`、`volume`。

## 策略说明

价格收盘价上穿快速均线且慢速均线趋势向上时买入；下穿快速均线时卖出。交易在下一交易日开盘价执行，若无 `open` 列则使用收盘价。

该项目仅用于研究和教学，不构成投资建议。
