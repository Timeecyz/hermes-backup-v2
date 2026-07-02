---
name: notion
description: "Notion API via curl: pages, databases, blocks, search."
version: 1.0.0
author: community
license: MIT
metadata:
  hermes:
    tags: [Notion, Productivity, Notes, Database, API]
    homepage: https://developers.notion.com
prerequisites:
  env_vars: [NOTION_API_KEY]
  status: 已验证可用
  pitfalls:
    - label: 关联数据库（Linked Database / Multi-factory Table）
      description: |
        当一个 database 的 `data_sources` 字段非空时，该 database 是「关联数据库」。
        此时 `/databases/{id}` 返回的 `properties` 为空字典，`/databases/{id}/query` 返回 400 "invalid_request_url"。
        底层 source DB 可能未对该 integration 共享权限，表现为 404 "object_not_found"。
      workaround: |
        让用户在 Notion 页面内新建一个普通的 inline Table（不是关联的），Agent 可正常读写。
        操作方式：斜杠命令 → Table - Inline → 命名 → 添加字段。
    - label: 数据库 ID vs 页面 ID 区分
      description: |
        Notion API 中 32位无连字符字符串 = database ID；带连字符标准格式 = page ID。
        如果 `/pages/{id}` 返回 "is a database, not a page"，说明传入的是 database ID，应使用 `/databases/{id}`。
    - label: 关联数据库的两个 ID（data_source_id vs database_id）
      description: |
        当 database 有 `data_sources` 非空字段时（即 Notion 内的「关联数据库 / Linked Table」），
        `/databases/{id}` 返回的 `properties` 为空字典——这不是权限问题，是数据模型的正常表现。
        该 database 实际有两个 ID：
          - `database_id`（API URL 中使用的原始 ID）
          - `data_source_id`（位于 `data_sources[0].id`，36字符带连字符）
        查询关联数据库必须用 `data_source_id`：
          POST /v1/data_sources/{data_source_id}/query
        创建页面时 parent 仍用 `database_id`。
        ⚠️ 陷阱：`data_source_id` 不在 `parent.data_source_id`，而在 `data_sources[0].id`。
          直接查 `parent.data_source_id` 会 KeyError。
      workaround: |
        步骤：先 GET /databases/{database_id}，从响应 parent 对象里提取 data_source_id，
        然后查询时用 POST /v1/data_sources/{data_source_id}/query。不需要改结构。
    - label: 数据库查询请求 body 格式
      description: |
        POST /databases/{id}/query 的 request body 必须是 JSON 编码的 bytes，Content-Type: application/json，method 必须明确指定为 POST。
    - label: paragraph/toggle block icon 字段导致 400 写入失败
      description: |
        Notion API（2022-06-28）禁止在 `paragraph` 或 `toggle` block 上设置 icon 字段。
        错误信息：`Cannot set icon on a paragraph block that is not a direct child of a tab block.`
        `heading_*` blocks 不受影响。`callout` block 的 icon 写在 `callout.icon` 里是正确的。
        **实测最稳健清理方案 — `clean_block()` 函数（2026.6.25 验证于108块模板）：**
        ```python
        def clean_block(block):
            bt = block["type"]
            content = block.get(bt, {})
            new_content = {}
            for k, v in content.items():
                if k == "children" or v is None:
                    continue
                if bt in ("paragraph", "toggle") and k == "icon":
                    continue
                if isinstance(v, dict):
                    new_content[k] = clean_content(v)
                elif isinstance(v, list):
                    new_content[k] = [clean_content(i) if isinstance(i, dict) else i for i in v]
                else:
                    new_content[k] = v
            if bt == "to_do":
                new_content["checked"] = False
            return {"type": bt, bt: new_content}

        def clean_content(d):
            result = {}
            for k, v in d.items():
                if v is None: continue
                if isinstance(v, dict): result[k] = clean_content(v)
                elif isinstance(v, list): result[k] = [clean_content(i) if isinstance(i, dict) else i for i in v]
                else: result[k] = v
            return result
        ```
        此方案递归清理所有 null 值 + children + paragraph.icon，比白名单方案更抗变化。
        模板 34acd9aa 实测共 112 个 top-level blocks（37 paragraph + 12 heading_2 + 1 heading_1 + 29 to_do + 26 bulleted_list_item + 1 callout + 6 paragraph×），全部写入成功。
    - label: database mention rich_text 项导致 400 "mention should be defined"
      description: |
        模板中如果包含 `type: "mention"` 且 `mention.type: "database"` 的 rich_text 项，
        直接 COPY 该 rich_text 项写入会报：`mention should be defined`。
        原因：database mention 无法通过 API 创建。
        **修复**：检测到 `mention.type == "database"` 时，将其替换为纯文本：
        ```python
        elif mt == "database":
            plain = rt.get("plain_text", "")
            item = {"type": "text", "text": {"content": plain, "link": None}}
        ```
        同时 `mention.type == "date"`、`"user"` 等需要保留原结构。
    - label: urllib PATCH append blocks 偶发 400 invalid_request_url
      description: |
        在 `execute_code` 中使用 Python urllib 写 blocks 时，
        PATCH 请求有时会报 `400 invalid_request_url`，但 `requests.patch` 同样请求则成功。
        同时 subprocess curl 加 `--tlsv1.3` 有效。
        **推荐**：优先用 `requests.patch`，fallback 用 subprocess curl。
    - label: callout block 的 emoji/icon 格式（2026.6.9新发现）
      description: |
        callout block 的 emoji 必须写在 `callout.icon = {"emoji": "💡"}` 里，
        不能写在 `callout.emoji = "💡"`（后者是旧版/错误格式，报 validation_error）。
        同时不要在 rich_text 的 text.annotations 里放 emoji，也会报 validation_error。
        正确结构：
        ```json
        {"object":"block","type":"callout","callout":{"rich_text":[...],"icon":{"emoji":"💡"}}}
        ```
    - label: child_database blocks 仅有 id 和 title
      description: |
        读取页面 children 时，`child_database` 类型的 block 不显示字段详情。
        要获取数据库完整 schema，必须单独调用 GET /databases/{id}。
