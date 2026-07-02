#!/usr/bin/env node
/**
 * render-covers.js
 * 渲染微信公众号封面组（21:9 + 1:1）
 *
 * 依赖：/tmp/node_modules/playwright（已在 /tmp 安装好）
 * 首次运行前：cd /tmp && node_modules/.bin/playwright install chromium
 *
 * 用法：
 *   node render-covers.js /path/to/index.html [/path/to/output/]
 *
 * HTML 要求：包含 id="cover-21x9" 和 id="cover-1x1" 的两个 section
 */
const { chromium } = require('/tmp/node_modules/playwright');
const path = require('path');

const htmlPath = process.argv[2];
const outputDir = process.argv[3] || '/tmp/output/';

if (!htmlPath) {
  console.error('用法: node render-covers.js /path/to/index.html [/path/to/output/]');
  process.exit(1);
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  // 21:9 主封面（公众号推送用）
  await page.setViewportSize({ width: 2100, height: 900 });
  await page.goto(`file://${htmlPath}`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(4000);
  const el21 = await page.$('#cover-21x9');
  if (el21) {
    await el21.screenshot({ path: `${outputDir}cover-21x9.png`, fullPage: false, type: 'png' });
    console.log('✅ 21:9 →', `${outputDir}cover-21x9.png`);
  } else {
    console.error('❌ 未找到 #cover-21x9，检查HTML是否包含该id');
  }

  // 1:1 方封面（转发/分享用）
  await page.setViewportSize({ width: 1080, height: 1080 });
  await page.waitForTimeout(2000);
  const el11 = await page.$('#cover-1x1');
  if (el11) {
    await el11.screenshot({ path: `${outputDir}cover-1x1.png`, fullPage: false, type: 'png' });
    console.log('✅ 1:1 →', `${outputDir}cover-1x1.png`);
  } else {
    console.error('❌ 未找到 #cover-1x1，检查HTML是否包含该id');
  }

  await browser.close();
  console.log('🎉 渲染完成');
})().catch(e => {
  console.error('ERR:', e.message);
  process.exit(1);
});