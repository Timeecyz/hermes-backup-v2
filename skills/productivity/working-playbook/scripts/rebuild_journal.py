#!/usr/bin/env python3
"""
rebuild_journal.py — 重建当天完整日记到正确数据库

用法: python3 rebuild_journal.py

依赖: requests (标准环境已安装)

DB ID: 318cd9aa-41cc-8098-803e-ed230c9c7e80 (NOT the Quick Notes DB)
模板页: 34acd9aa-41cc-8194-8639-cae39559b759
"""
import requests
from datetime import date

NOTION_TOKEN = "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"
DATABASE_ID = "318cd9aa-41cc-8098-803e-ed230c9c7e80"
TEMPLATE_ID = "34acd9aa-41cc-8194-8639-cae39559b759"

H = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

today = date.today()
DATE_STR = today.isoformat()
DATE_DISPLAY = f"{today.year}.{today.month}.{today.day}"


def rt(text):
    return {"rich_text": [{"text": {"content": text}}]}


def td(text, checked=False):
    return {"type": "to_do", "to_do": {"rich_text": [{"text": {"content": text}}], "checked": checked}}


def h2(text):
    return {"type": "heading_2", "heading_2": rt(text)}


def h1(text):
    return {"type": "heading_1", "heading_1": rt(text)}


def para(text):
    return {"type": "paragraph", "paragraph": rt(text)}


def bull(text):
    return {"type": "bulleted_list_item", "bulleted_list_item": rt(text)}


def callout(text, emoji):
    return {"type": "callout", "callout": {"rich_text": [{"text": {"content": text}}],
                                          "icon": {"type": "emoji", "emoji": emoji}}}


def add_batch(pid, blocks_list):
    results = []
    for i in range(0, len(blocks_list), 10):
        batch = blocks_list[i:i+10]
        r = requests.patch(
            f"https://api.notion.com/v1/blocks/{pid}/children",
            headers=H,
            json={"children": batch}
        )
        if r.status_code != 200:
            print(f"Error at {i}: {r.text[:200]}")
        else:
            results.extend(r.json().get("results", []))
    return results


def get_all_blocks(page_id):
    """读取页面所有 blocks（自动处理分页）"""
    all_blocks = []
    cursor = None
    while True:
        params = {"page_size": 100}
        if cursor:
            params["start_cursor"] = cursor
        r = requests.get(
            f"https://api.notion.com/v1/blocks/{page_id}/children",
            headers=H, params=params
        )
        data = r.json()
        all_blocks.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return all_blocks


def get_unchecked_todos(block_list):
    """从 block 列表提取所有 checked=false 的 to_do 文字"""
    return [
        "".join(t.get("plain_text", "") for t in b.get("to_do", {}).get("rich_text", []))
        for b in block_list
        if b.get("type") == "to_do" and not b.get("to_do", {}).get("checked", False)
        and "".join(t.get("plain_text", "") for t in b.get("to_do", {}).get("rich_text", []))
    ]


# ── 标准数据 ────────────────────────────────────────────────
HABITS = [
    "⭐📈 Clients 2h⭐", "📈 Financial studies 1h", "📰 Macro News 1h",
    "🤖 AI Study 1h", "📖 Reading 30min", "✍️ Writing 15min⁺",
    "🏋️ Workout 30min⁺", "😋 Chewing slowly 20times a bite",
    "👌Doing planks", "❌ NO Sugar", "🇬🇧 Duolingo", "🇬🇧 English",
    "😴 Nap 15min⁺", "💧 Water 2200⁺", "🧘 Meditation 5min⁺",
    "💪 Kegel 5min⁺", "💊 Supplements", "🪞 BETTER ME?",
    "🪞 BENEFIT SOCIETY?", "⚙️ SYSTEM DRIVEN?",
]

SCHEDULE = [
    "6:30-7:10｜写公众号 / 思考感悟",
    "7:10-7:35｜家庭杂务（烧水/早餐/送孩子）",
    "7:35-8:10｜咖啡+早餐+听宏观新闻",
    "8:10-8:40｜化妆+听播客",
    "8:45-9:55｜地铁通勤（听播客/看书）好的",
    "10:00-12:30｜公司集中做事",
    "12:30-13:30｜午餐",
    "13:30-13:45｜多邻国/英语打卡",
    "13:45-14:00｜小睡（看情况）",
    "14:20-16:30｜见渠道/客户",
    "16:30-17:30｜通勤到健身房/家",
    "17:00-18:30｜健身私教/自己练",
    "18:30-19:20｜工作收尾",
    "19:25｜接孩子",
    "19:30-21:30｜陪娃作业 + 人生管理内容",
    "21:30-22:20｜洗漱/看书/睡觉（争取23点前）",
]

SALES = (
    "1、跟客户沟通都是答赞问\n"
    "2、无信任不轻易介绍产品和报价\n"
    "3、每认识客户习惯性翻看朋友圈/头像/签名等所有资料了解他\n"
    "4、见人就分析他的九型\n"
    "5、积累自己的销售工具包\n"
    "6、认真经营自己的朋友圈/其他客户接触的社交平台\n"
    "7、习惯性福利布局\n"
    "8、假定成交的前5个方法用熟\n"
    "9、按照正确的销售流程再关单\n"
    "10、案例成功和失败自我复盘和公开复盘的习惯"
)

