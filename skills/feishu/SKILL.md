---
name: feishu
description: 飞书（Lark）全套 API 操作 — 日历、多维表格（Bitable）、文档、消息。当蛮子说"飞书"、"飞书日历"、"飞书表格"、"写入飞书"时触发。
version: 1.0.0
credentials:
  - name: FEISHU_APP_ID
    description: 飞书应用 App ID（已在 ~/.hermes/.env）
  - name: FEISHU_APP_SECRET
    description: 飞书应用 App Secret（已在 ~/.hermes/.env）
metadata:
  hermes:
    tags: [feishu, lark, 飞书, 日历, bitable, 多维表格, 文档, 消息]
    related_skills: [feishu-calendar, feishu-bitable]
---

# 飞书（Lark）API 全技能

## 凭证速查（已配置，无需再问）

| 字段 | 值 |
|------|-----|
| App ID | `cli_aa9abc638cf91bb4` |
| App Secret | `2anV19EgpXL3r14ITxgoug2yatBn2eut` |
|蛮子日历 ID | `feishu.cn_5GEgXsatRydgAX8tDqxbtd@group.calendar.feishu.cn`（primary，owner）|
| 客户总表 token | `WXghb4GgCa1NO1sydjIcNCpZn2g` |
| 客户总表 table_id | `tblSroifTqF6xJ6w` |

## API 认证 — 必须用 tenant_access_token

飞书日历 API 用 **tenant_access_token**（不是 user_access_token），通过 `POST /open-apis/auth/v3/tenant_access_token/internal` 获取。

```python
import requests
r = requests.post(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    json={"app_id": "cli_aa9abc638cf91bb4", "app_secret": "2anV19EgpXL3r14ITxgoug2yatBn2eut"}
)
tenant_token = r.json()['tenant_access_token']
```

**注意：`tenant_access_token` 有效期 2 小时，每次调用前重新获取。**

---

## 日历操作（feishu-calendar）

**触发词：** 查日历、加日程、查日程、打通飞书日历、飞书日历

### 查询某日日程

```python
import requests, datetime, time
CAL_ID = "feishu.cn_5GEgXsatRydgAX8tDqxbtd@group.calendar.feishu.cn"
today = datetime.datetime.today()
start_ts = int(time.mktime(today.replace(hour=0, minute=0, second=0).timetuple()))
end_ts = int(time.mktime(today.replace(hour=23, minute=59, second=59).timetuple()))
url = f"https://open.feishu.cn/open-apis/calendar/v4/calendars/{CAL_ID}/events"
params = {"start_time": start_ts, "end_time": end_ts, "page_size": 50}
r = requests.get(url, params=params, headers={"Authorization": "Bearer " + tenant_token})
items = r.json()['data']['items']
for e in items:
    st = str(e.get('start_time', ''))
    et = str(e.get('end_time', ''))
    print(f"  {st[:16]} - {et[:16]} | {e.get('summary', '(无标题)')}")
```

### 创建日程

```python
import requests, datetime, time
CAL_ID = "feishu.cn_5GEgXsatRydgAX8tDqxbtd@group.calendar.feishu.cn"
start = datetime.datetime(2026, 6, 10, 10, 0)
end = datetime.datetime(2026, 6, 10, 11, 0)
payload = {
    "summary": "蛮子客户会议",
    "start_time": {"timestamp": str(int(time.mktime(start.timetuple()))), "timezone": "Asia/Shanghai"},
    "end_time": {"timestamp": str(int(time.mktime(end.timetuple()))), "timezone": "Asia/Shanghai"},
}
r = requests.post(
    f"https://open.feishu.cn/open-apis/calendar/v4/calendars/{CAL_ID}/events",
    json=payload,
    headers={"Authorization": "Bearer " + tenant_token}
)
print(r.json())
```

### 日历坑

| 坑 | 原因 | 解法 |
|----|------|------|
| `page_size` 最小值 50 | API 限制 | 查询日程时 `page_size` 不能小于 50 |
| 时间格式用 Unix timestamp | API 要求 | 用秒级 Unix 时间戳，不是 ISO 字符串 |
| `tenant_access_token` 有效期 2 小时 | API 设计 | 每次调用前重新获取 |

---

## 多维表格操作（feishu-bitable）

