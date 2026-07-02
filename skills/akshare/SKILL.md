---
name: akshare
description: Fetch Chinese stock market data (A-shares, Hong Kong stocks, futures, funds, macroeconomic indicators) using AKShare library. Use when you need to get real-time or historical financial data from Chinese markets, including stock prices, trading volumes, financial statements, fund data, futures data, or macroeconomic statistics. Supports daily/weekly/monthly K-line data, stock fundamentals, market indices, and more. No API key required - completely free.
---

# AKShare - Chinese Financial Data

AKShare is a free, open-source Python library for accessing Chinese financial market data.

## Quick Start

```python
import akshare as ak

# Get A-share real-time quotes
stock_spot = ak.stock_zh_a_spot_em()

# Get historical K-line data (with forward adjustment)
df = ak.stock_zh_a_hist(symbol="000001", period="daily", 
                        start_date="20200101", end_date="20231231", 
                        adjust="qfq")
```

## Core Functions

### Stock Data

**Real-time quotes:**
```python
# All A-shares (东方财富)
ak.stock_zh_a_spot_em()

# Individual stock info
ak.stock_individual_info_em(symbol="000001")
```

**Historical data (use these exact signatures — many docs are wrong):**
```python
# A股指数日线 (symbol WITHOUT exchange prefix)
ak.stock_zh_index_daily(symbol="sz399300")   # 沪深300
ak.stock_zh_index_daily(symbol="sz399001")   # 深证成指
ak.stock_zh_index_daily(symbol="sz399006")   # 创业板指
ak.stock_zh_index_daily(symbol="sh000001")   # 上证指数

# 港股指数日线 (symbol with "hk" prefix)
ak.stock_hk_index_daily_em(symbol="HSI")     # 恒生指数 ✅ WORKING
# Note: stock_zh_index_daily() takes start_date/end_date via kwargs internally
# but the signature varies by function — test before use
```

**⚠️ COMMON ERRORS — Do NOT use these signatures (they are broken/outdated):**
- `ak.stock_zh_index_daily(symbol="000300")` ← wrong code format
- `ak.stock_hk_index_daily_em(symbol="HHI")` ← wrong symbol for 国企指数
- `ak.stock_hk_index_spot_em()` ← function may not exist, use index_realtime
- `ak.currency_history(start_date=...)` ← use `currency_history(base, date, symbols)`
- `ak.currency_convert(symbol=...)` ← use `currency_history()` for historical rates

### Index Real-Time Data

```python
# A股指数实时行情
ak.stock_zh_index_spot_em()           # 沪深主要指数实时

# 港股指数实时 (东方财富)
ak.stock_hk_index_spot_em()            # 恒生指数系列

# 全球指数实时 (东方财富) — includes 美元指数
ak.index_global_spot_em()              # ✅ Returns DXY at code "UDI"
```

### Currency & FX

```python
# 美元指数 DXY (全球指数实时)
global_idx = ak.index_global_spot_em()
dxy = global_idx[global_idx['名称'].str.contains('美元指数', na=False)]

# 汇率 — 中国银行外汇牌价 (不稳定，经常404)
# Try these, may fail:
ak.currency_boc_sina()      # 新浪中国银行牌价
ak.currency_boc_safe()      # 中国银行安全版
```

### Fund Data

```python
# Fund rankings
ak.fund_open_fund_rank_em(symbol="全部")

# Fund net value history
ak.fund_open_fund_info_em(fund="000001", indicator="单位净值走势")

# ETF real-time quotes
ak.fund_etf_spot_em()
```

### Futures Data

```python
# Futures real-time quotes
ak.futures_zh_spot(symbol="主力合约")

# Futures historical data
ak.futures_zh_daily_sina(symbol="CU0", start_date="20230101", end_date="20231231")
```

### Macroeconomic Data

