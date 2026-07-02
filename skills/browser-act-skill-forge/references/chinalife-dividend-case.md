# Chinese Life (Overseas) Dividend Fulfillment Ratio — Case Study

**Date**: 2026-06-24  
**Target**: https://www.chinalife.com.hk/zh-cn/products/dividend-philosophy-and-investment-strategy

## What was found

The page is a Drupal 9 SPA with three JavaScript-rendered `<select>` dropdowns:
- Select 0: regional site switcher (5 options — not relevant)
- Select 1: **周年红利** products — 66 product series (value=1,2,3...)
- Select 2: **终期红利** products — 39 product series (value=1,2,3...)

Changing the select triggers a **DOM rewrite** — the fulfillment ratio number(s) appear
directly in the page DOM (not in a network request). The numbers are embedded in the
page HTML after selection.

## Static extraction failures

- `curl` / `web_extract` / TAVILY: returns no data for the select-driven table
- PDF at `/sites/default/files/2025-09/2025_08_Fulfillment%20Ratio_TC.pdf` is a
  scan/image-based PDF (pymupdf reports 0 text, all images) — not useful
- English PDF (`2025_08_Fulfillment%20Ratio_EN.pdf`) is the same scan
- MiniMax VLM reads pages but times out on large images (>200KB base64)

## Working approach: Playwright headless

```python
# Verified working — headless Chromium with asyncio
import asyncio, subprocess
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle", timeout=30000)
        await asyncio.sleep(5)  # Wait for JS to fully render

        # Get all selects and their option lists
        selects = await page.query_selector_all("select")
        opts = await selects[1].query_selector_all("option")  # 周年红利

        # Select a product by value, read the rendered number
        await selects[1].select_option("1")
        await asyncio.sleep(1)
        # The fulfillment ratio number appears somewhere in the page inner_text
        text = await page.inner_text("body")
        # ... extract number from text ...

        await browser.close()

asyncio.run(main())
```

## Product counts

- 周年红利（周年红利实现率）: Select index 1 → 66 product options (+ 1 "请选择")
- 终期红利（终期红利实现率）: Select index 2 → 39 product options (+ 1 "请选择")

## Key data points extracted (2024 reporting year, policies effective 2010+)

**Overall**: Terminal dividend avg=100%, Annual dividend avg=82%, highest=109%

Known products with 100% terminal dividend since 2020-2021: 裕饶/丰饶/晋裕传承储蓄保险计划
Known products with 99-109% annual dividend: 年年享惠/裕盈/卫你明天/健康卫士/守护您

Full per-product data requires iterating all 66+39 selections. Estimated time: ~10-15 minutes
with a batch script (select → sleep 0.5s → extract text → repeat).

## Skill generation opportunity

This page would make a good generated Skill: `chinalife-dividend-fulfillment`.
The DOM extraction path is: `select option by value → read page text → parse ratio number`.
No API endpoint, no network request — purely DOM state after UI interaction.