---

# Notion API

Use the Notion API via curl to create, read, update pages, databases (data sources), and blocks. No extra tools needed — just curl and a Notion API key.

## Prerequisites

1. Create an integration at https://notion.so/my-integrations
2. Copy the API key (starts with `ntn_` or `secret_`)
3. Store it in `~/.hermes/.env`:
   ```
   NOTION_API_KEY=ntn_your_key_here
   ```
4. **Important:** Share target pages/databases with your integration in Notion (click "..." → "Connect to" → your integration name)

## API Basics

All requests use this pattern:

```bash
curl -s -X GET "https://api.notion.com/v1/..." \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json"
```

The `Notion-Version` header is required. This skill uses `2025-09-03` (latest). In this version, databases are called "data sources" in the API.

## Common Operations

### 常用块类型

| type | 用场 |
|------|------|
| paragraph | 正文段落 |
| heading_1/2/3 | 标题 |
| bulleted_list_item | 列表 |
| image | 配图（external/file） |
| divider | 分隔线 |
| callout | 高亮框 |
| code | 代码块 |

### Append blocks 到页面末尾的正确姿势（2026.6.23 实测）

**append blocks 必须用 PATCH**，POST 返回 `400 invalid_request_url`：
```
PATCH /v1/blocks/{page_id}/children
```

**定位插入位置用 `after` 参数** — 传最后一个已有 block 的 UUID，不是 `"last"` 字符串：
```python
# ✅ 正确：传上一页最后一个 block 的 id
last_block_id = blocks_on_current_page[-1]['id']
payload = json.dumps({"children": new_blocks, "after": last_block_id})

# ❌ 错误：传字符串 "last"
payload = json.dumps({"children": new_blocks, "after": "last"})
# → body.position.after_block.id should be a valid uuid, instead was "last"
```

**分页取到 cursor 后**，URL 参数带 `cursor=`：
```
GET /v1/blocks/{page_id}/children?page_size=100&cursor={next_cursor}
```
不是 path 参数，不是 body 参数，是 URL query string。

**Python urllib 的 PATCH** 在这个环境对 append blocks 返回 `400 invalid_request_url`（URL 编码问题），但 `requests.patch` 有效。

### 配图插入限制（重要）
Notion API `append_children` 只能在页面**末尾追加**，无法插入到中间位置。

- 图片附加后排在所有文字内容之后
- 如需图片在特定章节，需在 Notion 界面内手动拖拽调整顺序
- 章节配图最佳实践：先确认文字结构，再决定是「末尾追加后拖拽」还是「直接写入 Notion 手动排版」

