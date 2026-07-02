# 日记晚间总结 — 管家点评写入流程

**用途**：执行 22:00 晚间日记总结时，读取当日日记内容并写入管家点评。

## 关键常量

```python
NOTION_TOKEN  = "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"
NOTION_VER    = "2025-09-03"   # 推荐使用最新版
```

## 查询今日日记的正确方法

> **2026-06-07 实测有效，2026-06-10 更新验证**

不要依赖数据库 ID + date filter 查询（因为 linked database 限制）。**正确做法**：

```python
# 用 search API 按标题查找今日日记 page
url = "https://api.notion.com/v1/search"
payload = json.dumps({
    "query": "日记",   # 搜索关键词，用"日记"即可匹配，不需要完整标题
    "filter": {"property": "object", "value": "page"},
    "sort": {"direction": "descending", "timestamp": "last_edited_time"}
}).encode()
# search 返回的第一个 result 的 id 是完整 36 字符 UUID，直接用于后续调用
```

⚠️ **三种日期格式都要试**，因为蛮子用不同格式创建页面：
- `"2026.6.10 日记"` — 主要格式（搜索关键词 `"日记"` 而非完整标题）
- `"2026-06-10 日记"` — ISO 格式
- 按 `last_edited_time` 排序取第一个（最稳，因为今天的页面一定被编辑过）

**重要**：`/search` API 会同时返回普通页面和数据库条目。如果返回的第一个结果是 `child_database` 类型（没有 `properties` 字段），说明这是一个模板数据库，需要跳过并取下一个 `page` 类型的结果。

```python
for r in results.get('results', []):
    if r.get('object') == 'page':
        page_id = r['id']
        break
```

### ⚠️ 模板结构可能因时期不同（2026-06-28 新发现）

**2026.6.28 及之后的新模板** 与旧模板结构不同：

| Section | 旧模板 | 新模板（2026.6.28） |
|---------|--------|---------------------|
| 感悟 | heading_1 `💭 Thoughts` | ❌ 无 |
| 昨日 To Do 完成 | heading_2 `✅ Have Done` | ❌ 无（改为直接在 Have Done List 内）|
| 主任务列表 | heading_2 `📋 To Do` | ❌ 无 |
| 习惯打卡 | heading_2 `🏋️ 20 项习惯打卡` | ❌ 无（合并到 Have Done List）|
| Have Done | heading_2 `✅ Have Done List` | ✅ heading_2 `✅ Have Done List（已完成-from昨天 To Do）` |
| 所有任务 | to_do × N（分 section） | **to_do × 23（全部混在一个 section）** |
| 管家点评 | heading_2 `🌙 今日管家点评` | 追加到末尾 |

**新模板特点：**
- 只有一个 `✅ Have Done List（已完成-from昨天 To Do）` heading_2
- 下面直接跟 23 个 to_do items（习惯打卡 + 客户开发任务全部混在一起）
- 没有 `🏋️ N 项习惯打卡` 子 section
- 解析策略：按「第一个 heading_2 之后的所有 to_do」统计，不要按 section 名匹配

**2026.6.28 实测数据：**
- 总 to_do：23 项（全部未勾选，新模板第一天）
- 其中习惯类：约 16 项（不含 Clients 子任务）
- 其中客户开发类：约 7 项

### 日记标题格式（2026-06-10 实测）

蛮子的日记标题格式：**`YYYY.M.D 📓高能量女孩👧日记📒`**（含 emoji）
示例：`2026.6.10 📓高能量女孩👧日记📒`

搜索时用 `"日记"` 作为关键词即可匹配，不需要完整标题。`last_edited_time` 排序能可靠地让今日页面排在最前。

**搜索结果判断经验**（2026-06-10）：
- `properties: {}` 的 page 说明是 linked database 的入口，不要用
- 普通日记 page 的 `properties` 里有 `title` 字段但 `title[0].plain_text` 可能是空字符串（emoji 标题 API 读法特殊），应以 page 的 `object == 'page'` 和 `last_edited_time` 为准
- **最稳妥策略**：`sort: {"direction": "descending", "timestamp": "last_edited_time"}` + 取第一个 `object == 'page'` 的结果

