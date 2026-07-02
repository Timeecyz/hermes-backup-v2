# Notion API 参考 — 蛮子专用 DB 信息

## 已验证可用的 Database

| DB | ID | 用途 |
|----|----|------|
| 学习库（读书/播客/课程笔记） | `349cd9aa-41cc-8017-a0f9-ff07a4a76b7d` | 销售练习、学习笔记 |
| 蛮子日记 / Quick Notes | `318cd9aa-41cc-8098-803e-ed230c9c7e80` | 每日日记 |
| 每日财经资讯存储 | `35ccd9aa-41cc-80f2-b550e111aeceb6bd` | 财经日报 |
| 不躺平的钱视频号脚本 | `35ccd9aa-41cc-8056-acac-000c96f6ecf0` | 视频脚本 |

> ⚠️ 用户分享的 URL 中的 DB ID（如 `35ccd9aa41cc8056acac000c96f6ecf0`）不一定能访问，需先验证 integration 共享状态。

## 学习库属性（精确名）

```
文档-命名规则-期数.播客/书籍名字.节目名称.摘抄  (title)
领域  (multi_select)
Tags  (multi_select)
Date  (date)
```

## API Token

```
NOTION_TOKEN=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
```

## 验证连接

```bash
curl -s https://api.notion.com/v1/databases/349cd9aa-41cc-8017-a0f9-ff07a4a76b7d \
  -H "Authorization: Bearer $NOTION_TOKEN" \
  -H "Notion-Version: 2022-06-28" | jq '.title, [.properties | keys]'
```

## 写入 Blocks（Python / urllib）

```python
import urllib.request, json, time

NOTION_TOKEN = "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"
page_id = "37acd9aa-41cc-8155-a4f5-c2089f2dfe5a"  # 保留连字符
BLOCK_URL = f"https://api.notion.com/v1/blocks/{page_id}/children"

headers = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

blocks = [
    {"object": "block", "type": "heading_2", "heading_2": {"rich_text": [{"text": {"content": "标题"}}]}},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "内容"}}]}},
    {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": "列表项"}}]}},
]

for i in range(0, len(blocks), 10):
    batch = blocks[i:i+10]
    body = json.dumps({"children": batch}).encode("utf-8")
    req = urllib.request.Request(BLOCK_URL, data=body, headers=headers, method="PATCH")
    with urllib.request.urlopen(req) as r:
        result = json.loads(r.read())
    print(f"Batch {i//10+1}: {len(result.get('results', []))} blocks")
    time.sleep(1)
```

## 创建 Page 模板

```python
page_payload = {
    "parent": {"database_id": "349cd9aa-41cc-8017-a0f9-ff07a4a76b7d"},
    "properties": {
        "文档-命名规则-期数.播客/书籍名字.节目名称.摘抄": {
            "title": [{"text": {"content": "页面标题"}}]
        }
    }
}
req = urllib.request.Request(
    "https://api.notion.com/v1/pages",
    data=json.dumps(page_payload).encode(),
    headers={"Authorization": f"Bearer {NOTION_TOKEN}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
)
with urllib.request.urlopen(req) as r:
    data = json.loads(r.read())
page_id = data["id"]  # 如 37acd9aa-41cc-8155-a4f5-c2089f2dfe5a
```