### 写入 Blocks（append children）
```bash
# ⚠️ 必须用 PATCH，POST 返回 400 invalid_request_url
curl -s -X PATCH "https://api.notion.com/v1/blocks/{page_id}/children" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{"children":[{"object":"block","type":"paragraph","paragraph":{"rich_text":[{"text":{"content":"内容"}}]}}]}' | jq
```

### 关键坑
- **blocks 端点用 PATCH**（不是 POST）——POST 返回 `400 invalid_request_url`
- **page_id 格式**：写入 blocks 时 page_id 保留连字符；查询/创建 pages 时才需要去连字符
- **数据库查询 filter**：`POST /v1/databases/{id}/query` 而非 `/v1/search`，filter 放 JSON body 里，否则 `invalid_request_url`

## 蛮子专属数据库

- **日记数据库**：`references/diary-database.md` — 高能量女孩日记页面结构、查询模板、已发现页面 ID
- **学习库属性名**：`文档-命名规则-期数.播客/书籍名字.节目名称.摘抄`（不是 `名`/`章节`），写错 `validation_error`
- **404 object_not_found**：不是 ID 错，是 integration 没被共享到该 DB
- **`append children` batch size ≤25**（不是 100）— Notion API 对 `PATCH /blocks/{id}/children` 的 `children` 数组上限是 100，但 >25 批量时 400 错误率显著上升；每批 25 + 0.5s 间隔最稳定。
- **bulleted_list_item 写入**：type 字段必须正确为 `bulleted_list_item`
- 分页用 has_more + next_cursor
- 向数据库插入页面时 JSON 嵌套易报 invalid_json，建议 properties 尽量扁平

> 📎 蛮子专用 DB 信息 + 验证过的 Python 模板见 `references/notion-mangzi.md`
```

### 日记创建与 To Do 同步（每日定时）

See `references/diary-todo-sync.md` — 含完整三步法：删除 placeholder to_do → search API 查昨日日记 → 批量写入未完成项。

**当日日记生成 cron（06:45工作日）执行记录**：`references/daily-diary-cron.md` — 含完整脚本骨架、模板112块验证结果、paragraph.icon bug 批量触发阈值（≥11块）、飞书 webhook 已失效的正确通知方式。

> ⚠️ 注意：如果搜索结果为空或 `results: null`，不代表没有数据，可能是集成没有共享该页面。Linked Database 场景另见 `references/notion-linked-db.md`。

### 日记晚间总结流程（管家点评）

### Get Page

```bash
curl -s "https://api.notion.com/v1/pages/{page_id}" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03"
```

### Get Page Content (blocks)

```bash
curl -s "https://api.notion.com/v1/blocks/{page_id}/children" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03"
```

### Create Page in a Database

```bash
curl -s -X POST "https://api.notion.com/v1/pages" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"database_id": "xxx"},
    "properties": {
      "Name": {"title": [{"text": {"content": "New Item"}}]},
      "Status": {"select": {"name": "Todo"}}
    }
  }'
```

### Query a Database

```bash
curl -s -X POST "https://api.notion.com/v1/data_sources/{data_source_id}/query" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "filter": {"property": "Status", "select": {"equals": "Active"}},
    "sorts": [{"property": "Date", "direction": "descending"}]
  }'
