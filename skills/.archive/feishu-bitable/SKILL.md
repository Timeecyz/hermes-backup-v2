---
name: feishu-bitable
description: 飞书多维表格（Bitable） CRUD 操作。当蛮子说"飞书表格"、"录入客户"、"查飞书表"、"写入飞书"时触发。
version: "1.0.0"
credentials:
  - name: FEISHU_APP_ID
    description: 飞书应用 App ID（已在 ~/.hermes/.env）
  - name: FEISHU_APP_SECRET
    description: 飞书应用 App Secret（已在 ~/.hermes/.env）
---

# feishu-bitable

**触发词：** 飞书表格、录入客户、查飞书表、写入飞书、飞书多维表格、客户总表

## 凭证速查

| 字段 | 值 |
|------|-----|
| App ID | `cli_aa9abc638cf91bb4` |
| App Secret | `2anV19EgpXL3r14ITxgoug2yatBn2eut` |
| 客户总表 token | `WXghb4GgCa1NO1sydjIcNCpZn2g` |
| 客户总表 table_id | `tblSroifTqF6xJ6w` |

## API 认证

飞书 Bitable API 用 **tenant_access_token**，通过 `POST /open-apis/auth/v3/tenant_access_token/internal` 获取。

```python
import requests
r = requests.post(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    json={"app_id": "cli_aa9abc638cf91bb4", "app_secret": "2anV19EgpXL3r14ITxgoug2yatBn2eut"}
)
token = r.json()['tenant_access_token']
```

**注意：`tenant_access_token` 有效期 2 小时，每次调用前重新获取。**

## 核心操作

### 1. 列出数据库中的所有表

```python
r = requests.get(
    f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables",
    headers={"Authorization": f"Bearer {token}"}
)
tables = r.json()['data']['items']
for t in tables:
    print(f"{t['name']} → {t['table_id']}")
```

### 2. 查询表字段（field_id + field_type）

```python
r = requests.get(
    f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/fields",
    headers={"Authorization": f"Bearer {token}"}
)
for f in r.json()['data']['items']:
    print(f"{f['field_name']} | Type:{f['type']} | ID:{f['field_id']}")
```

常用 field_type：
- `1` = 文本（text）
- `2` = 数字
- `3` = 单选/多选（single/multi select）
- `4` = 多选（multi select）
- `5` = 日期（Unix 毫秒时间戳）
- `17` = 复选框（checkbox）
- `20` = 关联记录
- `21` = 成员

### 3. 批量新增记录（batch_create）

**注意：日期字段（type=5）不能在 batch_create 中写入，会报 `DatetimeFieldConvFail`。**

```python
# 正确：不含日期字段的记录
records = [{"fields": {
    "昵称": "张三",
    "客户来源": "弱连接",
    "意向状态": "资源储备",  # 单选直接用字符串
    "备注": "备注内容",
}} for item in items]

r = requests.post(
    f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/batch_create",
    json={"records": records},
    headers={"Authorization": f"Bearer {token}"}
)
print(r.json()['code'], r.json()['msg'])  # code=0 成功
```

### 4. 单条更新记录（含日期字段）

**日期字段必须用单条 `PUT /records/{record_id}` 接口，`batch_update` 对日期字段无效。**

```python
import time
from datetime import datetime

ts = int(datetime.strptime("2026-06-19", "%Y-%m-%d").timestamp() * 1000)

r = requests.put(
    f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/{RECORD_ID}",
    json={"fields": {"最近一次联系时间": ts}},
    headers={"Authorization": f"Bearer {token}"}
)
print(r.json()['code'])  # code=0 成功
```

**批量更新日期字段必须逐条调用，每条间隔 ≥0.2 秒防止频率限制。**

### 5. 删除记录（单条）

```python
r = requests.delete(
    f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/{RECORD_ID}",
    headers={"Authorization": f"Bearer {token}"}
)
```

## 关键坑

| 坑 | 原因 | 解法 |
|----|------|------|
| `DatetimeFieldConvFail` | batch_create 不支持日期字段 | 日期字段在创建后单独用 PUT 单条更新 |
| `RecordIdNotFound` | 批量更新时报 record_id 找不到 | 用单条 `PUT /records/{record_id}` 代替 `batch_update` |
| 日期字段写入后显示 None | 日期字段 type=5 需毫秒时间戳，非 ISO 字符串 | `int(datetime.strptime("2026-06-19", "%Y-%m-%d").timestamp() * 1000)` |
| 找不到记录时反复重试 | 行为错误 | **直接新建，不要花时间追旧记录**（蛮子确认的工作流） |

## 工作流原则

1. **先查询再写入**：先了解表结构（字段名+field_id），再构建 records 列表
2. **新建优先于更新**：如果查询困难或记录不存在，直接新建，不要花时间追旧记录
3. **日期字段单独处理**：先 batch_create（无日期），再逐条 PUT 补充日期
4. **每次操作后验证**：写入后用查询接口确认记录数和数据正确性

## 相关技能

- `working-playbook`：蛮子协作工作流，客户数据同步
- `feishu-calendar`：飞书日历读写（共用同一套 App ID/Secret 认证）
