#!/usr/bin/env python3
"""
数字核查脚本 — 公众号文章数字准确性验证
用法：python3 article_verifier.py --file /path/to/article.md
"""
import re
import sys

def verify_article(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    issues = []
    warnings = []

    # 检查：是否有"保证"、"保本"、"稳赚"等违规词
    banned = ['保证', '保本', '稳赚', '零风险', '写进合同']
    for word in banned:
        if word in content:
            # 排除注释行
            for line in content.split('\n'):
                if word in line and not line.strip().startswith('#') and '风险提示' not in line:
                    warnings.append(f'⚠️ 疑似违规表述: "{word}"')

    # 检查：是否有"穆迪A2"（简化表述）
    if re.search(r'穆迪\s*A[0-9]', content) and 'Baa' not in content:
        issues.append('❌ 穆迪评级格式错误：用了"A2"而非"Baa1/Baa2"')

    # 检查：是否有"新业务价值+31%"（2024年数字误植到2026）
    if '+31%' in content and '新业务价值' in content:
        issues.append('❌ 新业务价值增长率错误：31%是2024年数据，非2026年')

    # 检查：分红实现率数字是否有来源标注
    dividend_pattern = re.findall(r'(\d+%-?\d*%)', content)
    if dividend_pattern and '来源' not in content and '数据来源' not in content:
        warnings.append('⚠️ 分红实现率数字未标注数据来源')

    print("=" * 50)
    print("数字核查报告")
    print("=" * 50)

    if not issues and not warnings:
        print("✅ 未发现明显数字错误")
        return True

    for issue in issues:
        print(issue)
    for warn in warnings:
        print(warn)

    return len(issues) == 0

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', required=True)
    args = parser.parse_args()

    ok = verify_article(args.file)
    sys.exit(0 if ok else 1)
