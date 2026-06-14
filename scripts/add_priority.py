import os, urllib.request, json

NOTION_API_KEY = os.environ.get("NOTION_API_KEY", os.environ.get("NOTION_TOKEN", ""))

PAGE_ID = "36ccd9aa-41cc-812c-b890-ea8ddc8e6323"
TODO_BLOCK = "36ccd9aa-41cc-81f9-aa8f-dc144f7769ba"

items = [
    {"object": "block", "type": "heading_3", "heading_3": {"rich_text": [{"text": {"content": "🎯 今日Top 3 优先级"}}], "after": TODO_BLOCK},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "1. ________________________________"}}], "after": TODO_BLOCK},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "2. ________________________________"}}], "after": TODO_BLOCK},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "3. ________________________________"}}], "after": TODO_BLOCK},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "规则：做完 Top1 之前，不看微信"}}], "after": TODO_BLOCK},
]

data = json.dumps({"children": items}).encode()

req = urllib.request.Request(
    "https://api.notion.com/v1/blocks/{}/children".format(PAGE_ID),
    data=data,
    headers={"Authorization": "Bearer " + NOTION_API_KEY, "Notion-Version": "2025-09-03", "Content-Type": "application/json"},
    method="PATCH"
)
try:
    with urllib.request.urlopen(req) as resp:
        d = json.loads(resp.read())
        print("SUCCESS - blocks added:", len(d.get("results", [])))
except urllib.error.HTTPError as e:
    print("HTTPError:", e.code, e.read().decode()[:300])
