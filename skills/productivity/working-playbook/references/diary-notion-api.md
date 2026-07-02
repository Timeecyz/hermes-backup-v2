# 日记 Notion API 关键细节（2026-06-13）

## 两个 318cd9aa DB 的区别

| 数据库 | ID | 用途 | 属性 |
|--------|----|------|------|
| 日记 DB | `318cd9aa-41cc-8098-803e-ed230c9c7e80` | 每日日记（Everyday's Journal） | Name, Date |
| Quick Notes DB | `318cd9aa-41cc-80a2-a014-f82b2e49a671` | 悬案记录/晨报 | Name, Tags |

**写日记/查日记用日记 DB，写悬案记录用 Quick Notes DB。**

## 模板页 block 结构

- 模板页（`34acd9aa-41cc-8194-8639-cae39559b759`）top-level **只有1个 block：`synced_block`**
- 实际内容（~102个blocks）全部在 synced_block 的 children 里
- 读取步骤：
  1. `GET /blocks/{template_id}/children` → 取 top-level block，找到 synced_block 的 id
  2. `GET /blocks/{synced_block_id}/children?start_cursor=...&page_size=100` → 分页读全部 children

## page_size 是 URL 参数，不是 JSON body

```python
# ✅ 正确
requests.get(url, headers=h, params={"page_size": 100})

# ❌ 错误（静默返回空结果）
requests.get(url, headers=h, json={"page_size": 100})
```

## 分页遍历模式

```python
all_blocks = []
cursor = None
while True:
    params = {"page_size": 100}
    if cursor:
        params["start_cursor"] = cursor
    r = requests.get(f"https://api.notion.com/v1/blocks/{page_id}/children",
                      headers=headers, params=params)
    data = r.json()
    all_blocks.extend(data.get("results", []))
    if not data.get("has_more"):
        break
    cursor = data.get("next_cursor")
```

## 创建日记页面标准流程

1. `POST /v1/pages` — parent=database_id，properties 包含 Name (title) 和 Date (date)
2. 读取模板 synced_block children（全量）
3. `PATCH /v1/blocks/{new_page_id}/children` — 分批写入，每批≤10个block
4. Block type 对应关系：`heading_1`→`heading_1`，`to_do`→`to_do`，`callout`→`callout` 等

## to_do block 的 rich_text 格式

Notion API 中 `to_do.rich_text` 必须是**数组**而非 dict：

```python
# ✅ 正确
{"to_do": {"rich_text": [{"text": {"content": "任务"}}], "checked": False}}

# ❌ 错误（报 validation_error）
{"to_do": {"rich_text": {"rich_text": [{"text": {"content": "任务"}}]}, "checked": False}}
```

## yesterday 日记页面 ID 查找方法

通过 DB query + date filter 找到，不依赖 page title：

```python
payload = {
    "filter": {"property": "Date", "date": {"equals": "2026-06-12"}},
    "page_size": 5
}
r = requests.post(f"https://api.notion.com/v1/databases/{DB_ID}/query", headers=h, json=payload)
```

## 常见错误码

| code | 含义 | 解决 |
|------|------|------|
| `object_not_found` | 页面/数据库 ID 错误或无权限 | 检查 ID，确认 integration 已共享 |
| `validation_error` | 请求体格式错误 | 检查 rich_text 是否为数组，checked 是否为 bool |
| 400 with empty body | page_size 放进了 JSON body | 改用 params dict |