**触发词：** 飞书表格、录入客户、查飞书表、写入飞书、飞书多维表格、客户总表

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

常用 field_type：1=文本，2=数字，3=单选，4=多选，5=日期（毫秒时间戳），17=复选框，20=关联记录，21=成员

### 3. 批量新增记录（batch_create）

**注意：日期字段（type=5）不能在 batch_create 中写入，会报 `DatetimeFieldConvFail`。**

```python
records = [{"fields": {
    "昵称": "张三",
    "客户来源": "弱连接",
    "意向状态": "资源储备",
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

日期字段必须用单条 `PUT /records/{record_id}` 接口，`batch_update` 对日期字段无效。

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

### Bitable 坑

| 坑 | 原因 | 解法 |
|----|------|------|
| `DatetimeFieldConvFail` | batch_create 不支持日期字段 | 日期字段在创建后单独用 PUT 单条更新 |
| `RecordIdNotFound` | 批量更新时报 record_id 找不到 | 用单条 `PUT /records/{record_id}` 代替 `batch_update` |
| 日期字段写入后显示 None | 日期字段 type=5 需毫秒时间戳 | `int(datetime.strptime("2026-06-19", "%Y-%m-%d").timestamp() * 1000)` |
| 找不到记录时反复重试 | 行为错误 | **直接新建，不要花时间追旧记录** |
| `1254045 FieldNameNotFound` | 用 field_id 而不是 field_name 字符串 | **必须用字段名字符串**，如 `{"fields": {"昵称": "张三"}}`，不能用 `{"fields": {"fldpd6JPzr": ...}}` |

**2026-06-22 实测：飞书 Bitable records API 只接受字段名字符串，不接受 field_id。**

---

## 工作流原则

1. **先查询再写入**：先了解表结构（字段名+field_id），再构建 records 列表
2. **新建优先于更新**：如果查询困难或记录不存在，直接新建，不要花时间追旧记录
3. **日期字段单独处理**：先 batch_create（无日期），再逐条 PUT 补充日期
4. **每次操作后验证**：写入后用查询接口确认记录数和数据正确性

---

## IM 即时消息发送

**触发词：** 飞书推送、发送飞书消息、飞书发消息、发飞书群

### 发送文本消息到群聊

```python
import requests, json

# 获取 tenant_access_token（有效期2小时，每次发消息前重新获取）
r = requests.post(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    json={"app_id": "cli_aa9abc638cf91bb4", "app_secret": "2anV19EgpXL3r14ITxgoug2yatBn2eut"}
)
tenant_token = r.json()["tenant_access_token"]

headers = {"Authorization": f"Bearer {tenant_token}", "Content-Type": "application/json"}

# 蛮子の自我管理群 chat_id
chat_id = "oc_d8b1a9b0a48a1756c84d97444b83ddb5"

# ⚠️ 关键：content 必须是 JSON 字符串，内容本身是 {"text": "消息文字"}
text_content = {"text": "🌙 晚间总结\n\nTo Do：3/5 完成\n💡 建议：从一件小事开始"}
payload = {
    "receive_id": chat_id,
    "msg_type": "text",
    "content": json.dumps(text_content)   # <-- 必须是 json.dumps 后的字符串
}

r2 = requests.post(
    "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id",
    headers=headers,
    json=payload
)
print(r2.status_code, r2.json().get("code"))  # code=0 成功
```

### IM 坑

| 坑 | 原因 | 解法 |
|----|------|------|
| `230001 content is not a string in json format` | `content` 传了普通字符串 | content 必须是 `json.dumps({"text": "..."})`，即 JSON 序列化后的字符串 |
| `230001 content format of the text type is incorrect` | content 传了 Python dict 而非 JSON string | 确认用 `json=payload` 且 `content` 是 `json.dumps()` 后的字符串 |
| token 过期导致 99991663 | `tenant_access_token` 有效期2小时 | 每次发消息前重新获取 token |
| 找不到 chat_id | 群列表查询失败 | 先调 `GET /im/v1/chats` 获取 chat_id |

---

## 相关技能

- `working-playbook`：蛮子协作工作流，客户数据同步
- `notion`：飞书事件可同步存入 Notion 记录

## 参考文档

- `references/xiaohohongshu-video-workflow.md`：小红书/视频号内容敏感词清单、爆款结构、合规检查清单