WEEKEND = [
    "上午：内容生产（写文章/录视频，为获客用）",
    "下午：专注开发客户、见客、跟进",
    "晚上：不工作，生活",
    "周六上午：高能量女孩日记内容生产（1-2条视频）",
    "周天晚上：下周工作规划",
    "其他时间：学习、运动、休息",
]

BALANCE = [
    "怎么平衡？", "你每天乱，是因为工作和生活混在一起想，没有边界。",
    "我的建议：工作时间和生活时间彻底分开。",
    "工作时间内只做一件事：见客、转化、赚到钱。",
    "—— IP内容（视频/文章）是为这件事服务的工具，不是额外任务",
    "生活时间内也只做一件事：让自己持续状态好。",
    "—— 身体、精力、认知、IP都是\"状态好\"的自然结果",
    "具体落地方式：", "工作日（周一到周五）", "重心放在销售转化",
    "时间块：", "周末", "重心放在自我管理和第二曲线",
    "时间块：", "最重要的一句话：",
    "你现在最需要的不是更多工具和方法，是每天知道今天哪件事最重要，然后只做那件事。",
]


def build_blocks(unchecked_items, std_todos):
    blocks = []
    blocks.append(para(""))
    blocks.append(h1("Thoughts"))
    blocks.append(para("点滴思考 "))
    blocks.append(para(""))
    blocks.append(h2("Have Done List"))
    blocks.append(para("每一天，都从最棘手的任务开始做起。吃掉你的大青蛙！"))
    for item in unchecked_items:
        blocks.append(td(item))
    blocks.append(h2("To Do"))
    blocks.append(para("工作习惯养成"))
    blocks.append(para("Quick Notes移除碎片"))
    for item in std_todos:
        blocks.append(td(item))
    blocks.append(h2("Be Grateful"))
    blocks.append(para(""))
    blocks.append(h2("Work out"))
    blocks.append(para("Claire的21天刷脂增肌计划"))
    blocks.append(para(""))
    blocks.append(h2("Diets"))
    blocks.append(para("Claire的21天刷脂增肌计划"))
    blocks.append(bull("早餐："))
    blocks.append(bull("午餐："))
    blocks.append(bull("晚餐："))
    blocks.append(h2("Sleep"))
    blocks.append(para("昨天几点睡的，睡得怎么样，感觉如何？"))
    blocks.append(para(""))
    blocks.append(h2("Time Audit"))
    blocks.append(para("做什么事 | 花了多少时间"))
    for item in std_todos:
        blocks.append(td(item))
    blocks.append(callout("标准日程（参照表）", "📌"))
    for item in SCHEDULE:
        blocks.append(bull(item))
    for text in BALANCE:
        blocks.append(para(text))
    for item in WEEKEND:
        blocks.append(bull(item))
    blocks.append(h2("学习笔记摘要"))
    blocks.append(para("读书+播客+课程学习内容笔记 "))
    blocks.append(h2("销售高手每日必读"))
    blocks.append(bull(SALES))
    blocks.append(h2("20 项习惯打卡"))
    for item in HABITS:
        blocks.append(td(item))
    blocks.append(h2("今日穿搭"))
    blocks.append(para(""))
    blocks.append(h2("小助理の今日总结："))
    blocks.append(para(""))
    blocks.append(para(""))
    return blocks


if __name__ == "__main__":
    # 1. 创建页面
    r = requests.post(
        "https://api.notion.com/v1/pages",
        headers=H,
        json={
            "parent": {"database_id": DATABASE_ID},
            "properties": {
                "Name": {"title": [{"text": {"content": f"📅 {DATE_DISPLAY}"}}]},
                "Date": {"date": {"start": DATE_STR}},
            }
        }
    )
    page = r.json()
    page_id = page["id"]
    print(f"Created: {page_id}")

    # 2. 读取昨天日记获取未完成项
    from datetime import timedelta
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    r2 = requests.post(
        f"https://api.notion.com/v1/databases/{DATABASE_ID}/query",
        headers=H,
        json={"filter": {"property": "Date", "date": {"equals": yesterday}}, "page_size": 5}
    )
    yesterday_page_id = None
    for p in r2.json().get("results", []):
        name = p.get("properties", {}).get("Name", {}).get("title", [])
        if name and "📅" in name[0].get("plain_text", ""):
            yesterday_page_id = p["id"]
            break

    unchecked = []
    if yesterday_page_id:
        yesterday_blocks = get_all_blocks(yesterday_page_id)
        unchecked_raw = [
            "".join(t.get("plain_text", "") for t in b.get("to_do", {}).get("rich_text", []))
            for b in yesterday_blocks
            if b.get("type") == "to_do"
            and not b.get("to_do", {}).get("checked", False)
        ]
        unchecked = [x for x in unchecked_raw if x.strip()]

    std_todos = [
        "📝 6:30-7:10「不躺平的钱」公众号写作（周二/四/五）",
        "🎬 8:00-10:00「高能量女孩日记」录制+剪辑（周六）",
        "📋 18:30-20:30 下周规划+工作复盘（周日）",
    ]

    blocks = build_blocks(unchecked, std_todos)
    added = add_batch(page_id, blocks)
    print(f"Blocks added: {len(added)}")
    print(f"URL: https://www.notion.so/p/{page_id.replace('-','')}")