```

### Create a Database

```bash
curl -s -X POST "https://api.notion.com/v1/data_sources" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"page_id": "xxx"},
    "title": [{"text": {"content": "My Database"}}],
    "properties": {
      "Name": {"title": {}},
      "Status": {"select": {"options": [{"name": "Todo"}, {"name": "Done"}]}},
      "Date": {"date": {}}
    > 通用搜索：POST /v1/search，传入关键词 query，返回匹配页面列表

    ## 核心操作

    ### 1. 按关键词搜索页面

    ```bash
    curl -s -X POST "https://api.notion.com/v1/search" \
      -H "Authorization: Bearer $NOTION_API_KEY" \
      -H "Notion-Version: 2022-06-28" \
      -H "Content-Type: application/json" \
      -d '{"query": "关键词"}' | jq '.results[] | {id: .id, title: .properties.Name.title[0].text.content}'
    ```

    ### 2. 查询数据库（按日期过滤）

    **正确方式：** `POST /v1/databases/{database_id}/query`（不是 `/v1/search`），filter 在 JSON body 里：

    ```bash
    DATABASE_ID="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
    TODAY="2026-06-17"
    curl -s -X POST "https://api.notion.com/v1/databases/${DATABASE_ID}/query" \
      -H "Authorization: Bearer $NOTION_API_KEY" \
      -H "Notion-Version: 2022-06-28" \
      -H "Content-Type: application/json" \
      -d "{\"filter\": {\"property\": \"Date\", \"date\": {\"equals\": \"${TODAY}\"}}}" \
      | jq '.results[] | {id: .id, title: .properties.Name.title[0].plain_text}'
    ```

    ⚠️ **常见错误：**
    - `invalid_request_url` → 你把 filter 参数放到了 URL 里而不是 JSON body
    - 数据库 UUID 格式：`318cd9aa-41cc-8098-803e-ed230c9c7e80`（可直接使用）

    ### 3. 读取页面内容（全部 block）

    ```bash
    PAGE_ID="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
    curl -s "https://api.notion.com/v1/blocks/${PAGE_ID}/children?page_size=100" \
      -H "Authorization: Bearer $NOTION_API_KEY" \
      -H "Notion-Version: 2022-06-28" | jq '.results[] | {type, content: (...)}'
    ```

    ⚠️ **分页注意：** `start_cursor` 是上次返回的 cursor 字符串，不是 page_id。页面少于 100 条 block 时一次取完即可。
    "children": [
      {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "Hello from Hermes!"}}]}}
    ]
  }'
```

## Property Types

Common property formats for database items:

- **Title:** `{"title": [{"text": {"content": "..."}}]}`
- **Rich text:** `{"rich_text": [{"text": {"content": "..."}}]}`
- **Select:** `{"select": {"name": "Option"}}`
- **Multi-select:** `{"multi_select": [{"name": "A"}, {"name": "B"}]}`
- **Date:** `{"date": {"start": "2026-01-15", "end": "2026-01-16"}}`
- **Checkbox:** `{"checkbox": true}`
- **Number:** `{"number": 42}`
- **URL:** `{"url": "https://..."}`
- **Email:** `{"email": "user@example.com"}`
- **Relation:** `{"relation": [{"id": "page_id"}]}`

## Key Differences in API Version 2025-09-03

- **Databases → Data Sources:** Use `/data_sources/` endpoints for queries and retrieval
- **Two IDs:** Each database has both a `database_id` and a `data_source_id`
  - Use `database_id` when creating pages (`parent: {"database_id": "..."}`)
  - Use `data_source_id` when querying (`POST /v1/data_sources/{id}/query`)
- **Search results:** Databases return as `"object": "data_source"` with their `data_source_id`

### Notion Database Access Diagnostic

Run this to audit which databases an integration can access:
```bash
curl -s -X POST "https://api.notion.com/v1/search" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Notion-Version: 2022-06-28" \
  -d '{"filter": {"value": "database", "property": "object"}}' | python3 -c "
import sys,json
d=json.load(sys.stdin)
for r in d.get('results',[]):
    title=''.join(t['plain_text'] for t in r.get('title',[])) or '（无标题）'
    pid=r.get('id')
    print(f'  [{pid}] {title}')
"

## API Patterns Reference

A comprehensive Python/urllib pattern reference for block writes, page queries, and data source operations is maintained at `references/api-patterns.md`. Key patterns covered:

- **Python urllib wrapper** with SSL context workaround (avoids the `execute_code` SSL issue)
- **Batch append** with chunk size ≤5 and `time.sleep(1.5)` rate limit
- **Block type examples** for heading, bulleted_list_item, paragraph
- **HTTPError handling** via `.read().decode()` (not bare `str(e)`)
- **Rate limit** guidance: 30 req/s hard cap, 1.5s between chunks is safe

## Known Pitfalls

### TLS/SSL: Always use `--tlsv1.3` for block writes (subprocess curl)
Block writes (PATCH to `/blocks/{id}/children`) fail with `Connection reset by peer` or `invalid_request_url` in this environment unless curl uses TLS 1.3. Page creation (POST to `/pages`) works fine with default TLS. **Fix**: always add `--tlsv1.3` flag to curl when writing/appending blocks.

> **Python `requests` library note (2026-06-12 confirmed):** `execute_code` Python `requests.patch` to `/blocks/{page_id}/children` **does work** and returns `200 OK`. The `invalid_request_url` errors from Python earlier in this session were from using `POST` instead of `PATCH`. Use Python requests (faster, cleaner) unless SSL resets occur — fallback to subprocess curl with `--tlsv1.3`.

