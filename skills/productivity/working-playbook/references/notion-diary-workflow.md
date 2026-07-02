# Notion 日记自动化工作流

## 任务触发
- Cron 任务：节假日 7:10，「生成当日日记」
- 计算今日日期格式：`YYYY.M.D`（如 `2026.6.28`）

## Notion 操作步骤

### Step 1 — 读取模板页 blocks
- 模板页 ID: `34acd9aa-41cc-8194-8639-cae39559b759`
- API: `GET /v1/blocks/{page_id}/children?page_size=100`
- 分页：检查 `has_more` + `next_cursor`，循环抓取所有 blocks

### Step 2 — 创建新日记页
- 数据库 ID: `318cd9aa-41cc-8098-803e-ed230c9c7e80`
  - **陷阱**：不是模板页 ID（`34acd9aa-41cc-8194-8639-cae39559b759`），模板页的 parent 才是数据库 ID
- 页面标题：`「YYYY.M.D 高能量女孩👧日记📒」`
- Properties 结构：
  ```json
  {
    "parent": {"database_id": "318cd9aa-41cc-8098-803e-ed230c9c7e80"},
    "properties": {
      "Name": {"title": [{"text": {"content": "YYYY.M.D 高能量女孩👧日记📒"}}]},
      "Tags": {"multi_select": [{"name": "Daily"}]},
      "Date": {"date": {"start": "YYYY-MM-DD"}}
    }
  }
  ```
- **陷阱**：`Name` 字段名是 `Name` 不是 `title`

### Step 3 — 同步昨天未完成项
- 找到昨天日记页面：Notion search API 按日期 `"YYYY.M.D"` 查，parent type = `database_id`
- 遍历所有 blocks，找出 `type == "to_do"` 且 `checked == false` 的项
- **陷阱**：有些 unchecked to_do 的 text 是空字符串，需要过滤 `text.strip()`
- 去重：用 `seen = set()` 按原文去重

### Step 4 — 追加到今天 Have Done List
- 构建 blocks，append 到新页面
- **陷阱**：
  - `heading_2` block **不能**含 `icon` 字段（传 `null` 报 validation error），整行省略 icon
  - 其他 block 类型同样检查不要传 `null` 字段

### Step 5 — 发飞书通知
- 群 chat_id: `oc_d8b1a9b0a48a1756c84d97444b83ddb5`
- **每次发消息前重新获取 tenant_access_token**（有效期2小时）
- App ID: `cli_aa9abc638cf91bb4`
- App Secret: `2anV19EgpXL3r14ITxgoug2yatBn2eut`

## API 通用坑

### 控制字符导致 JSON 解析失败
Notion API 返回的 JSON 含 `\x00-\x1f` 控制字符，直接 `json.loads()` 会报错：
```
JSONDecodeError: Invalid control character at: line 1 column X (char Y)
```
**修复**：
```python
import re
cleaned = re.sub(r'[\x00-\x09\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', raw_content)
data = json.loads(cleaned)
```

### heading_X block 不接受 icon 字段
append children 时 heading_1/heading_2/heading_3 不要传 `icon` 字段（即使是 `null` 也会报错 validation error），直接省略。

## 凭证速查
| 字段 | 值 |
|------|-----|
| NOTION_API_KEY | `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` |
| 模板页 ID | `34acd9aa-41cc-8194-8639-cae39559b759` |
| 日记数据库 ID | `318cd9aa-41cc-8098-803e-ed230c9c7e80` |
| 飞书 App ID | `cli_aa9abc638cf91bb4` |
| 飞书 App Secret | `2anV19EgpXL3r14ITxgoug2yatBn2eut` |
| 通知群 chat_id | `oc_d8b1a9b0a48a1756c84d97444b83ddb5` |
