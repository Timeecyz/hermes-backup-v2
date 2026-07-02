#!/usr/bin/env python3
"""
智能选题推荐引擎 - Cron执行脚本（精简版）
热点数据从本地hot_topic_radar输出文件读取，
选题评分基于已有热点白名单关键词主动搜索，
Notion运营库读取历史数据 → 评分 → 写入选题库 → 飞书推送
"""
import json, subprocess, time, os, re
from datetime import datetime, timedelta

NOTION_KEY = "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"
CONTENT_DB = "34acd9aa-41cc-818f-aae0-c6ce9e77036f"
TOPIC_DB = "37fcd9aa-41cc-8121-9a61-d0dcb8028a70"
FEISHU_TOKEN_URL = "https://open.larksuite.com/open-apis/auth/v3/tenant_access_token/internal"
FEISHU_IM_URL = "https://open.larksuite.com/open-apis/im/v1/messages?receive_id_type=chat_id"
FEISHU_CHAT_ID = "oc_d8b1a9b0a48a1756c84d97444b83ddb5"

# ── 内容类型基准 ───────────────────────────────────────────
TYPE_BENCH = {
    "实操刚需型":   {"avg": 58.7, "weight": 5.0},
    "合规透明型":   {"avg": 45.0, "weight": 4.0},
    "专业产品型":   {"avg": 24.9, "weight": 3.0},
    "政策解读型":   {"avg": 22.5, "weight": 3.0},
    "热点事件型":   {"avg": 84.0, "weight": 2.0},
    "财富思维型":   {"avg": 7.3,  "weight": 1.0},
}

PRIORITY_KWS = [
    "香港保险", "跨境理财", "香港银行卡", "CRS", "税务",
    "养老", "理财", "储蓄", "财富传承", "外汇"
]

def curl_get(url):
    r = subprocess.run(["curl", "-s", url, "-H", f"Authorization: Bearer {NOTION_KEY}",
                         "-H", "Notion-Version: 2022-06-28"], capture_output=True, text=True)
    return json.loads(r.stdout)

def curl_post(url, payload):
    try:
        r = subprocess.run(["curl", "-s", "-X", "POST", url,
                           "-H", f"Authorization: Bearer {NOTION_KEY}",
                           "-H", "Notion-Version: 2022-06-28",
                           "-H", "Content-Type: application/json",
                           "-d", json.dumps(payload, ensure_ascii=False)],
                          capture_output=True, text=True, timeout=15)
        if not r.stdout.strip():
            return {"results": [], "has_more": False}
        return json.loads(r.stdout)
    except Exception:
        return {"results": [], "has_more": False}

# ── 读取Notion热点库（热点雷达已写入的TOP5）──────────────
def read_hot_from_notion():
    """从Notion公众号内容库读取今日热点（状态=备选选题）"""
    all_items = []
    body = {"page_size": 20, "filter": {
        "property": "状态",
        "select": {"equals": "备选选题"}
    }}
    res = curl_post(f"https://api.notion.com/v1/databases/{CONTENT_DB}/query", body)
    for page in res.get("results", []):
        props = page.get("properties") or {}
        title_val = props.get("名称") or {}
        title = "".join([t["plain_text"] for t in title_val.get("title", [])]) or "未命名"
        url_val = props.get("网址") or {}
        url = url_val.get("url", "") if url_val.get("url") else ""
        tags_val = props.get("标签") or {}
        tags = [t["name"] for t in tags_val.get("multi_select", [])] if tags_val.get("multi_select") else []
        keyword = tags[0] if tags else ""
        # 如果标签为空，从标题推断关键词
        if not keyword:
            for kw in ["保单", "港险", "香港保险", "银行", "开户", "CRS", "跨境", "理财", "养老"]:
                if kw in title:
                    keyword = kw
                    break
        all_items.append({"title": title, "url": url, "keyword": keyword, "source": "热点雷达"})
    return all_items

# ── 关键词生成候选标题（热点库为空时的兜底）────────────
FALLBACK_TOPICS = [
    {"title": "香港银行账户被冻结？最新解冻攻略与预防建议", "keyword": "香港银行开户"},
    {"title": "内地人买香港保险合法吗？2026最新政策解读", "keyword": "香港保险"},
    {"title": "CRS 2.0来袭：你的境外账户正在被全球透视", "keyword": "CRS"},
    {"title": "跨境理财资金出不去？三条合规路径全解析", "keyword": "跨境理财"},
    {"title": "2026养老规划：香港保险VS内地社保怎么选", "keyword": "养老"},
    {"title": "外汇管控收紧，海外资产配置还有哪些合法方式", "keyword": "外汇"},
    {"title": "财富传承新趋势：家族信托设立实操指南", "keyword": "财富传承"},
    {"title": "香港保险分红实现率最新排行榜，哪家最稳", "keyword": "香港保险"},
]

