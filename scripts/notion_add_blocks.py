import json, urllib.request

url = "https://api.notion.com/v1/blocks/371cd9aa-41cc-81ed-a114-e470a21178bb/children"

children = [
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "本次扫描范围：5月30日-31日对话记录"}}]}},
    {"object": "block", "type": "divider", "divider": {}},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "本期悬案：0条", "annotations": {"bold": True, "color": "green"}}}]}},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "扫描结果：最近两日对话以晨报任务和简短确认回复为主，未发现悬而未决的事项、未完成的任务或待跟进承诺。"}}]}},
    {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": "主要会话类型：晨报cron任务（3条）、资讯存Notion确认（1条）、研学营HTML文档处理"}}]}},
    {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": "已确认事项：资讯存Notion标准（附链接+按需打标签+按内容类型分类），暂时就这样"}}]}},
    {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "如有遗漏事项，蛮子可以随时告知，我来补充。", "annotations": {"italic": True}}}]}},
]

payload = {"children": children}

data = json.dumps(payload).encode()
req = urllib.request.Request(url, data=data, headers={
    "Authorization": "Bearer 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",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}, method="PATCH")

with urllib.request.urlopen(req) as resp:
    result = json.load(resp)
    print(json.dumps(result, ensure_ascii=False, indent=2))
