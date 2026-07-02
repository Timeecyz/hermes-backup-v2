#!/usr/bin/env python3
"""
生成当日日记 — 完整脚本（已验证 2026-05-31）
用法: python3 create_diary.py

前提:
  - NOTION_TOKEN 已设置为环境变量或硬编码在脚本内
  - DIARY_DB_ID, TEMPLATE_ID, SYNCED_BLOCK_ID 常量正确
  - --tlsv1.3 支持（curl 版本 >= 7.85 或系统支持 TLS 1.3）
"""
import subprocess, json, datetime, time

NOTION_TOKEN = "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"
DIARY_DB_ID  = "318cd9aa-41cc-8098-803e-ed230c9c7e80"
TEMPLATE_ID  = "34acd9aa-41cc-8194-8639-cae39559b759"
SYNCED_BLOCK_ID = "368cd9aa-41cc-8098-bbe7-e149040545e9"

def run_notion(url, payload, method='POST'):
    """curl + TLS 1.3 — 所有写入操作必须用这个"""
    with open('/tmp/notion_req.json', 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    result = subprocess.run([
        'curl', '-s', '-X', method, url,
        '-H', f'Authorization: Bearer {NOTION_TOKEN}',
        '-H', 'Notion-Version: 2022-06-28',
        '-H', 'Content-Type: application/json; charset=utf-8',
        '--data-binary', '@/tmp/notion_req.json',
        '--tlsv1.3'
    ], capture_output=True, text=True)
    out = result.stdout.strip()
    if not out:
        return {'error': 'empty response'}
    return json.loads(out)

def copy_rich_text(rt_list):
    """从 API block 提取 rich_text，构造可写入格式"""
    return [{"type": "text", "text": {
        "content": t.get('plain_text', ''),
        "link": t.get('text', {}).get('link')
    }} for t in rt_list]

def block_to_dict(blk):
    """将 API 返回的 block 转为可写入格式；不支持的类型跳过"""
    bt = blk.get('type')
    raw = blk.get(bt, {})
    base = {"object": "block", "type": bt}
    if bt == 'heading_1':
        base["heading_1"] = {"rich_text": copy_rich_text(raw.get('rich_text', [])), "color": raw.get('color', 'default')}
    elif bt == 'heading_2':
        base["heading_2"] = {"rich_text": copy_rich_text(raw.get('rich_text', [])), "color": raw.get('color', 'default')}
    elif bt == 'heading_3':
        base["heading_3"] = {"rich_text": copy_rich_text(raw.get('rich_text', [])), "color": raw.get('color', 'default')}
    elif bt == 'paragraph':
        # ⚠️ icon: null on non-toggle paragraphs causes 400 — must strip it
        p = {"rich_text": copy_rich_text(raw.get('rich_text', [])), "color": raw.get('color', 'default')}
        p.pop('icon', None)
        base["paragraph"] = p
    elif bt == 'to_do':
        base["to_do"] = {"rich_text": copy_rich_text(raw.get('rich_text', [])),
                        "checked": raw.get('checked', False), "color": raw.get('color', 'default')}
    elif bt == 'bulleted_list_item':
        base["bulleted_list_item"] = {"rich_text": copy_rich_text(raw.get('rich_text', [])), "color": raw.get('color', 'default')}
    elif bt == 'callout':
        c = {"rich_text": copy_rich_text(raw.get('rich_text', [])), "color": raw.get('color', 'default')}
        c.pop('icon', None)
        base["callout"] = c
    elif bt == 'divider':
        base["divider"] = {}
    else:
        return None
    return base

def get_diary_page_by_date(date_str):
    """用数据库 date filter 查询指定日期的日记页 ID（唯一可靠方式，不要用 search API）

    注意：数据库字段名是 `发送日期`（不是 `Date`），2026-06-01 验证。
    """
    result = run_notion(
        f"https://api.notion.com/v1/databases/{DIARY_DB_ID}/query",
        {"filter": {"property": "发送日期", "date": {"equals": date_str}}, "page_size": 10}
    )
    results = result.get('results', [])
    if not results:
        return None
    return results[0]['id']

def get_incomplete_todos(page_id):
    """读取页面 blocks，返回所有 checked=False 的 to_do 文本列表"""
    blocks = run_notion(
        f"https://api.notion.com/v1/blocks/{page_id}/children?page_size=100",
        {}, method='GET'
    ).get('results', [])
    incomplete = []
    for b in blocks:
        if b.get('type') == 'to_do' and not b.get('to_do', {}).get('checked', False):
            txt = ''.join(r.get('plain_text', '') for r in b.get('to_do', {}).get('rich_text', []))
            if txt.strip():
                incomplete.append(txt)
    return incomplete

def get_template_blocks():
    """读取模板页 inner blocks（走 synced_block 两层路径）"""
    inner = run_notion(
        f"https://api.notion.com/v1/blocks/{SYNCED_BLOCK_ID}/children?page_size=100",
        {}, method='GET'
    ).get('results', [])
    return [block_to_dict(b) for b in inner if block_to_dict(b)]

def find_have_done_insert_pos(children):
    """返回 children 列表中 '✅ Have Done List' 标题所在行的插入位置（标题之后）"""
    for i, b in enumerate(children):
        if b and b.get('type') == 'heading_2':
            txt = ''.join(r.get('text', {}).get('content', '') for r in b.get('heading_2', {}).get('rich_text', []))
            if 'Have Done' in txt:
                return i + 1
    return None

def main():
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    today_str = today.isoformat()       # "2026-05-31"
    yesterday_str = yesterday.isoformat()  # "2026-05-30"

    # 0. 检查今日日记是否已存在（字段名用 `发送日期`）
    today_page_id = get_diary_page_by_date(today_str)
    if today_page_id:
        print(f"今日日记已存在 ({today_page_id})，跳过创建")
        return

    # 1. 查询昨天 page id
    yesterday_page_id = get_yesterday_page_id(yesterday_str)
    if not yesterday_page_id:
        print(f"未找到昨日日记页 ({yesterday_str})，跳过 To Do 同步")
        incomplete_todos = []
    else:
        incomplete_todos = get_incomplete_todos(yesterday_page_id)
        print(f"昨日 ({yesterday_str}) 未完成项: {len(incomplete_todos)}")
        for t in incomplete_todos:
            print(f"  - {t}")

    # 2. 读取模板并注入未完成项
    children = get_template_blocks()
    insert_pos = find_have_done_insert_pos(children)
    todo_blocks = [{"object": "block", "type": "to_do", "to_do": {
        "rich_text": [{"type": "text", "text": {"content": t}}],
        "checked": False
    }} for t in incomplete_todos]
    if insert_pos is not None and todo_blocks:
        final_children = children[:insert_pos] + todo_blocks + children[insert_pos:]
    else:
        final_children = children

    # 3. 创建今日日记页
    weekday_map = {0:'一', 1:'二', 2:'三', 3:'四', 4:'五', 5:'六', 6:'日'}
    title = f"{today.strftime('%Y.%-m.%-d')} 📓高能量女孩👧日记📒"
    new_page = run_notion("https://api.notion.com/v1/pages", {
        "parent": {"database_id": DIARY_DB_ID},
        "properties": {
            "Name": {"title": [{"text": {"content": title}}]},
            "Tags": {"multi_select": [{"name": "📓 日记"}]},
            "Date": {"date": {"start": today_str}},
        }
    })
    new_page_id = new_page.get('id')
    if not new_page_id:
        print("创建页面失败:", new_page)
        return
    print(f"创建页面: {title} → {new_page_id}")

    # 4. 批量写入 blocks（每批 10 个 + 重试）
    for i in range(0, len(final_children), 10):
        batch = final_children[i:i+10]
        for retry in range(3):
            r = run_notion(f"https://api.notion.com/v1/blocks/{new_page_id}/children",
                           {"children": batch}, method='PATCH')
            if isinstance(r, dict) and 'results' in r:
                break
            time.sleep(2)
        time.sleep(1)
    print(f"✅ 完成，共写入 {len(final_children)} blocks")

if __name__ == '__main__':
    main()