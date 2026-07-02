# 日记 To Do 跨日同步逻辑

**场景**：每日日记生成后，需要将昨天的「To Do」区未完成项（checked=false）追加到今天的「Have Done List」区。

## 关键发现（2026.6.20 实测 ✅）

### 1. 页面结构
日记模板有 **两个相邻区**：
- `✅ Have Done List（已完成-from昨天 To Do）` — heading_2，index=4
  - 紧跟一个 paragraph（引导语），然后是 **3个空 to_do placeholder**（index=6,7,8）
- `📋 To Do（明日计划）` — heading_2，index=9

### 2. 同步三步法（关键！）

**Step 1 — 删除 placeholder to_do**：今日模板复制后，Have Done List 区有 3 个空 to_do blocks（纯文本为空，非 synced_block）。直接 DELETE 这 3 个 placeholder blocks。

**Step 2 — 查询昨日未完成项**：用 search API 找昨日日记（DIARY_DB 是 linked database，query 返回 400）。

**Step 3 — 批量追加 unchecked to_do**：全部未完成 to_do blocks 一次 PATCH 写入（实测成功）。

### 3. 搜索昨日日记的正确方式

DIARY_DB_ID 是 linked database，直接 `POST /databases/{id}/query` 返回 400 `invalid_request_url`。
正确方式：用 search API，取 `last_edited_time` 匹配昨天日期的第一个 `object == 'page'` 结果。

### 4. 飞书通知

chat_id = `oc_d8b1a9b0a48a1756c84d97444b83ddb5`（蛮子の自我管理群）。
用 tenant_access_token + IM API，不要用 webhook（已失效）。

### 5. 模板块数量（2026.6.27 实测）

模板 `34acd9aa-41cc-8194-8639-cae39559b759` **无 synced_block**，直接是 100 个平级 blocks：
`paragraph×40 + heading_1×1 + heading_2×10 + to_do×22 + bulleted_list_item×26 + callout×1`（2026.6.27 实测）。

读取：`GET /blocks/{TEMPLATE_ID}/children?page_size=100` — 100 blocks 一次取完，无分页。

### 6. 删除 placeholder to_do 的正确方式

删除前先 GET 一次新页面 blocks，找到 `heading_2` 含 "Have Done List" 的 block 的 index，然后往后找前 3 个空 to_do（plain_text 为空）的完整 UUID，用 DELETE `/blocks/{id}` 删除。

### 7. Placeholder to_do 数量可能变化

不要硬编码 3 个 placeholder — 用「Have Done List 之后第一个空 to_do」逻辑动态查找。