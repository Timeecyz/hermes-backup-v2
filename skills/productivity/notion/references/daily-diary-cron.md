# 日记定时任务执行记录

## 2026.6.30 执行结果

| 步骤 | 结果 |
|------|------|
| 查询今日是否存在 | 0条 → 创建新页面 |
| 创建日记页面 | ✅ `38ecd9aa-41cc-8118-a2db-cbab78fa2cf1` |
| 模板 block 总数 | 112 个（paragraph×43 + heading_1×1 + heading_2×12 + to_do×29 + bulleted_list_item×26 + callout×1） |
| 批量写入 | 5批×25，**全部成功**，共写入112个blocks |
| 飞书通知 | ❌ webhook token invalid（改用 IM API） |

## 关键发现

### 1. 模板 block 总数更新（2026.6.30）
模板 `34acd9aa-41cc-8194-8639-cae39559b759` 直接是 **112个平级 blocks**，无 synced_block。分两次 GET 取完（100 + 12）。

### 2. paragraph.icon bug 在批量时爆发
- 单 block 测试：✅ 成功（单条 `paragraph` + `heading_1` 混合）
- 批量 10 条：✅ 成功
- 批量 11 条：❌ 400 — `"Cannot set icon on a paragraph block that is not a direct child of a tab block."`
- **根本原因**：`paragraph.icon` 字段（含 `null`）在 API 眼里是无效的，但只有批量时才会触发校验

### 3. 飞书 webhook 已失效
- webhook URL: `https://open.feishu.cn/open-apis/bot/v2/hook/e79e7760-03c7-415c-ae2e-c49e2552a89c`
- 错误: `code: 19001, msg: "param invalid: incoming webhook access token invalid"`
- **正确做法**：用 IM API + `tenant_access_token`（见 `references/diary-todo-sync.md`）

### 4. Python urllib PATCH 实际上可用
之前 skill 记载 urllib 对 append blocks 不稳定。今天实测 urllib PATCH **完全可用**（前提是 clean_block 过滤掉 paragraph.icon）。curl --tlsv1.3 方案仍然有效，作为 fallback。

## 执行脚本骨架

```python
import urllib.request, json
from datetime import date

NOTION_TOKEN = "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"
DATABASE_ID = "318cd9aa-41cc-8098-803e-ed230c9c7e80"
TEMPLATE_ID = "34acd9aa-41cc-8194-8639-cae39559b759"
today = date.today()
date_str = f"{today.year}.{today.month}.{today.day}"

def notion_headers():
    return {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

def clean_block(block):
    """过滤 paragraph/toggle 的 icon 字段，reset to_do.checked"""
    bt = block["type"]
    content = block.get(bt, {})
    new_content = {}
    for k, v in content.items():
        if k in ("children",) or v is None: continue
        if bt in ("paragraph", "toggle") and k == "icon": continue
        new_content[k] = v
    if bt == "to_do": new_content["checked"] = False
    return {bt: new_content}

def notion_get(url):
    req = urllib.request.Request(url, headers=notion_headers())
    with urllib.request.urlopen(req) as r: return json.loads(r.read())

def notion_post(url, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                  headers=notion_headers(), method="POST")
    with urllib.request.urlopen(req) as r: return json.loads(r.read())

def notion_patch(url, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers=notion_headers(), method="PATCH")
    with urllib.request.urlopen(req) as r: return json.loads(r.read())

# 1. 检查今日是否已存在
existing = notion_post(f"https://api.notion.com/v1/databases/{DATABASE_ID}/query",
                       {"filter": {"property": "Date", "date": {"equals": str(today)}}})
if existing['results']:
    print("今日已存在，跳过创建")
else:
    # 2. 创建日记页面
    new_page = notion_post("https://api.notion.com/v1/pages", {
        "parent": {"database_id": DATABASE_ID},
        "properties": {
            "Name": {"title": [{"text": {"content": f"{date_str} 📓高能量女孩👧日记📒"}}]},
            "Date": {"date": {"start": str(today)}}
        }
    })
    new_page_id = new_page['id']
    
    # 3. 读取模板 blocks（分页取完）
    all_blocks = []
    cursor = None
    while True:
        url = f"https://api.notion.com/v1/blocks/{TEMPLATE_ID}/children?page_size=100"
        if cursor: url += f"&start_cursor={cursor}"
        result = notion_get(url)
        all_blocks.extend(result['results'])
        if not result.get('has_more'): break
        cursor = result.get('next_cursor')
    
    # 4. 批量写入（25/批）
    children = [clean_block(b) for b in all_blocks]
    for i in range(0, len(children), 25):
        batch = children[i:i+25]
        notion_patch(f"https://api.notion.com/v1/blocks/{new_page_id}/children",
                    {"children": batch})
    print(f"写入完成: {len(children)} blocks")
```

## 飞书通知（正确方式）

⚠️ 不要用 webhook，用 IM API：
```python
# 获取 tenant_access_token（需 app_id + app_secret）
# 然后 POST https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id
# 完整方案见 diary-todo-sync.md
```
