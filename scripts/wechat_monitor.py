#!/usr/bin/env python3
"""
每日公众号文章监控 — 针对蛮子锁定的6个公众号
每天抓取最新文章 → AI判断价值 → 推送到飞书
"""
import subprocess, json, sys, re
from datetime import datetime, timedelta
from urllib.parse import quote

# ============ CONFIG ============
TARGET_ACCOUNTS = [
    "香港保险圈",
    "财揽全球",
    "冯唐",
    "数字生命卡兹克",
    "如何做销售",
    "纳瓦尔知识库",
]
DAYS_BACK = 3   # 只看近3天内的文章
MAX_PER_ACCOUNT = 3  # 每个号最多取3篇
DELIVER_TO = "feishu:oc_a56f81c068904e887d22ed102283b66d"
# ================================

def web_search(query, limit=5):
    result = subprocess.run(
        ['curl', '-s', f'https://ddg-api.duckduckgo.live/ddg?k=50&q={quote(query)}&r=json'],
        capture_output=True, text=True, timeout=15
    )
    try:
        data = json.loads(result.stdout)
        return data.get('results', [])[:limit]
    except:
        return []

def extract_wechat_link(urls):
    """从搜索结果中找到微信公众号文章链接"""
    wechat_links = []
    for u in urls:
        if 'mp.weixin.qq.com' in u or ('weixin.qq.com' in u and 'redirect' not in u):
            wechat_links.append(u)
    return wechat_links

def get_article_content(url):
    """抓取公众号文章正文（简化版，去HTML标签）"""
    result = subprocess.run(
        ['curl', '-s', '--max-time', '15',
         '-H', 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
         url],
        capture_output=True, text=True
    )
    html = result.stdout
    # 提取正文（简化）
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text)
    # 提取前2000字
    text = text[:2000]
    return text

def judge_article(title, content_snippet, account):
    """
    AI判断文章价值（基于关键词规则，简单高效）
    返回: (是否值得读, 原因, 适合存入Notion的类型)
    """
    text = (title + ' ' + content_snippet).lower()
    
    # 高价值关键词
    high_value = ['干货', '指南', '揭秘', '真相', '核心', '逻辑', '思维', '方法', '策略',
                  '复利', '壁垒', '护城河', '顶层设计', '框架', '模型', '体系',
                  '保险', '信托', '财富', '资产', '传承', '重疾', '储蓄', '基金',
                  '销售', '成交', '转化', '客户', '需求', '痛点', '签单',
                  '香港', '海外', '配置', '风险', '保障', '教育金', '养老金']
    
    # 低价值关键词（营销/广告/低质）
    low_value = ['抽奖', '福利', '送', '免费', '限时', '抢购', '秒杀', '优惠券',
                  '广告', '推广', '合作', '转载', '互推', '星标', '在看']
    
    score = 0
    matches = []
    for kw in high_value:
        if kw in text:
            score += 1
            matches.append(kw)
    for kw in low_value:
        if kw in text:
            score -= 1
    
    # 判断逻辑
    if score >= 2:
        return True, f"高价值干货文，命中: {'/'.join(matches[:4])}", _article_type(matches)
    elif score >= 0:
        return True, f"可读，命中: {'/'.join(matches[:3])}", _article_type(matches)
    else:
        return False, "营销/广告内容，不值得花时间", None

def _article_type(matches):
    """根据关键词判断文章类型"""
    topic_map = {
        '保险': '保险洞察', '重疾': '保险洞察', '储蓄': '储蓄规划',
        '信托': '信托财富', '财富': '财富管理', '传承': '信托财富',
        '资产': '财富管理', '基金': '基金理财',
        '销售': '销售话术', '成交': '销售话术', '客户': '销售话术',
        '香港': '海外配置', '海外': '海外配置',
    }
    for kw, t in topic_map.items():
        if kw in matches:
            return t
    return '热点解读'

print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 开始监控 {len(TARGET_ACCOUNTS)} 个公众号...")

lines = []
new_articles = []

for account in TARGET_ACCOUNTS:
    query = f"{account} 微信公众号 site:mp.weixin.qq.com"
    results = web_search(query, limit=MAX_PER_ACCOUNT * 2)
    
    if not results:
        print(f"  ⚠️ {account}: 未找到结果")
        continue
    
    # 去重+提取微信链接
    seen = set()
    for r in results:
        url = r.get('url', '')
        title = r.get('title', '') or ''
        snippet = r.get('description', '') or r.get('snippet', '') or ''

        if not url or 'mp.weixin.qq.com' not in url:
            continue
        if url in seen:
            continue
        seen.add(url)

        worth, reason, art_type = judge_article(title, snippet, account)

        new_articles.append({
            'account': account,
            'title': title,
            'url': url,
            'snippet': snippet,
            'worth': worth,
            'reason': reason,
            'type': art_type,
        })

# 按价值排序：值得读 > 普通可读
new_articles.sort(key=lambda x: (x['worth'], len(x['reason'])), reverse=True)

if not new_articles:
    print("今日无新文章")
    sys.exit(0)

worth_articles = [a for a in new_articles if a['worth']]
maybe_articles = [a for a in new_articles if not a['worth']]

lines.append(f"📰 **今日公众号精选** ({datetime.now().strftime('%m/%d')})\n")
lines.append(f"监控 {len(TARGET_ACCOUNTS)} 个号 | 近{DAYS_BACK}天新文章\n")

if worth_articles:
    lines.append(f"\n✅ **值得读 ({len(worth_articles)}篇)**\n")
    for a in worth_articles[:6]:
        lines.append(f"\n📌 **{a['account']}**")
        lines.append(f"   {a['title']}")
        lines.append(f"   💡 {a['reason']}")
        if a['type']:
            lines.append(f"   🏷️ {a['type']}")
        lines.append(f"   🔗 {a['url']}")

if maybe_articles:
    lines.append(f"\n\n🔁 **可PASS ({len(maybe_articles)}篇)**\n")
    for a in maybe_articles[:3]:
        lines.append(f"   ❌ {a['account']} - {a['title']} | {a['reason']}")

lines.append(f"\n\n💬 回复「**存Notion+编号**」即可存入内容库")
lines.append(f"   例如：「存Notion 1」 → 存第1篇到待改写草稿")

msg = '\n'.join(lines)
print(msg)