# 日记管家点评 — append blocks 正确姿势（2026.6.23 验证）

## 问题背景

日记页面已有 100+ blocks，要向末尾追加「🌙 今日管家点评」+ 点评正文 + 明日建议。

## 核心发现

**append blocks 到已有大量 blocks 的页面，必须传 `after` 参数指明插入位置。**

```
PATCH /v1/blocks/{page_id}/children
Body: {"children": [...new blocks...], "after": "<最后一个已有block的UUID>"}
```

**`after` 必须是真实 UUID 字符串**，传 `"last"` 会报错：
```
body.position.after_block.id should be a valid uuid, instead was "last"
```

## 完整 Python 脚本（requests 版本，已验证）

```python
import requests
import json

NOTION_TOKEN = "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"
NOTION_VER   = "2025-09-03"
PAGE_ID      = "<今日日记page_id>"

# ── 步骤1：获取当前页面所有 blocks，找到最后一个 block ID
url = f"https://api.notion.com/v1/blocks/{PAGE_ID}/children?page_size=100"
headers = {"Authorization": f"Bearer {NOTION_TOKEN}", "Notion-Version": NOTION_VER}

r = requests.get(url, headers=headers)
data = r.json()
all_blocks = data.get("results", [])
while data.get("has_more"):
    cursor = data.get("next_cursor")
    r = requests.get(f"{url}&cursor={cursor}", headers=headers)
    data = r.json()
    all_blocks.extend(data.get("results", []))

last_block_id = all_blocks[-1]["id"]

# ── 步骤2：构建管家点评 blocks
review_blocks = [
    {"type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": "🌙 今日管家点评"}}]}},
    {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": "管家点评正文，50-100字，温暖有温度。"}}]}},
    {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": "建议1"}}]}},
    {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": "建议2"}}]}}
]

# ── 步骤3：PATCH 追加（传 after=last_block_id）
append_url = f"https://api.notion.com/v1/blocks/{PAGE_ID}/children"
payload = {"children": review_blocks, "after": last_block_id}

r = requests.patch(append_url, json=payload, headers=headers)
result = r.json()

if result.get("results"):
    print(f"✅ 成功写入 {len(result['results'])} 个 blocks")
elif result.get("code"):
    print(f"❌ 错误: {result['code']} {result['message']}")
```

## 已知坑

| 坑 | 原因 | 解法 |
|----|------|------|
| `400 invalid_request_url` on POST | blocks 端点必须用 PATCH | `requests.patch` 而非 `requests.post` |
| `after: "last"` → validation_error | "last" 不是合法 UUID | 必须先 GET 得到最后一 block 的 UUID |
| `400 invalid_request_url` on urllib PATCH | urllib PATCH URL 处理有问题 | 用 `requests.patch` |
| 分页 cursor 位置错误 | cursor 应在 URL query string | `GET ...?page_size=100&cursor={cursor}` |

## 相关 SKILL.md 段落

`productivity/notion` SKILL.md — 「Append blocks 到页面末尾的正确姿势（2026.6.23 实测）」