```python
# GDP
ak.macro_china_gdp()

# CPI
ak.macro_china_cpi()

# PMI
ak.macro_china_pmi()

# Money supply
ak.macro_china_money_supply()

# ✅ 香港银行间市场利率（HIBOR系列）— WORKING
ak.macro_china_hk_market_info()     # 返回: 日期, 1W/2W/1M/3M/6M/1Y/ON/2M 拆息定价及涨跌幅

# ✅ 中国外汇储备黄金
ak.macro_china_foreign_exchange_gold()   # 月度黄金储备(万盎司) + 外汇储备

# ✅ SGE黄金基准价格（上海金）
ak.spot_golden_benchmark_sge()      # 早盘价/晚盘价，最新日期需核验

# ✅ 美国国债收益率
ak.bond_gb_us_sina()               # 历史美债收益率日线

# ✅ 美国利率决议
ak.macro_bank_usa_interest_rate()   # 美联储利率决议报告

# ✅ 中国国债收益率曲线(中债)
ak.bond_china_yield()              # 国债收益率曲线(3M~30Y)，注意数据可能有延迟
```

### HK Exchange & Rates (Working Functions)

```python
# 恒生指数日线 ✅ WORKING
ak.stock_hk_index_daily_em(symbol="HSI")  # returns: date, open, high, low, latest

# 沪深300 ✅ WORKING
ak.stock_zh_index_daily(symbol="sz399300")

# 深证成指 ✅ WORKING
ak.stock_zh_index_daily(symbol="sz399001")

# 创业板 ✅ WORKING
ak.stock_zh_index_daily(symbol="sz399006")
```

## Important Notes

### ⚠️ CRITICAL: Python Environment
- **akshare is installed in the hermes-agent venv, NOT the system Python**
- Use this path for terminal commands: `/home/agentuser/.hermes/hermes-agent/venv/bin/python3`
- For execute_code tool: sandbox may use different Python — verify `import akshare` works, or install: `pip install akshare --break-system-packages` then retry
- execute_code sandbox may not have akshare — use terminal() with the venv python instead

### Installation
```bash
/home/agentuser/.hermes/hermes-agent/venv/bin/pip install akshare --quiet --break-system-packages
```

### Rate Limiting
- AKShare scrapes public websites — add delays between requests
- Recommended: `time.sleep(1)` between calls
- Batch downloads may trigger rate limits or connection resets

### Data Quality
- Free data may have occasional gaps or errors
- For production use, consider Tushare Pro (paid)
- Always validate critical data
- HIBOR and FX data can be stale — check dates on returned data

### Stock Code Format
- Use 6-digit code without exchange prefix: `"000001"` not `"sz000001"`
- Index codes need prefix: `"sh000001"`, `"sz399001"`
- 港股指数: `"HSI"` (恒生), NOT `"hkHSI"` for stock_hk_index_daily_em

### Common Pitfalls Discovered
- `stock_hk_index_spot_em()` does NOT exist — use `stock_hk_index_daily_em(symbol="HSI")` for daily
- `currency_history(symbol=...)` → wrong, use `currency_history(base="USD", date="2023-02-03")` for a single date
- `currency_convert()` → does not work as expected for FX rates
- `energy_oil_hist(symbol="布伦特原油")` → wrong signature, check docs
- `macro_cons_gold()` returns gold reserve data (in tons), not price — check column names
- Some data sources (新浪港股) are unstable — if connection resets, retry or skip

## Common Patterns

**Get multiple stocks:**
```python
import time

stocks = ["000001", "600519", "000858"]
data = {}

for code in stocks:
    data[code] = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
    time.sleep(1)  # Avoid rate limiting
```

**Calculate returns:**
```python
df = ak.stock_zh_a_hist(symbol="000001", period="daily", adjust="qfq")
df['日收益率'] = df['收盘'].pct_change() * 100
total_return = ((df['收盘'].iloc[-1] / df['收盘'].iloc[0]) - 1) * 100
```

## Resources

- **Installation**: `pip install akshare --upgrade`
- **Official docs**: https://akshare.akfamily.xyz/
- **GitHub**: https://github.com/akfamily/akshare
- **Verified function list**: See `references/verified_functions.md` — contains tested function signatures, known broken functions, and data freshness notes (regularly updated from sessions)

## When to Use

Use AKShare when:
- Getting Chinese market data (A-shares, Hong Kong, futures)
- No budget for paid data services
- Prototyping or learning quantitative strategies
- Need macroeconomic indicators

Consider alternatives when:
- Need guaranteed data stability (use Tushare Pro)
- High-frequency trading (use professional data feeds)
- Need real-time tick data (use broker APIs)
