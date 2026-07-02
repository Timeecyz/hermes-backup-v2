# 微信公众号文章抓取：Playwright 移动端方案

## 问题

微信文章页（mp.weixin.qq.com）有验证墙：
- 浏览器直接访问 → 显示"环境异常" + 验证按钮
- Tavily/web_extract → 403 Forbidden

## 解决方案：iPhone 模拟

用 Playwright 模拟 iPhone Safari 访问，可绕过微信验证。

### 验证可用的环境

- Python：`/home/agentuser/.hermes/hermes-agent/venv/bin/python3`
- Playwright：`playwright` 模块（需 `pip install playwright` 后 `playwright install chromium`）
- 字体路径：`/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`

### 抓取脚本

```python
import sys
from playwright.sync_api import sync_playwright

url = "https://mp.weixin.qq.com/s/xxxxx"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        is_mobile=True,
        user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
        viewport={'width': 393, 'height': 852}
    )
    page = context.new_page()
    page.goto(url, timeout=30000)
    page.wait_for_timeout(3000)
    
    # 滚动触发懒加载
    page.evaluate('window.scrollBy(0, 500)')
    page.wait_for_timeout(1000)
    page.evaluate('window.scrollBy(0, 500)')
    page.wait_for_timeout(1000)
    
    content = page.content()
    browser.close()

with open('/tmp/wechat_article.html', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"HTML saved, length: {len(content)}")
```

### HTML 解析（提取正文）

```python
import re

with open('/tmp/wechat_article.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 去除 JS/CSS
html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
html = re.sub(r'<iframe[^>]*>.*?</iframe>', '', html, flags=re.DOTALL)

# 提取 js_content 区域
match = re.search(r'<div[^>]*id=["\']js_content["\'][^>]*>(.*)', html, re.DOTALL)
content = match.group(1) if match else html

# 去除 HTML 标签，保留纯文本
text = re.sub(r'<[^>]+>', ' ', content)
text = re.sub(r' {2,}', ' ', text)
text = re.sub(r'\n{3,}', '\n\n', text)

print(text[:3000])
```

### 已知限制

- 临时分享链接（tempkey）也可正常渲染
- 懒加载图片需滚动触发 `data-src`
- 验证码页面（"环境异常"）无法绕过，需要等待或换 IP

### 快速验证命令

```bash
# 安装 playwright（如需要）
/home/agentuser/.hermes/hermes-agent/venv/bin/python3 -m ensurepip
/home/agentuser/.hermes/hermes-agent/venv/bin/python3 -m pip install playwright
/home/agentuser/.hermes/hermes-agent/venv/bin/python3 -m playwright install chromium

# 执行抓取
/home/agentuser/.hermes/hermes-agent/venv/bin/python3 /tmp/wechat_fetch.py
```

## 旧方案（Tavily / web_extract）

Tavily 已被微信封锁（403），`web_search` + `web_extract` 组合也间歇性失败。
**当前推荐：Playwright iPhone 模拟方案**，成功率最高。
