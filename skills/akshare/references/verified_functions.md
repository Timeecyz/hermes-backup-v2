# AKShare Verified Working Functions (2026-06)

This file records function signatures and patterns verified working in session. All tests run on hermes-agent venv Python at `/home/agentuser/.hermes/hermes-agent/venv/bin/python3`.

## ✅ Verified Working — Stock / Index Data

```python
import akshare as ak
import time

# 恒生指数日线 (东方财富)
hk = ak.stock_hk_index_daily_em(symbol="HSI")
# returns: date, open, high, low, latest
# 最新: 22833.02 (2026-06-29)

# 沪深300日线
csi300 = ak.stock_zh_index_daily(symbol="sz399300")
# 最新: 4868.22 (2026-06-26)

# 深证成指日线
sz = ak.stock_zh_index_daily(symbol="sz399001")
# 最新: 15782.22 (2026-06-26)

# 创业板指
cyb = ak.stock_zh_index_daily(symbol="sz399006")
# 最新: 4194.21 (2026-06-26)

# 上证指数
sse = ak.stock_zh_index_daily(symbol="sh000001")
```

## ✅ Verified Working — Currency / FX

```python
# 美元指数 DXY (全球指数实时)
global_idx = ak.index_global_spot_em()
dxy = global_idx[global_idx['名称'].str.contains('美元指数', na=False)]
# 最新: 101.33 (-0.04%) (2026-06-29 09:40)
```

## ✅ Verified Working — Interest Rates / HIBOR

```python
# 香港银行间市场利率 (HIBOR系列)
hk_info = ak.macro_china_hk_market_info()
# returns: 日期, 1W-定价, 1W-涨跌幅, 2W-定价, 2W-涨跌幅, 1M-定价, 1M-涨跌幅, ...
# 最新: 1.6806% (1M, 2026-06-25)
```

## ✅ Verified Working — Gold

```python
# SGE黄金基准价格
gold = ak.spot_golden_benchmark_sge()
# returns: 交易时间, 晚盘价, 早盘价
# 最新: 870.36/869.65 (晚/早盘, 2026-06-24) — 注意日期滞后

# 中国外汇储备黄金 (月度)
gold_reserve = ak.macro_china_foreign_exchange_gold()
# returns: 统计时间, 黄金储备(万盎司), 国家外汇储备
```

## ✅ Verified Working — US Rates

```python
# 美联储利率决议
us_rate = ak.macro_bank_usa_interest_rate()
# 最新: 4.5% (2025-07-31)

# 美国国债收益率历史
us_bond = ak.bond_gb_us_sina()
# 最新: 4.371% (10Y, 2026-06-26) — 数据较完整
```

## ❌ Verified NOT Working (Do Not Use)

```python
# 这些函数不存在或签名已变
ak.currency_latest()              # 报错: 'date'
ak.currency_pair_mapping()         # 不存在
ak.currency_convert()             # 签名不对
ak.currency_history(start_date=)   # 用 currency_history(base, date)
ak.currency_boc_sina()           # 返回None，bs4解析失败
ak.currency_boc_safe()            # 报错: '币种' 列不存在
ak.hibor_all()                    # 不存在
ak.hibor_interbank()              # 不存在
ak.interest_rate()                # 报错: 'module' object is not callable
ak.metal_lme()                    # 不存在
ak.metal_realtime()               # 不存在
ak.metal_chinese_foreign_exchange()  # 不存在
ak.cons_gold()                    # 不存在
ak.macro_china_market_interest_rate()  # 不存在
ak.stock_hk_index_spot_em()       # 不存在
ak.stock_hk_index_daily_em(symbol="HHI")  # symbol="HHI"无效
ak.energy_oil_hist(symbol="布伦特原油")  # 签名已变
ak.futures_foreign_commodity_realtime(symbol="GC")  # list index out of range
```

## 🔧 Environment Notes

- venv Python: `/home/agentuser/.hermes/hermes-agent/venv/bin/python3`
- Install: `pip install akshare --break-system-packages`
- Connection resets are common — add `time.sleep(1)` between calls
- Some data sources (新浪港股) are very unstable
- SGE gold data can lag 1-5 days — always check the `交易时间` column

## 📊 Reliable Data Freshness (2026-06)

| 数据 | 东方财富 | 数据延迟 |
|------|---------|---------|
| 恒生指数 | stock_hk_index_daily_em | 1天 |
| 沪深300/A股 | stock_zh_index_daily | 1天 |
| HIBOR | macro_china_hk_market_info | 1-4天 |
| 美元指数 | index_global_spot_em | 实时 |
| SGE黄金 | spot_golden_benchmark_sge | 1-5天 |
| 美债收益率 | bond_gb_us_sina | 1天 |