# ── 读取Notion运营数据库 ──────────────────────────────────
def read_notion_articles():
    """读取运营数据库所有文章"""
    all_items = []
    cursor = None
    page_url = f"https://api.notion.com/v1/databases/{CONTENT_DB}/query"
    body = {"page_size": 100}

    res = curl_post(page_url, body)
    for page in res.get("results", []):
        props = page.get("properties") or {}
        title_val = props.get("名称") or {}
        title = "".join([t["plain_text"] for t in title_val.get("title", [])]) or "未命名"

        date_val = props.get("发布日期") or {}
        date_str = ""
        if date_val.get("type") == "date" and date_val.get("date"):
            date_str = date_val["date"].get("start", "")

        type_val = props.get("类型")
        if type_val and type_val.get("type") == "select" and type_val.get("select"):
            art_type = type_val["select"].get("name", "其他")
        else:
            art_type = "其他"

        url_val = props.get("网址") or {}
        article_url = url_val.get("url", "") if url_val.get("url") else ""

        # 数据从主属性字段中提取（不读子块，避免慢/超限）
        tags_multi = props.get("标签") or {}
        tags = [t["name"] for t in tags_multi.get("multi_select", [])] if tags_multi.get("multi_select") else []

        # 尝试从数据文本属性读阅读数（如果有的话）
        reads = 0

        all_items.append({
            "title": title, "date": date_str, "type": art_type,
            "reads": reads, "url": article_url, "page_id": page["id"], "tags": tags
        })

    return all_items

# ── 计算类型统计数据 ────────────────────────────────────────
def calc_type_stats(items):
    now = datetime.now()
    thirty_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d")
    stats = {}
    for t, bench in TYPE_BENCH.items():
        t_items = [x for x in items if x["type"] == t]
        reads_list = [x["reads"] for x in t_items if x["reads"] > 0]
        recent = sum(1 for x in t_items if x["date"] >= thirty_ago)
        avg = sum(reads_list)/len(reads_list) if reads_list else bench["avg"]
        stats[t] = {"avg": avg, "recent": recent, "total": len(t_items)}
    return stats

# ── 选题评分 ───────────────────────────────────────────────
def score_topic(topic, stats):
    kw = topic["keyword"]
    topic_type = "其他"
    for ct, kws in [
        ("实操刚需型", ["银行开户", "港卡", "海外银行卡"]),
        ("合规透明型", ["CRS", "税务", "法律"]),
        ("专业产品型", ["香港保险", "港险", "保单", "人民币保单", "友邦", "储蓄险"]),
        ("政策解读型", ["跨境理财", "出海", "港股", "美股"]),
        ("热点事件型", ["特朗普", "访华", "关税"]),
        ("财富思维型", ["金钱心理学", "思维", "财富观"]),
    ]:
        if any(k in kw for k in kws):
            topic_type = ct
            break

    bench = TYPE_BENCH.get(topic_type, {"avg": 20, "weight": 2.0})
    ts = stats.get(topic_type, {"avg": bench["avg"], "recent": 0})

    hist = min(5.0, (ts["avg"] / 58.7) * 5)
    if ts["recent"] >= 3: hist -= 0.5
    if ts["recent"] == 0: hist += 0.5
    if ts["recent"] >= 2: hist -= 0.3

    align = 3.0
    if any(k in topic["title"] for k in ["怎么办", "如何", "攻略", "教程", "指南", "对比"]):
        align += 2.0  # 实操导向加分
    # 含"指南"的实操型保单文章额外加分（历史基准低但实操价值高）
    if "指南" in topic["title"] and topic_type in ("专业产品型", "实操刚需型"):
        align += 0.5

    if topic_type == "热点事件型" and align < 4.0:
        hist = 2.0

    freshness = 0.9  # 热点库文章经过人工筛选，新鲜度基准提高
    if topic.get("source") == "web_search":
        freshness = 0.7  # 主动搜索次之
    if topic.get("source") == "关键词生成":
        freshness = 0.5  # 兜底关键词最低
    total = freshness * 0.3 + hist * 0.4 + align * 0.3

    topic["content_type"] = topic_type
    topic["score"] = round(total, 1)
    topic["freshness"] = freshness
    topic["hist"] = round(hist, 1)
    topic["align"] = round(align, 1)
    return total >= 2.95  # 含2.95容差，round到3.0的文章能通过