### Shell JSON body corruption (Error parsing JSON body / invalid_json)
Chinese text and special characters in JSON bodies passed via `-d '...'` shell strings cause silent JSON parse failures. **Always write payload to a temp `.json` file first**: `python3 -c "import json; print(json.dumps(payload))" > /tmp/req.json && curl ... -d @/tmp/req.json`. Never pipe JSON through stdin to curl.

### `annotations` in block rich_text causes validation_error
Notion API rejects `annotations` fields inside `rich_text[0].text.annotations` when creating blocks via `PATCH /blocks/{id}/children`. Error: `"body failed validation: body.children[0].bulleted_list_item.rich_text[0].text.annotations should be not present"`. **Fix**: Remove all `annotations` objects from block rich_text arrays before appending.

### Page ID must be full 36-char UUID (not URL-safe 32-char)
Calling `PATCH /v1/blocks/{page_id}/children` with a truncated or URL-safe ID (e.g., `373cd9aa41cc8191`) returns `validation_error: path.block_id should be a valid uuid`. **Always obtain the full UUID with dashes via `POST /v1/search`**, not by stripping dashes from URL IDs. URL-safe IDs like `35ccd9aa41cc80f2b550e111aeceb6bd` must never be used directly in API paths.

### Database ID from URL (URL-safe format) cannot be used directly in API calls
The ID in a Notion share URL is URL-safe (e.g., `35ccd9aa41cc80f2b550e111aeceb6bd` — no dashes, 32 chars). API calls require UUID-with-dashes format. **You cannot convert by inserting dashes** — the mapping is not direct. **Always obtain the correct UUID via `POST /v1/search`**, then use the `id` field from the search result (which returns the correct 36-char UUID with dashes).

This also applies to databases: calling `GET /databases/{url_safe_id}` or `POST /databases/{url_safe_id}/query` returns validation errors. Use `/search` to find the database and get its correct `id`.

### Unknown database schema (properties field name)
If you don't know a database's field names, create a test page manually in Notion then read it back via `GET /pages/{id}` — the `properties` keys in the response are the exact field names the API needs. Do not guess `Name` vs `title` vs `标题`.

### Use `--data-binary @/file.json`, never stdin pipe
Shell stdin pipes (`| json`) can silently corrupt JSON (especially newlines in Chinese text). Always write the payload to a temp file first, then use `--data-binary @/tmp/notion_req.json`.

### Batch size: ≤25 blocks per request, 1s sleep between batches
Write blocks in batches of ≤25 with retries. Batches of 20–25 have high success rates on this connection. On failure, wait 2s and retry up to 3 times.

### Verified block-write approach (this environment)
Use subprocess curl — do NOT use Python urllib for block writes (SSL context issues cause EMPTY responses with no error):
```python
def append_blocks(page_id, blocks, token):
    import subprocess, json
    payload = json.dumps({"children": blocks}).encode()
    r = subprocess.run(
        ["curl", "-s", "-X", "PATCH",
         f"https://api.notion.com/v1/blocks/{page_id}/children",
         "-H", f"Authorization: Bearer {token}",
         "-H", "Notion-Version: 2022-06-28",
         "-H", "Content-Type: application/json",
         "--tlsv1.3",  # required — connection resets without this
         "-d", payload],
        capture_output=True, text=True, timeout=60
    )
    if not r.stdout.strip():
        return "EMPTY"
    d = json.loads(r.stdout)
    if not d.get("results"):
        return f"ERR:{d.get('code','')}"
    return f"OK({len(d['results'])} blocks)"
```
Always batch ≤5 blocks, sleep 1s between calls. On EMPTY, retry up to 3x before reporting failure.

### PDF生成工作流（已验证）
遇到PDF需求 → 先写本地.md → 存Notion → 通知用户「Notion可导出PDF」
原因：这个环境无 reportlab/weasyprint/pandoc，无法直接生成PDF

## 账单写入 Notion（月度收支汇总）
See `references/wechat-alipay-bill-to-notion.md` — 含微信/支付宝账单解析、分类逻辑、写入 child_page 页面、删除 block 的完整脚本。

### 5. 模板块数量（2026.6.30 实测）