### ⚠️ 重复标题陷阱（2026-06-13 新发现）

同一天可能存在 **2-3 个同名日记页面**（如 `2026.6.12 高能量女孩👧日记📒` 出现了3个），原因可能是模板复制或手动创建副本书。`last_edited_time` 排序会优先返回最近编辑的那个，但不保证是"今天新建"的那个。

**今日页面查找策略**：
1. 在 `results` 数组中多扫几项，不要只取 `[0]`
2. 结合 page 的 `created_time` 日期判断（今日日期在标题 "YYYY.M.D" 中）
3. 如果不确定哪个是今日新建页面，多读几个候选 page 的 blocks 对比 sections 结构

```python
# 更稳妥的今日页面筛选
today_prefix = "2026.6.13"  # 动态计算：date.today().strftime('%Y.%-m.%-d')
for r in results.get('results', []):
    if r.get('object') != 'page':
        continue
    created = r.get('created_time', '')[:10]  # '2026-06-13'
    props = r.get('properties', {})
    title_arr = props.get('title', [])
    title_text = ''.join(t.get('plain_text', '') for t in title_arr)
    if today_prefix in title_text or today_prefix.replace('.', '-') in title_text:
        page_id = r['id']
        break
```

## 完整流程

```python
import subprocess, json, datetime

NOTION_TOKEN = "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"

def run_curl(method, url, payload=None):
    with open('/tmp/notion_req.json', 'w', encoding='utf-8') as f:
        json.dump(payload or {}, f, ensure_ascii=False, indent=2)
    cmd = [
        'curl', '-s', '-X', method, url,
        '-H', f"Authorization: Bearer {NOTION_TOKEN}",
        '-H', 'Notion-Version: 2025-09-03',
        '-H', 'Content-Type: application/json; charset=utf-8',
        '--data-binary', '@/tmp/notion_req.json',
        '--tlsv1.3'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return json.loads(result.stdout)

# ── 步骤1：搜索今日日记 page_id ─────────────────────────────────────────────
results = run_curl('POST', "https://api.notion.com/v1/search",
    {"query": "日记", "filter": {"property": "object", "value": "page"},
     "sort": {"direction": "descending", "timestamp": "last_edited_time"}}
)
for r in results.get('results', []):
    if r.get('object') == 'page':
        page_id = r['id']
        break
```python
# ── 步骤2：读取所有 blocks（含递归）─────────────────────────────────────────
def get_blocks(block_id):
    result = run_curl('GET', f"https://api.notion.com/v1/blocks/{block_id}/children?page_size=100")
    blocks = result.get('results', [])
    for b in blocks:
        if b.get('has_children'):
            blocks.extend(get_blocks(b['id']))
    return blocks

blocks = get_blocks(page_id)
```

**⚠️ 嵌套 to_do children 必须单独读取**：习惯打卡 section 中的某些 to_do 项（如 `⭐📈 Clients 2h⭐`）是父 block，内含 `⭐at least one person-F2F`、`⭐5 phone calls` 等子 to_do。直接 `GET /blocks/{page_id}/children` 返回的只是父 block，不含子项。判断依据：`has_children: true` 的 block 需二次 GET。

```python
# 补读嵌套 children（追加到 blocks 列表）
for b in blocks:
    if b.get('has_children') and b.get('type') == 'to_do':
        children = run_curl('GET', f"https://api.notion.com/v1/blocks/{b['id']}/children?page_size=100")
        for c in children.get('results', []):
            c['_parent_id'] = b['id']  # 标记父项，方便后续解析
        blocks.extend(children.get('results', []))
