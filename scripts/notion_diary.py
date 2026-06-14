#!/usr/bin/env python3
import subprocess, json, time, ssl

NOTION_TOKEN = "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"
NEW_PAGE_ID = "374cd9aa-41cc-81ac-9ac2-f7e64ea1bac9"
TEMPLATE_PAGE_ID = "34acd9aa-41cc-8194-8639-cae39559b759"

def notion_fetch(method, endpoint, data=None):
    url = f"https://api.notion.com{endpoint}"
    cmd = ["curl", "-s", "-X", method,
           "-H", f"Authorization: Bearer {NOTION_TOKEN}",
           "-H", "Content-Type: application/json",
           "-H", "Notion-Version: 2022-06-28"]
    if data:
        cmd += ["-d", json.dumps(data)]
    cmd.append(url)
    for attempt in range(5):
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return json.loads(result.stdout)
        except Exception as e:
            if attempt < 4:
                time.sleep(3 + attempt * 2)
            else:
                raise

# Get synced block
top = notion_fetch("GET", f"/v1/blocks/{TEMPLATE_PAGE_ID}/children?page_size=100")
synced = next(b for b in top['results'] if b['type'] == 'synced_block')

# Fetch all children
all_children = []
cursor = None
while True:
    params = f"?page_size=100"
    if cursor:
        params += f"&start_cursor={cursor}"
    result = notion_fetch("GET", f"/v1/blocks/{synced['id']}/children{params}")
    all_children.extend(result['results'])
    cursor = result.get('next_cursor')
    if not cursor or not result.get('has_more'):
        break

print(f"Children: {len(all_children)}")

def clean_block(block):
    block_type = block['type']
    content = block.get(block_type, {})
    allowed = {k: v for k, v in content.items()
               if k not in ('id', 'synced_from', 'created_by', 'last_edited_by', 'created_time', 'last_edited_time')}
    return {"object": "block", "type": block_type, block_type: allowed}

clean_blocks = [clean_block(b) for b in all_children]

# Append in batches
for i in range(0, len(clean_blocks), 10):
    batch = clean_blocks[i:i+10]
    result = notion_fetch("PATCH", f"/v1/blocks/{NEW_PAGE_ID}/children", {"children": batch})
    print(f"Batch {(i//10)+1}/{(len(clean_blocks)+9)//10}: {len(batch)} blocks")
    time.sleep(2)

print("ALL_DONE")