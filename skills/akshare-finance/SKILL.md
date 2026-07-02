---
name: akshare-finance
description: AKShare财经数据接口库封装，提供股票、期货、期权、基金、外汇、债券、指数、加密货币等金融产品的基本面数据、实时和历史行情数据、衍生数据。
metadata:
  {
    "openclaw":
      {
        "emoji": "📈",
        "requires": { "pip": ["akshare>=1.12", "pandas>=1.5"] },
        "install":
          [
            {
              "id": "pip-install",
              "kind": "pip",
              "packages": ["akshare>=1.12", "pandas>=1.5"],
              "label": "安装AKShare依赖"
            }
          ]
      }
  }
keywords:
  - 股票
  - 财经
  - 行情
  - 加密货币
  - 宏观经济
  - AKShare
---

# AKShare财经数据技能

## 快速开始

```bash
# 安装依赖
pip install akshare pandas
## 安装（关键：环境有PEP 668限制）

```bash
# 方法1：使用uv（推荐，已有uv环境）
uv pip install akshare pandas --system

# 方法2：创建虚拟环境（更稳定）
python3 -m venv /tmp/akshare_env
/tmp/akshare_env/bin/pip install akshare pandas

# 调用时使用venv的python：
# /tmp/akshare_env/bin/python -c "import akshare as ak; ..."
```

> ⚠️ 直接 `pip install` 会因 PEP 668 (externally-managed-environment) 失败

## 核心功能（已验证可用的函数）

### 1. 全球指数（美元指数、恒生指数、深证成指等）

```python
# 美元指数 DXY
df = ak.index_global_hist_em(symbol="美元指数")
# 返回列：日期, 代码, 名称, 今开, 最新价, 最高, 最低, 振幅

# 恒生指数
df = ak.index_global_hist_em(symbol="恒生指数")

# 深证成指
df = ak.index_global_hist_em(symbol="深证成指")

# 全球指数现货列表（含名称映射）
df = ak.index_global_spot_em()
df[df["名称"].str.contains("恒生|美元|上证", na=False)]
```

### 2. HIBOR / SHIBOR 利率

```python
# 1个月 HIBOR（香港银行间拆借利率）
df = ak.macro_china_hk_market_info()
# 返回列：日期, 1W-定价, 2W-定价, 1M-定价, 3M-定价, 6M-定价, 1Y-定价, ON-定价, 2M-定价
# 各期限均有 定价 和 涨跌幅 两列
latest = df.iloc[-1]
# ⚠️ 注意：返回值是纯数字如 "1.7103"，不是 "1.7103%"，无需 rstrip('%')
print(f"1个月HIBOR: {latest['1M-定价']}%")
print(f"  数据日期: {latest['日期']}  （⚠️ 东方财富数据约 ~4 天延迟，今日数据未必实时）")

# 1个月 SHIBOR（上海银行间拆借利率）
df = ak.macro_china_shibor_all()
# 返回列：日期, O/N-定价, O/N-涨跌幅, 1W-定价, 1W-涨跌幅, 1M-定价, 1M-涨跌幅, ...
```

### 3. 外汇汇率（USD/CNY等）

```python
# 外汇即期（190+种货币对）
df = ak.forex_spot_em()
# 关键代码：
#   USDCNYC = 美元人民币中间价
#   USDTHB, USDINR, USDKRW, USDEUR, USDGBP 等
usd_cny = df[df["代码"] == "USDCNYC"]
print(f"USD/CNY中间价: {usd_cny['最新价'].values[0]}")
# ⚠️ 注意：forex_spot_em() 返回行数不固定，USDCNYC 可能只有1行
#   用 iloc[-2] 取"前一日"会报 single positional indexer is out-of-bounds
#   应对：用 index_global_hist_em(symbol="美元指数") 辅助，或用 Binance/Yahoo 修正

# ⚠️ 以下函数不存在或已废弃：
#   forex_usd_cny() ❌
#   currency_convert() ❌（需要API key）
#   currency_latest() ❌（需要API key）
#   currency_pair_map() ❌（返回内部编码，非价格）
```

### 4. 黄金价格

```python
# 上海金基准价（SGE，元/克）
df = ak.spot_golden_benchmark_sge()
# 返回列：交易时间, 晚盘价, 早盘价
latest = df.iloc[-1]
sge_cny = latest['晚盘价']  # 如 915.68 元/克

# 估算国际金价（美元/盎司）：
# 1 troy oz = 31.1035g
# USD/oz ≈ CNY/g × 31.1035 / USD_CNY
usd_cny_rate = 6.8195  # 从 forex_spot_em 获取
usd_oz = sge_cny * 31.1035 / usd_cny_rate
```

### 5. A股指数

```python
# A股实时指数
df = ak.stock_zh_index_spot_em()
# 返回列：序号, 代码, 名称, 最新价, 涨跌幅, 涨跌额, 成交量, 成交额, ...
for name in ["上证指数", "深证成指", "沪深300", "科创50"]:
    row = df[df["名称"] == name]
    if len(row) > 0:
        print(f"{name}: {row['最新价'].values[0]} ({row['涨跌幅'].values[0]:+.2f}%)")
```

### 6. 港股

```python
# 恒生指数历史（已验证可用）
df = ak.index_global_hist_em(symbol="恒生指数")
# ⚠️ stock_hk_index_spot_em() 和 stock_hk_hist() 常报 ConnectionAborted

# 港股主板实时（沪深港通）
df = ak.stock_hsgt_sh_hk_spot_em()
# 返回列：序号, 代码, 名称, 最新价, 涨跌额, 涨跌幅, 今开, 最高, 最低, 昨收, 成交量, 成交额
```

### 7. 加密货币

```python
# 币种列表
crypto_binance_symbols()

# 实时价格
crypto_binance_btc_usdt_spot()

# K线
crypto_binance_btc_usdt_kline(period="daily")
```

## 网络稳定性注意事项

⚠️ **东方财富数据源不稳定**，ConnectionAborted 错误频发。应对策略：
1. **重试机制**：同一函数调用失败后等待1-2秒重试，通常第二次成功
2. **降级方案**：如果 `stock_zh_index_spot_em()` 失败，用 `index_global_hist_em(symbol="上证指数")` 代替
3. **分批获取**：不要在一个代码块中连续调用多个东方财富接口，容易触发断连

## 输出格式

```python
import akshare as ak
df = ak.index_global_hist_em(symbol="美元指数")
latest = df.iloc[-1]
prev = df.iloc[-2]
chg = latest['最新价'] - prev['最新价']
chg_pct = chg / prev['最新价'] * 100
print(f"DXY: {latest['最新价']} ({chg:+.2f}, {chg_pct:+.2f}%)")
```

## 参考文档

- AKShare文档: https://akshare.akfamily.xyz/
- GitHub: https://github.com/akfamily/akshare
