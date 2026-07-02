# 日记创建参考脚本

**用途**：从模板页面复制完整结构，创建当日日记。

## 关键常量

```python
NOTION_TOKEN = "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"
DIARY_DB_ID  = "318cd9aa-41cc-8098-803e-ed230c9c7e80"   # Everyday's Journal
TEMPLATE_ID  = "34acd9aa-41cc-8194-8639-cae39559b759"   # 【模板】2026.4.1
```

## 模板结构（2026.6.26 实测 ✅）

模板 `34acd9aa-41cc-8194-8639-cae39559b759` **无 synced_block**，直接是 112 个平级 blocks：
`paragraph×38 + heading_1×1 + heading_2×12 + to_do×29 + bulleted_list_item×26 + callout×1`。

读取：`GET /blocks/{TEMPLATE_ID}/children?page_size=100` + follow `has_more` + `next_cursor` 取完所有 blocks（总数 >100）。

## 完整脚本

```python
import urllib.request, json, time, ssl
from datetime import date

TOKEN = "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"
DB_ID = "318cd9aa-41cc-8098-803e-ed230c9c7e80"
TPL_ID = "34acd9aa-41cc-8194-8639-cae39559b759"

def nr(method, path, data=None):
    url = f"https://api.notion.com/v1{path}"
    req = urllib.request.Request(url, method=method)
    req.add_header("Authorization", f"Bearer {TOKEN}")
    req.add_header("Notion-Version", "2022-06-28")
    req.add_header("Content-Type", "application/json")
    if data:
        req.data = json.dumps(data).encode()
    ctx = ssl.create_default_context()
    ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        return json.loads(r.read())

today = date.today()
today_str = today.strftime("%Y.%-m.%-d").replace(".0", ".")   # "2026.6.26"
today_iso = today.isoformat()                                   # "2026-06-26"

# 1. 查询今天是否已存在
pages = nr("POST", f"/databases/{DB_ID}/query", {
    "filter": {"property": "Date", "date": {"equals": today_iso}}
}).get("results", [])

PAGE_ID = None
if pages:
    PAGE_ID = pages[0]["id"]
    existing_children = nr("GET", f"/blocks/{PAGE_ID}/children").get("results", [])
    if existing_children:
        print(f"已存在且有内容，跳过"); exit()
    print(f"已存在但为空，将写入 blocks")

if not PAGE_ID:
    # 2. 读取模板 blocks（直接读顶层，无 synced_block；需 follow cursor）
    all_blocks = []
    cursor = None
    while True:
        path = f"/blocks/{TPL_ID}/children?page_size=100"
        if cursor:
            path += f"&start_cursor={cursor}"
        result = nr("GET", path)
        all_blocks.extend(result.get("results", []))
        if not result.get("has_more"):
            break
        cursor = result.get("next_cursor")
    print(f"模板 blocks: {len(all_blocks)}")

    # 3. 创建日记页面
    new_page = nr("POST", "/pages", {
        "parent": {"database_id": DB_ID},
        "properties": {
            "Name": {"title": [{"text": {"content": f"{today_str} 📓高能量女孩👧日记📒"}}]},
            "Date": {"date": {"start": today_iso}}
        }
    })
    PAGE_ID = new_page["id"]
    print(f"新页面: {PAGE_ID[:8]}")

    # 4. 清理 blocks（推荐方式）：
    #    只保留 type + {type: {rich_text, color, checked, icon等}}，剔除所有元数据
    #    paragraph/toggle 块的 icon 字段会报 400，写入前必须删除
    #    数据库/页面 mention 类型 rich_text 项必须保留其 mention 结构
    def minimal_block(b):
        bt = b.get("type")
        content = b.get(bt, {})
        result = {"object": "block", "type": bt}
        if bt == "paragraph":
            result["paragraph"] = {
                "rich_text": _copy_rich_text(content.get("rich_text", [])),
                "color": content.get("color", "default")
            }
        elif bt in ("heading_1", "heading_2", "heading_3"):
            result[bt] = {
                "rich_text": _copy_rich_text(content.get("rich_text", [])),
                "color": content.get("color", "default"),
                "is_toggleable": content.get("is_toggleable", False)
            }
        elif bt == "to_do":
            result["to_do"] = {
                "rich_text": _copy_rich_text(content.get("rich_text", [])),
                "checked": content.get("checked", False),
                "color": content.get("color", "default")
            }
        elif bt in ("bulleted_list_item", "numbered_list_item"):
            result[bt] = {
                "rich_text": _copy_rich_text(content.get("rich_text", [])),
                "color": content.get("color", "default")
            }
        elif bt == "callout":
            result["callout"] = {
                "rich_text": _copy_rich_text(content.get("rich_text", [])),
                "icon": content.get("icon"),   # callout.icon 允许且正确
                "color": content.get("color", "default")
            }
        elif bt == "synced_block":
            result["synced_block"] = {"synced_from": content.get("synced_from")}
        elif bt == "quote":
            result["quote"] = {
                "rich_text": _copy_rich_text(content.get("rich_text", [])),
                "color": content.get("color", "default")
            }
        else:
            # fallback: 尽量保留 rich_text
            result[bt] = {"rich_text": _copy_rich_text(content.get("rich_text", []))}
        return result

    def _copy_rich_text(rt_list):
        """深拷贝 rich_text，处理 database mention 等特殊类型"""
        result = []
        for rt in rt_list:
            rt_type = rt.get("type")
            item = {"type": rt_type}
            if rt_type == "text":
                item["text"] = {
                    "content": rt.get("text", {}).get("content", ""),
                    "link": rt.get("text", {}).get("link")
                }
            elif rt_type == "mention":
                mention = rt.get("mention", {})
                mt = mention.get("type")
                if mt == "page":
                    item["mention"] = {"type": "page", "page": {"id": mention["page"]["id"]}}
                elif mt == "database":
                    # database mention 无法通过 API 创建，转为纯文本
                    plain = rt.get("plain_text", "")
                    item = {"type": "text", "text": {"content": plain, "link": None}}
                elif mt == "date":
                    item["mention"] = {"type": "date", "date": mention.get("date")}
                elif mt == "user":
                    item["mention"] = {"type": "user", "user": mention.get("user")}
                else:
                    plain = rt.get("plain_text", "")
                    item = {"type": "text", "text": {"content": plain, "link": None}}
            if "annotations" in rt:
                item["annotations"] = rt["annotations"]
            result.append(item)
        return result

    all_blocks = [minimal_block(b) for b in all_blocks]

# 5. 批量写入（每批 ≤25，间隔 0.5s）
BATCH = 25
total = 0
for i in range(0, len(all_blocks), BATCH):
    batch = all_blocks[i:i+BATCH]
    resp = nr("PATCH", f"/blocks/{PAGE_ID}/children", {"children": batch})
    written = len(resp.get("results", []))
    total += written
    time.sleep(0.5)
print(f"写入 {total} blocks")
```

## 已知限制

- **paragraph/heading icon**：Notion API 禁止在这几类 block 上设置 icon，创建前需剔除（见 `minimal_block`）
- **database mention rich_text 项**：无法通过 API 创建，API 会报 `mention should be defined`，必须转为纯文本（见 `_copy_rich_text`）
- **callout.icon**：必须写在 `callout.icon = {"emoji": "💡"}`，不能写在 `callout.emoji`
- **batch 大小**：每批 ≤25，间隔 ≥0.5s 更稳定；100 批量写入会报 400 `should be ≤ 100`
- **模板总数 >100**：必须 follow cursor 遍历全部 blocks，不能假设一次 GET 返回全部
- **urllib PATCH 行为**：在 `execute_code` 中用 urllib 写 blocks 时，如果 URL 参数处理有问题可能报 `400 invalid_request_url`，`requests.patch` 更可靠；subprocess curl 加 `--tlsv1.3` 也有效