```
# ── 步骤3：解析内容 ─────────────────────────────────────────────────────────
current_section = None
section_stats = {}
for b in blocks:
    t = b.get('type')
    if t == 'heading_1':
        current_section = 'h1'
    elif t == 'heading_2':
        txt = ''.join(r.get('plain_text','') for r in b.get('heading_2',{}).get('rich_text',[]))
        current_section = txt
        section_stats[current_section] = {'total': 0, 'checked': 0}
        print(f"\n## {txt}")
    elif t in ('to_do', 'paragraph') and current_section:
        raw = b.get(t, {})
        rt = raw.get('rich_text', [])
        txt = ''.join(r.get('plain_text', '') for r in rt)
        checked = raw.get('checked', None) if t == 'to_do' else None
        if current_section in section_stats and checked is not None:
            section_stats[current_section]['total'] += 1
            if checked:
                section_stats[current_section]['checked'] += 1
        status = f"[{'✅' if checked else '⬜'}]" if checked is not None else ""
        print(f"  {status} {txt}")
```

### 日记页面结构（参考）

| Section | Block type | 说明 |
|---------|-----------|------|
| 💭 Thoughts | heading_1 | 核心感悟 |
| ✅ Have Done | heading_2 | 昨日 To Do 完成情况，to_do.checked=True |
| 📋 To Do | heading_2 | 明日计划，to_do（供明日检视） |
| 🏋️ 20 项习惯打卡 | heading_2 | to_do × N（N 以实际读取为准） |
| 🌙 今日管家点评 | heading_2 | **管家写入位置** |
| 💡 明日建议 | heading_2 | bulleted_list_item |

### ⚠️ 2026-06-30 新发现：空白 placeholder to_do 混入真实项

**现象**：新模板（2026-06-28 及之后）的 `📋 To Do（明日计划）` section 内含有 **空字符串 to_do**（rich_text 为 `''`），这些是 Notion 模板占位符，非真实任务。

**示例（2026-06-30 实测）**：
```
to_do: [✓] 大蝌蚪-搬家！
to_do: [✓] 永隆开户攻略-清早发送
to_do: [○] 自媒体矩阵打造（公众号后台回复设计）
to_do: [○] 咨询产品上架微店
to_do: [○] 红姐——产品计划书对比
to_do: [✓] 熊艳华资料更改（资产证明）
to_do: [○]  ← 空白 placeholder
to_do: [○]  ← 空白 placeholder
to_do: [○]  ← 空白 placeholder
```

**过滤逻辑**：解析 to_do 时跳过 `''.join(rich_text) == ''` 的项：
```python
for b in blocks:
    if b.get('type') == 'to_do':
        rt = b['to_do'].get('rich_text', [])
        txt = ''.join(r.get('plain_text', '') for r in rt)
        if not txt:  # 空白 placeholder，跳过
            continue
        # 处理真实 to_do ...
```

### 解析习惯打卡数量

实际模板有 **20项 to_do 混在一起**（2026-06-30 实测），分为两类：

**A. 17项习惯打卡**（在 `🏋️ 20 项习惯打卡` section 下）：
```
⭐📈 Clients 2h | 📈 Financial studies 1h | 📰 Macro News 1h
🤖 AI Study 1h | 📖 Reading 30min | ✍️ Writing 15min⁺
🏋️ Workout 30min⁺ | 😋 Chewing slowly 20times a bite
（+ 其他12项，以实际读取为准）
```

**B. 时间审计 to_do**（在 `⏱️ Time Audit 时间审计大师` section 下）：
```
📝 6:30-7:10「不躺平的钱」公众号写作（周二/四/五）
🎬 8:00-10:00「高能量女孩日记」录制+剪辑（周六）
📋 18:30-20:30 下周规划+工作复盘（周日）
```

**解析策略**：
- 先定位各 section 的 `heading_2`，以其为边界划分归属
- section 内只统计非空 to_do（跳过 blank placeholder）
- **不要硬编码数字**，以 section 内实际读取到的数量为准

## 写入管家点评