模板 `34acd9aa-41cc-8194-8639-cae39559b759` **无 synced_block**，直接是 112 个平级 blocks：
`paragraph×43 + heading_1×1 + heading_2×12 + to_do×29 + bulleted_list_item×26 + callout×1`（2026.6.30 实测）。

读取：`GET /blocks/{TEMPLATE_ID}/children?page_size=100` + follow `has_more` + `next_cursor` 取完（总数 >100）。

### 5b. 批量写入大小（2026.6.30 实测 ✅）

**25 blocks/batch 稳定成功**（PATCH `/blocks/{page_id}/children`）。`paragraph.icon` 字段会导致 ≥11 blocks 时 400 报错：
```
"Cannot set icon on a paragraph block that is not a direct child of a tab block."
```
解决方案：写入前过滤掉所有 `paragraph` 和 `toggle` 的 `icon` 字段（含 null 值），只保留 `callout` 的 `icon`。`clean_block()` 函数已实现此逻辑。

飞书通知用 IM API（`tenant_access_token`），**不要用 webhook**（已失效，token invalid）。

> ⚠️ 旧版描述称模板内有 synced_block 需要二次 GET 已过时（2026.6.15 验证）。

**新页面 to_do 默认不勾选（checked=false）**，由 13:00 的迁移任务负责从昨日搬移未完成项。

### `rich_text` must be a flat array — NOT nested one level deeper

When building block payloads in Python, helper functions that return `{"rich_text": rt(text)}` where `rt()` already returns `{"rich_text": [...]}` will **double-nest** the `rich_text` key, causing:

```
"body failed validation: body.children[N].to_do.rich_text should be an array, instead was `{...rich_text: [...]}"
```

**Correct — flat array:**
```python
def td(text, checked=False):
    return {
        "type": "to_do",
        "to_do": {
            "rich_text": [{"text": {"content": text}}],  # flat array, not nested
            "checked": checked
        }
    }

def callout_block(text, emoji):
    return {
        "type": "callout",
        "callout": {
            "rich_text": [{"text": {"content": text}}],  # flat array
            "icon": {"type": "emoji", "emoji": emoji}
        }
    }
```

**Wrong — double-nested (breaks API):**
```python
def td(text, checked=False):
    return {
        "type": "to_do",
        "to_do": {
            "rich_text": rt(text),  # rt() returns {"rich_text": [...]}, nests it
            "checked": checked
        }
    }
