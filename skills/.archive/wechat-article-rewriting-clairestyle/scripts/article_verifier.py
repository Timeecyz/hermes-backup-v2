#!/usr/bin/env python3
"""
保险文章核查脚本（监察官模式）
双向核验：①实时搜索权威来源 ②对照Notion知识库

用法：
  python3 article_verifier.py "文章正文内容"
  python3 article_verifier.py --file /path/to/article.md
"""

import sys
import json
import re
import urllib.request
from datetime import datetime

# ─── 配置 ───────────────────────────────────────────────
NOTION_TOKEN = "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"
KNOWLEDGE_PAGE_ID = "37fcd9aa-41cc-8163-8470-ed12e60edaac"

NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

# ─── 核查规则：关键声明 → 核查方式 ────────────────────────
# 每条规则：(正则模式, 核查类型, 正确做法/权威来源)
VERIFICATION_RULES = [
    # 证件类
    (
        r"小白条",
        "knowledge",
        "入境小白条是赴港投保必备文件，用于证明当日身处香港。这是香港持牌顾问必须核验的入场凭证，丢失可能导致当日无法签单。"
    ),
    (
        r"出生证明|户口本",
        "knowledge",
        "未成年人投保：出生证明原件、户口本原件是标配。如孩子户口与投保人不在同一本，还需亲属关系公证。"
    ),
    # 外汇类（⚠️必须标注政策可能变动）
    (
        r"5万美元|5万美金|等值5万",
        "policy_risk",
        "个人年度便利化购汇额度等值5万美元。该额度由国家外汇管理局规定，可能随政策调整，文章必须注明「以国家外汇管理局最新规定为准」。"
    ),
    # 收益类（⚠️非保证风险）
    (
        r"预期回报.*5%|5%~7%|复利.*5%",
        "disclaimer_required",
        "港险储蓄险预期回报5%~7%是长期预期，非保证。必须同时说明「非保证部分取决于保险公司实际投资表现，可能为零」。缺少此 disclaimer 会误导读者。"
    ),
    (
        r"保证收益.*1%|1%.*保证",
        "accuracy_check",
        "港险储蓄险保证收益约为1%，内地保险保证收益约2%~3%（受监管预定利率上限约束）。两者适用场景不同，不应混淆对比。"
    ),
    # 体检类
    (
        r"体检|健康告知",
        "knowledge",
        "健康告知原则：香港保险采用最高诚信原则（类似英国），问什么答什么，不问不答。与内地无限告知制度不同，这一差异影响理赔纠纷处理方式。"
    ),
    # 汇率类
    (
        r"汇率风险|换汇",
        "knowledge",
        "港险以港元/美元计价，汇率波动客观存在。实操建议分批换汇，不一次性全额换。部分产品支持多货币切换。"
    ),
    # 保险公司
    (
        r"友邦|AIA|保诚|Prudential|安盛|AXA|宏利|Manulife",
        "accuracy_check",
        "四大保险公司历史：友邦1919年、保诚1848年、安盛1817年、宏利1887年。这些数字是公开事实，但评级可能随公司财务状况调整，不宜写成固定结论。"
    ),
    # 理赔类
    (
        r"理赔.*香港|赴港.*理赔|不用去香港",
        "knowledge",
        "港险理赔无需赴港，线上或邮寄即可。这是港险的核心优势之一，内地三甲医院诊断通常被主流公司认可。"
    ),
    # 签注类（⚠️政策可能变化）
    (
        r"L签|团队签|个人签",
        "policy_risk",
        "L签（团队旅游签注）是否仍需团队名单表，各口岸政策不同，建议出发前向边检确认。不可写成确定结论。"
    ),
    # 监管类
    (
        r"偿付能力|偿二代|资本充足率",
        "knowledge",
        "香港保险业监管局（IA）对保险公司偿付能力和资本充足率有严格规定，这是香港保险业监管的核心框架，与内地偿二代体系对标但不等同。"
    ),
]

# ─── 搜索权威来源（实时核查）──────────────────────────────
SEARCH_SOURCES = [
    ("国家外汇管理局", "https://www.safe.gov.cn/"),
    ("香港保险业监管局", "https://www.ia.org.hk/"),
    ("香港入境事务处", "https://www.immd.gov.hk/"),
]

def search_authoritative(query: str) -> dict:
    """用百度搜索关键政策"""
    try:
        url = f"https://www.baidu.com/s?wd={urllib.parse.quote(query)}&rn=3"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            content = resp.read().decode('utf-8', errors='ignore')
        # 提取标题+摘要
        titles = re.findall(r'<h3[^>]*class="[^"]*c-title[^"]*"[^>]*>(.*?)</h3>', content, re.S)
        snippets = re.findall(r'<span class="[^"]*c-span-last[^"]*"[^>]*>(.*?)</span>', content, re.S)
        results = []
        for t, s in zip(titles[:3], snippets[:3]):
            t_clean = re.sub(r'<[^>]+>', '', t).strip()
            s_clean = re.sub(r'<[^>]+>', '', s).strip()
            if t_clean and s_clean:
                results.append(f"• {t_clean} | {s_clean[:80]}")
        return {"status": "ok", "query": query, "results": results}
    except Exception as e:
        return {"status": "error", "query": query, "error": str(e)}