```python
review_blocks = [
    {"object": "block", "type": "heading_2",
     "heading_2": {"rich_text": [{"type": "text", "text": {"content": "🌙 今日管家点评"}}]}},
    {"object": "block", "type": "paragraph",
     "paragraph": {"rich_text": [{"type": "text", "text": {"content": "管家点评正文，50-100字，温暖有温度，像朋友聊天，不说教。发现亮点就夸，做得不好的温和提醒。"}}]}},
    {"object": "block", "type": "heading_2",
     "heading_2": {"rich_text": [{"type": "text", "text": {"content": "💡 明日建议"}}]}},
    {"object": "block", "type": "bulleted_list_item",
     "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": "建议1"}}]}},
    {"object": "block", "type": "bulleted_list_item",
     "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": "建议2"}}]}}
]

payload = {"children": review_blocks}
run_curl('PATCH', f"https://api.notion.com/v1/blocks/{page_id}/children", payload)
```

⚠️ Notion API 只允许向页面**末尾追加** blocks，无法插入中间位置。管家点评直接追加到末尾即可。

## 飞书推送（可选）

**已验证方法**（2026-06-07 实测有效，2026-06-10 验证通过，2026-06-30 更新凭证）：

```python
import requests, json

FEISHU_APP_ID = "cli_aa9abc638cf91bb4"
FEISHU_APP_SECRET = "2anV19EgpXL3r14ITxgoug2yatBn2eut"
FEISHU_CHAT_ID = "oc_d8b1a9b0a48a1756c84d97444b83ddb5"  # 蛮子の自我管理群

# 获取 tenant_access_token（有效期2小时，每次发消息前重新获取）
r = requests.post(
    "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
    json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET}
)
token = r.json()['tenant_access_token']

# 发送消息到群聊
payload = {
    "receive_id": FEISHU_CHAT_ID,
    "msg_type": "text",
    "content": json.dumps({"text": "🌙 晚间总结\n\nTo Do：3/5 完成\n💡 建议：..."})
}
r = requests.post(
    "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id",
    json=payload,
    headers={"Authorization": f"Bearer {token}"}
)
# 成功：r.json()['code'] == 0
```

**关键提醒**：
- `Content-Type: application/json` 不需要手动设置，`requests.post(json=payload)` 自动处理
- `content` 必须是 `json.dumps({"text": "..."})`，即 JSON 序列化后的字符串，不能传普通 dict
- 用 `chat_id` 而非 `open_id`，因为是发到群聊
- token 有效期2小时，飞书推送失败不影响 Notion 写入

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| 数据库 query 返回 400 `invalid_request_url` | 用了 linked database 的 id 直接 query | 用 `/search` API 按标题查 page，不依赖数据库 filter |
| `validation_error: path.block_id should be a valid uuid` | 使用了截断的8字符 ID | search API 返回的 id 本身就是完整 UUID，直接使用 |
| `GET /pages/{id}` 返回 null 时间戳 | linked database 页面的 page 对象 created_time/last_edited_time 为 null | 用 `/search` API 获取页面元数据（时间戳在 search 结果里是正常的） |
| 飞书推送 code 99992361 | open_id cross app 限制 | 飞书推送失败不影响 Notion 写入，记录日志即可 |
| 空 to_do 被误解析 | to_do 的 rich_text 为 `[]`，text 为 `''` | 用 `''.join(r.get('plain_text','') for r in rich_text)` 提取 |
| search 返回的第一个结果是 linked database | linked database 的入口也是 `object: "page"` 但 properties 为空 | 遍历 results 找第一个 `object == 'page'` 且有实际内容的 |
| `json.JSONDecodeError: Invalid control character` | Notion API 返回的大 JSON（含 emoji/特殊字符）中嵌入了控制字符（`\x01` 等），导致 json.loads 失败 | 解析前先清理：过滤掉 `ord(c) < 32` 且不在 `\n\r\t` 中的字符，或用 `json_parse()`（hermes_tools 内置，严格=False） |
| JSON decode fails on blocks larger than ~50KB | Notion API 返回大页面时，raw JSON 包含非标准控制字符 | 读取到文件后分 line 清理：clean_line = ''.join(c for c in line if ord(c) >= 32 or c in '\n\r\t')，再拼接后 json.loads |