```

The `clean_block()` function in `references/diary-creation.md` avoids this entirely by reading directly from the API response and only stripping top-level metadata — it never re-constructs blocks by hand.

### Database field names: use internal names, not display names
The API uses internal field identifiers (e.g., `Name`, `Date`), not display names (e.g., `名称`, `日期`). Always inspect the database schema first with `GET /databases/{id}` to get correct field names.

### Rich text link extraction
When copying rich_text from API responses, check `t.get('type') == 'text'` and `t.get('text', {}).get('link')` separately — the `link` is nested inside the `text` object, not at the top level of the rich_text item.

### `synced_block` children are NOT returned by default
`GET /blocks/{page_id}/children` does NOT recursively fetch content inside `synced_block` children. If a block has `type: "synced_block"` with `synced_block.synced_from: null` and `has_children: true`, you MUST make a second call to `GET /blocks/{synced_block_id}/children` to get the actual block content. The `synced_from` field may be `null` even for template synced_blocks — `has_children: true` is the reliable indicator.

### 保存资讯/文章到 Notion（蛮子定制版）

**触发词**：存到 Notion、存入 Notion、保存到笔记、存知识库、这篇存一下

**标准流程：**
1. **先读目标数据库** — 用 `POST /v1/search` 找到目标DB，先读2~3条现有条目，理解蛮子惯用的标签词汇
2. **打标签** — 用文章最核心的概念作为标签，关键信息驱动，不要泛打大词
3. **创建页面** — 写入标题+正文blocks
4. **顶部加原文链接** — 在页面最顶部加一个 callout（icon💡或🔗），写"📎 微信原文"并附上原始链接

**标签体系来源：** 蛮子的标签从她日常提示语中匹配。完整对照表见 `references/蛮子标签体系.md`（含所有DB ID和标签参考）

When writing full articles or long content to Notion via `PATCH /v1/blocks/{page_id}/children`:

1. **Write to local .md file first** — always save the canonical copy as a `.md` file in `~/.hermes/cache/documents/`. Notion API writes are secondary/fallback. Network instability (connection reset by peer) can cause partial writes.
2. **Use Python urllib + SSL context** — `execute_code` environment needs this pattern:
   ```python
   ctx = ssl.create_default_context()
   ctx.check_hostname = False
   ctx.verify_mode = ssl.CERT_NONE
   req = urllib.request.Request(url, data=body, headers=headers, method='PATCH')
   resp = urllib.request.urlopen(req, timeout=20, context=ctx)
   ```
3. **Batch ≤5 blocks per request** — batches of 20+ have high failure rates; 5 blocks per call is reliable.
4. **Sleep 1s between batches** — avoids rate limiting.
5. **Retry on connection errors** — `Connection reset by peer` is transient; retry up to 3 times with 2s delay.
- **Save .md file on failure** — if Notion write fails, the local .md file is the fallback canonical copy. Report to user: "Notion写入失败，文件已保存至 `~/.hermes/cache/documents/` 可直接复制粘贴到公众号编辑器。"

## 日记晚间总结流程（管家点评）

除了从模板创建日记，还有另一个独立流程：**读取当日日记并写入管家点评**。详细步骤和完整脚本见 `references/diary-review.md`（包含：搜索今日 page_id → 读取 blocks → 解析内容 → 写入点评 blocks）。

关键陷阱：
- **page_id 必须是完整 36 字符 UUID（含 dash）**，截断 ID 会导致 `validation_error: path.block_id should be a valid uuid`
- **不要用数据库 date filter 查询** — DIARY_DB_ID 是 linked database，直接 query `/databases/{id}` 会返回 400 `invalid_request_url`；正确做法是用 `/search` API 搜索 `"日记"` 并按 `last_edited_time` 降序取第一个 `object == 'page'` 的结果
- **search 结果中 linked database 入口也是 `object: "page"` 但 properties 为空** — 遍历 results 找到第一个有实际内容的 page，不要直接用 `results[0]`
- **日记标题含 emoji，API 读到的 `title[0].plain_text` 可能是空字符串** — 以 `object == 'page'` + `last_edited_time` 排序为准判断今日页面，不要依赖标题文本
- 空 to_do 的 plain_text 为空字符串 `''`，不是空白字符
- 写入 blocks 必须加 `--tlsv1.3`，每批 ≤5 个
- 习惯打卡数量可能是 17 或 20 项，**不要硬编码数字**，以实际读取到的数量为准
- **append blocks 的 URL 必须是 `…/blocks/{page_id}/children`（含 /children）**，漏掉 `/children` 会报 400 `invalid_request_url`
- **Python `requests.patch` 比 urllib 更可靠**：`requests.patch(url, json={"children": blocks}, headers=...)` 对 append blocks 有效；urllib 的 PATCH 在某些环境下会报 SSL `Connection reset by peer`，或 URL 处理有问题导致 400
- **飞书 IM 消息推送**：`requests.post(url, json=payload)` 即可，`content` 字段需要先 `json.dumps({"text": "..."})` 再放入 payload，不需要手动处理编码

## 飞书 Bitable 踩坑速查

> 完整参考：`references/feishu-bitable-api.md`

| 场景 | 错误 | 解法 |
|------|------|------|
| batch_create 日期字段 | DatetimeFieldConvFail | 先创建无日期，再逐条 PUT 补 |
| batch_update 日期字段 | DatetimeFieldConvFail | 用单条 PUT：`PUT /records/{record_id}` |
| 单选字段写入 | FieldConvFail (1254060) | 直接写字符串，不是数组 |
| 删除重复记录 | — | 先查现有记录确认不存在再创建 |

- app_id: `cli_aa9abc638cf91bb4` | Bitable token: `WXghb4GgCa1NO1sydjIcNCpZn2g`
- 客户总表: `tblSroifTqF6xJ6w`
- Notion API Key: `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`

## Diagnostic Script

## Diagnostic Script

Cron job task: create daily diary page from a template, copy incomplete todos from yesterday.

### Step 1 — Calculate dates

Use Python `datetime` for correct Chinese timezone date math:
```bash
python3 -c "
from datetime import date, timedelta
today = date.today()
yesterday = today - timedelta(days=1)
print('TODAY:', today.strftime('%Y.%-m.%-d'))   # 2026.5.25
print('YESTERDAY:', yesterday.strftime('%Y.%-m.%-d'))
"
```

### Step 2 — Read yesterday's "To Do" block

GET `/v1/blocks/{yesterday_page_id}/children` and filter for `to_do` blocks where `to_do.checked == false`. Build a list to prepend to today's "Have Done List".

### Step 3 — Read template blocks

GET `/v1/blocks/{template_page_id}/children` — clone the entire block array.

### Step 4 — Create today's page

POST `/v1/pages` with parent as the parent page/database, title property set to the date string.

### Step 5 — Batch-append blocks

PATCH `/v1/blocks/{new_page_id}/children`. Notion limits ~100 blocks per request; chunk larger template arrays.

## Common Pitfalls

- **`synced_block` children are NOT returned by default** — `GET /blocks/{page_id}/children` does NOT recursively fetch content inside `synced_block` children. If a block has `type: "synced_block"` with `synced_block.synced_from.reference_id`, you MUST make a second call to `GET /blocks/{reference_id}/children` to get the actual block content. This is the #1 cause of "template reads fine but produces empty pages" bugs.
- **Block type "unsupported"** — some template blocks (e.g. `synced_block`, `template_block`) cannot be created via API. Catch these and skip, or replace with a `paragraph` with the same text.
- **`date` objects are not JSON serializable** — if you manually construct JSON for `json.dumps()` in a Python script, convert date/datetime to strings first. Notion API responses use ISO strings, so this only bites you when writing custom serializers.

## 日记晚间总结流程（管家点评）

除了从模板创建日记，还有另一个独立流程：**读取当日日记并写入管家点评**。详细步骤和完整脚本见 `references/diary-review.md`（包含：搜索今日 page_id → 读取 blocks → 解析内容 → 写入点评 blocks）。

关键陷阱：
- **page_id 必须是完整 36 字符 UUID（含 dash）**，截断 ID 会导致 `validation_error: path.block_id should be a valid uuid`
- **不要用数据库 date filter 查询** — DIARY_DB_ID 是 linked database，直接 query `/databases/{id}` 会返回 400 `invalid_request_url`；正确做法是用 `/search` API 搜索 `"日记"` 并按 `last_edited_time` 降序取第一个 `object == 'page'` 的结果
- **search 结果中 linked database 入口也是 `object: "page"` 但 properties 为空** — 遍历 results 找到第一个有实际内容的 page，不要直接用 `results[0]`
- **日记标题含 emoji，API 读到的 `title[0].plain_text` 可能是空字符串** — 以 `object == 'page'` + `last_edited_time` 排序为准判断今日页面，不要依赖标题文本
- 空 to_do 的 plain_text 为空字符串 `''`，不是空白字符
- 写入 blocks 必须加 `--tlsv1.3`，每批 ≤5 个
- 习惯打卡数量可能是 17 或 20 项，**不要硬编码数字**，以实际读取到的数量为准
- **append blocks 的 URL 必须是 `…/blocks/{page_id}/children`（含 /children）**，漏掉 `/children` 会报 400 `invalid_request_url`
- **Python `requests.patch` 比 urllib 更可靠**：`requests.patch(url, json={"children": blocks}, headers=...)` 对 append blocks 有效；urllib 的 PATCH 在某些环境下会报 SSL `Connection reset by peer`，或 URL 处理有问题导致 400
- **飞书 IM 消息推送**：`requests.post(url, json=payload)` 即可，`content` 字段需要先 `json.dumps({"text": "..."})` 再放入 payload，不需要手动处理编码

## Diagnostic Script

Run this to audit any page's block structure before cloning:

```bash
curl -s "https://api.notion.com/v1/blocks/{PAGE_ID}/children?page_size=100" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2022-06-28" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for b in d.get('results',[]):
    t=b.get('type','?')
    bid=b.get('id','')[:8]
    if t=='synced_block':
        ref=b.get('synced_block',{}).get('synced_from',{}).get('reference_id','?')[:8]
        print(f'  [synced_block] {bid} → reference_id={ref} (needs extra GET)')
    elif t in ('to_do','paragraph','heading_1','bulleted_list_item'):
        txt=''.join(r.get('plain_text','') for r in b.get(t,{}).get('rich_text',[]))[:40]
        print(f'  [{t}] {bid}: {txt}')
    else:
        print(f'  [{t}] {bid}')
"
```