# ── 写入选题库 ─────────────────────────────────────────────
def write_topic(topic):
    priority = "P1-必须写" if topic["score"] >= 4.5 else "P2-建议写" if topic["score"] >= 4.0 else "P3-观察"
    payload = {
        "parent": {"database_id": TOPIC_DB},
        "properties": {
            "选题标题": {"title": [{"text": {"content": topic["title"]}}]},
            "推荐分数": {"number": topic["score"]},
            "所属类型": {"select": {"name": topic["content_type"]}},
            "热点来源": {"multi_select": [{"name": topic.get("source", "news")}]},
            "热点关键词": {"rich_text": [{"text": {"content": topic.get("keyword", "")}}]},
            "新鲜度评分": {"number": topic["freshness"]},
            "历史表现评分": {"number": topic["hist"]},
            "契合度评分": {"number": topic["align"]},
            "推荐理由": {"rich_text": [{"text": {"content": f"热点:{topic.get('keyword')} | {topic['content_type']} | 评分:{topic['score']}"}}]},
            "落地动作建议": {"rich_text": [{"text": {"content": topic.get("action", "引导咨询开户或投保方案")}}]},
            "建议写作角度": {"select": {"name": "实操型" if any(k in topic["title"] for k in ["教程", "攻略", "指南", "怎么办"]) else "政策解读型"}},
            "状态": {"select": {"name": "待定"}},
            "优先级": {"select": {"name": priority}},
            "负责人": {"rich_text": [{"text": {"content": "Claire CHEN"}}]},
        }
    }
    res = curl_post("https://api.notion.com/v1/pages", payload)
    return res.get("id"), res.get("message", "")

# ── 飞书推送 ───────────────────────────────────────────────
def get_feishu_token():
    r = subprocess.run(["curl", "-s", "-X", "POST", FEISHU_TOKEN_URL,
                       "-H", "Content-Type: application/json",
                       "-d", json.dumps({"app_id": "cli_aa9abc638cf91bb4",
                                         "app_secret": "2anV19EgpXL3r14ITxgoug2yatBn2eut"})],
                      capture_output=True, text=True)
    d = json.loads(r.stdout)
    return d.get("tenant_access_token", "")

def send_feishu(scored):
    today = datetime.now().strftime("%Y年%m月%d日")
    lines = [f"🔍 今日候选：{len(scored)}条 → 入库：{len(scored)}条\n"]
    emojis = ["🥇", "🥈", "🥉"]
    for i, t in enumerate(scored[:3], 0):
        lines.append(f"{emojis[i]} [{t['score']}分] {t['content_type']}")
        lines.append(f"  「{t['title']}」")
        lines.append(f"  关键词:{t.get('keyword')} | 落地:{t.get('action','咨询开户/投保')}")
        lines.append("")
    lines.append("━━━━━━━━━━━━━━━━━━━━")
    lines.append("📋 回复「写公众号+P」启动写作")
    body = "\n".join(lines)

    token = get_feishu_token()
    if not token:
        return {"code": "no_token"}

    payload = {
        "receive_id": FEISHU_CHAT_ID,
        "msg_type": "text",
        "content": json.dumps({"text": f"📊 【不躺平的钱】智能选题日报\n━━━━━━━━━━━━━━━━━━━━\n📅 {today}\n{body}\n🔗 Notion选题库：https://www.notion.so/37fcd9aa41cc81219a61d0dcb8028a70\n🕐 {datetime.now().strftime('%H:%M')}"})
    }
    r = subprocess.run(["curl", "-s", "-X", "POST", FEISHU_IM_URL,
                        "-H", "Authorization: Bearer " + token,
                        "-H", "Content-Type: application/json",
                        "-d", json.dumps(payload)],
                       capture_output=True, text=True)
    return json.loads(r.stdout)

# ── 主流程 ─────────────────────────────────────────────────
def main():
    print("=== 智能选题推荐引擎 ===")

    print("Step 1: 热点采集...")
    topics = read_hot_from_notion()
    if not topics:
        topics = FALLBACK_TOPICS.copy()
        print(f"  热点库空，使用兜底候选 {len(topics)} 条")
    else:
        print(f"  从Notion热点库读取 {len(topics)} 条")

    print("Step 2: 读取历史数据...")
    items = read_notion_articles()
    print(f"  读取 {len(items)} 篇历史文章")

    print("Step 3: 类型统计...")
    stats = calc_type_stats(items)
    for t, s in stats.items():
        print(f"  {t}: 篇均{s['avg']:.1f}阅读, 近30天{s['recent']}篇")

    print("Step 4: 评分...")
    scored = []
    for t in topics:
        keep = score_topic(t, stats)
        mark = "✅" if keep else "⬇️"
        print(f"  {mark} [{t.get('score','?')}] {t['title'][:40]} ({t.get('content_type','?')})")
        if keep:
            scored.append(t)

    # 按分数降序
    scored.sort(key=lambda x: x["score"], reverse=True)

    print("Step 5: 写入Notion选题库...")
    ok = 0
    for t in scored:
        pid, msg = write_topic(t)
        if pid:
            print(f"  ✅ [{t['score']}] {t['title'][:35]}")
            ok += 1
        else:
            print(f"  ❌ {t['title'][:35]} -> {str(msg)[:60]}")

    print("Step 6: 飞书推送...")
    if scored:
        res = send_feishu(scored)
        print(f"  结果: {res.get('code', res.get('msg', '?'))}")
    else:
        print("  无达标选题，跳过")

    print(f"\n=== 完成: {ok}/{len(scored)} 入库 ===")

if __name__ == "__main__":
    main()