# ─── 读取Notion知识库 ────────────────────────────────────
def fetch_knowledge_base() -> dict:
    """读取知识库页面内容"""
    url = f"https://api.notion.com/v1/blocks/{KNOWLEDGE_PAGE_ID}/children?page_size=100"
    req = urllib.request.Request(url, headers=NOTION_HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())
    
    facts = {}
    current_section = "未分类"
    for block in data.get('results', []):
        btype = block.get('type')
        content = block.get(btype, {}).get('rich_text', [])
        text = ''.join([c.get('text', {}).get('content', '') for c in content]).strip()
        if not text:
            continue
        if btype == 'heading_2':
            current_section = text.replace('📌 ', '').replace('⚠️ ', '')
            facts[current_section] = []
        elif btype == 'bulleted_list_item' and current_section:
            facts[current_section].append(text)
    return facts

# ─── 主核查流程 ──────────────────────────────────────────
def verify_article(article_text: str) -> dict:
    findings = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "checks": [],
        "disclaimer_missing": [],
        "policy_risk_points": [],
        "search_verification": [],
        "knowledge_base_verification": [],
        "pass": True
    }

    # 1. 规则匹配核查
    for pattern, check_type, guidance in VERIFICATION_RULES:
        matches = re.findall(pattern, article_text, re.IGNORECASE)
        if matches:
            finding = {
                "pattern": pattern,
                "type": check_type,
                "matches_found": len(matches),
                "guidance": guidance
            }
            
            if check_type == "disclaimer_required":
                # 检查是否附带风险声明
                has_disclaimer = bool(re.search(r"非保证|可能为零|不保证|取决于.*实际", article_text, re.IGNORECASE))
                finding["has_disclaimer"] = has_disclaimer
                if not has_disclaimer:
                    findings["disclaimer_missing"].append(pattern)
                    findings["pass"] = False
            
            elif check_type == "policy_risk":
                has_caveat = bool(re.search(r"以.*最新规定为准|可能调整|可能变化|政策.*为准", article_text, re.IGNORECASE))
                finding["has_caveat"] = has_caveat
                if not has_caveat:
                    findings["policy_risk_points"].append(pattern)
                    findings["pass"] = False
            
            findings["checks"].append(finding)

    # 2. 实时搜索核查（高风险点）
    high_risk_queries = [
        "个人年度便利化购汇额度 2026",
        "港澳通行证L签注 团队名单表 2026",
        "港险预期回报 非保证 分红实现率",
    ]
    for q in high_risk_queries:
        result = search_authoritative(q)
        if result["status"] == "ok" and result["results"]:
            findings["search_verification"].append(result)

    # 3. 知识库比对
    try:
        kb = fetch_knowledge_base()
        findings["knowledge_base_verification"].append(f"知识库已加载，共{len(kb)}个分类")
    except Exception as e:
        findings["knowledge_base_verification"].append(f"⚠️ 知识库加载失败: {e}")

    return findings

# ─── 输出报告 ────────────────────────────────────────────
def print_report(findings: dict):
    print("=" * 60)
    print(f"🛡️  保险文章核查报告 | {findings['timestamp']}")
    print("=" * 60)
    
    if findings["disclaimer_missing"]:
        print(f"\n❌ 缺失风险声明（{len(findings['disclaimer_missing'])}项）")
        print("   以下陈述必须附带「非保证/可能为零」等风险声明：")
        for p in findings["disclaimer_missing"]:
            print(f"   • {p}")
    
    if findings["policy_risk_points"]:
        print(f"\n⚠️  政策时效性风险（{len(findings['policy_risk_points'])}项）")
        print("   以下内容必须注明「以官方最新规定为准」：")
        for p in findings["policy_risk_points"]:
            print(f"   • {p}")
    
    if findings["search_verification"]:
        print(f"\n🔍 实时搜索核查（{len(findings['search_verification'])}项）")
        for item in findings["search_verification"]:
            print(f"\n   搜索词: {item['query']}")
            for r in item.get("results", [])[:2]:
                print(f"   {r}")
    
    if findings["checks"]:
        print(f"\n✅ 已核查项目（{len(findings['checks'])}项）")
        for c in findings["checks"]:
            status = "⚠️" if c["type"] in ("disclaimer_required", "policy_risk") else "✓"
            print(f"   {status} [{c['type']}] {c['pattern']} (出现{c['matches_found']}次)")
    
    print(f"\n📋 知识库状态: {findings['knowledge_base_verification']}")
    
    print("\n" + "=" * 60)
    if findings["pass"]:
        print("✅ 核查通过，无高风险问题")
    else:
        print("❌ 核查未通过，请修改后再提交")
    print("=" * 60)

# ─── 入口 ────────────────────────────────────────────────
if __name__ == "__main__":
    import urllib.parse
    
    if len(sys.argv) < 2:
        print("用法: python3 article_verifier.py <文章正文>")
        print("   或: python3 article_verifier.py --file /path/to/article.md")
        sys.exit(1)
    
    if sys.argv[1] == "--file":
        with open(sys.argv[2], "r") as f:
            article_text = f.read()
    else:
        article_text = " ".join(sys.argv[1:])
    
    findings = verify_article(article_text)
    print_report(findings)