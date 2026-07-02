---
name: global-commodity-today
description: 全球大宗商品行情简报工具，支持查询伦敦金、伦敦银、伦敦铜、纽约铂、布伦特原油的当前价格和当日涨跌幅，生成简洁的行情简报。基于akshare获取实时数据。
---

# Global Commodity Today Skill

全球大宗商品行情简报工具，快速获取贵金属与原油的实时价格与涨跌幅。

## When to Use

当用户请求以下操作时调用此skill：
- 查询伦敦金（XAU）、伦敦银（XAG）、伦敦铜、纽约铂的当前价格
- 查询布伦特原油的当前价格
- 获取贵金属/原油的当日涨跌幅
- 生成大宗商品行情简报
- 了解当日贵金属和原油市场概况

## Prerequisites
## ⚠️ CRITICAL: Python Environment
- **akshare 必须安装在 hermes-agent venv 中**，不能用系统 Python
- terminal 调用时用: `/home/agentuser/.hermes/hermes-agent/venv/bin/python3`
- execute_code sandbox 可能没有 akshare，先用 terminal 测试

## Installation

```bash
/home/agentuser/.hermes/hermes-agent/venv/bin/pip install akshare --quiet --break-system-packages
```
> ⚠️ 直接 `pip install` 会因 PEP 668 失败

## Supported Commodities

## Supported Commodities

| 品种 | AKShare接口 | 单位 | 说明 |
|------|-------------|------|------|
| 黄金(SGE) | `ak.spot_golden_benchmark_sge()` | 元/克 | 上海金基准价；最新数据可能滞后1-3天 |
| 白银(SGE) | `spot_silver_benchmark_sge()` ⚠️ | 元/克 | 需验证函数名，可能已更名 |
| 布伦特原油 | ❌ 无直接接口 | — | 建议跳过或用浏览器访问 BOC/Macrotrends |
| 伦敦金/银 | ❌ 无直接接口 | — | 参考 SGE 数据 |

### ⚠️ 已知失效函数（不要用）
- `forex_spot_em()` — 已失效
- `spot_silver_benchmark_sge()` — 可能不存在，调用前验证
- `energy_oil_hist(symbol="布伦特原油")` — 签名已变

### 黄金换算公式

```python
import akshare as ak

df = ak.spot_golden_benchmark_sge()
sge_cny = df.iloc[-1]['晚盘价']   # 元/克，如 870.36（最新2026-06-24）

# USD/CNY 暂无可靠实时接口，建议标注"请查询 xe.com"
# 旧参考汇率: 约7.25-7.30 区间
```

## Workflow 1: Quick Briefing (快速行情简报)

### Step 1: Fetch Data

```python
import akshare as ak

# 黄金 (SGE上海金基准)
df_gold = ak.spot_golden_benchmark_sge()
gold_price = df_gold.iloc[-1]['晚盘价']  # 元/克（最新日期需核验）
gold_date = df_gold.iloc[-1]['交易时间']

# USD/CNY — 暂无可用实时接口，标注请用户查询
# 建议: 登录 xe.com 或中国银行官网查实时汇率
```

### Step 2: Present Briefing Report

输出格式示例：

```
📊 大宗商品行情简报 [日期]

| 品种 | 最新价 | 涨跌幅 |
|------|--------|--------|
| 🟡 黄金(SGE) | 915.68 元/克 | — |
| ⚪ 白银(SGE) | — 元/克 | — |
| 🛢️ 布伦特原油 | 参考：xx美元/桶 | — |

> 估算国际金价：约 $4,176/盎司（基于SGE 915.68元/克 ÷ USD/CNY 6.8195）
```

---

---

## Error Handling

### 网络错误
如果数据获取失败，提示用户：
1. 检查网络连接
2. 稍后重试（可能是接口限流）
3. 部分品种可能因交易时间未到而无数据

### 非交易时间
- 贵金属和原油均为全球交易品种，几乎24小时可获取行情
- 周末和节假日可能只能获取上一交易日的收盘数据
- 脚本会自动标注数据时间，方便用户判断时效性

### 数据异常
- 如果某个品种获取失败，不影响其他品种的显示
- 失败品种会标注"数据获取失败"

---

## Best Practices

1. **数据时效性**：显示的价格为最近可获取的行情数据，需注意数据时间
2. **汇率换算**：所有价格均以美元计价，如需人民币价格可提示用户参考当日汇率
3. **投资建议**：所有数据仅供参考，不构成投资建议
4. **使用频率**：建议间隔至少1分钟以上再次获取，避免接口限流

## Important Notes

- 本工具仅提供公开市场数据查询功能
- 数据来源为akshare聚合的公开行情接口
- 不同交易所的报价可能略有差异，以实际交易平台为准
- 涨跌幅基于前一交易日收盘价计算
