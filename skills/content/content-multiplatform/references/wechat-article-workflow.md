# 微信公众号文章全流程工作流

> ⚠️ **路径修正（2026-06-29）**：`wechat_parser.py` 实际路径在 `~/skills/`（无 `.hermes` 前缀）
> 错误路径：`~/.hermes/skills/wechat-article-parser/scripts/wechat_parser.py` ❌
> 正确路径：`~/skills/wechat-article-parser/scripts/wechat_parser.py` ✅

## 快速参考卡

```
解析文章 → /usr/bin/python3 /home/agentuser/skills/wechat-article-parser/scripts/wechat_parser.py "URL"
渲染封面 → node scripts/render-covers.js /path/to/index.html /path/to/output/
存Notion  → 数据库 ID: 34acd9aa-41cc-818f-aae0-c6ce9e77036f
发飞书    → send_message target=feishu
```

---

## ⚡ Pre-Flight Check（收到链接后立即执行！）

> ⚠️ **这个步骤在任何情况下不能跳过。**
>
> **触发条件**：收到公众号文章链接时，在做任何其他动作之前，先：
> 1. 快速提取文章标题（用 web_extract 直接抓 URL，2秒出结果）
> 2. 对照用户说的"发富卫"/"发友邦"，确认匹配
> 3. **不匹配 → 立即问用户，不继续任何后续动作**
> 4. 匹配 → 才进入 Step 1 解析文章
>
> **白跑一趟教训（2026-06-29）**：用户说"富卫"但给了友邦链接，管家先解析、先写封面，等正文全写完了才发现是友邦——封面图数据全错，正文方向全偏。Pre-Flight Check 必须在第一步就触发，问清楚再动。

> **搜索失败的fallback**：web_search/web_extract 全部报 403 时，立即改用浏览器（browser_navigate）去官网抓数据，不卡死。

---

## 工作流程

**两种触发方式：**
- **有链接**：解析微信文章 → 补充资料 → 写正文 → 生成封面 → 交付
- **有主题无链接**：直接写正文（跳过Step1）→ 生成封面 → 交付

```
Step 1  解析文章（可选）  →  /usr/bin/python3 /home/agentuser/skills/wechat-article-parser/scripts/wechat_parser.py "URL"
Step 2  补充资料          →  web_search 抓产品官网/横评数据
Step 3  写正文            →  Claire文风（见下方定义）
Step 4  生成封面          →  Midnight Ink 黑金风格（见下方预设）
Step 5  交付4件套         →  发飞书 + 存Notion
```

---

## Step 1：解析文章

**命令**（必须用系统Python，hermes-agent venv无pip）：
```bash
/usr/bin/python3 /home/agentuser/skills/wechat-article-parser/scripts/wechat_parser.py "URL"
```

> ⚠️ 路径注意：实际解析脚本在 `~/skills/`（无 `.hermes` 前缀）。如果报 404，先检查两个路径。

**保存到文件**：
```bash
/usr/bin/python3 ... --save --output /tmp/article.json
```

---

## Step 2：补充资料 + 配图搜索

微信文章经常截断，用web_search抓产品官网/知乎/横评补充：
- 搜索产品名+官方PDF
- 搜索竞品对比（知乎横评文章）
- 提取具体数据填入正文

### 配图搜索（新增）

写文章时，同步搜索与主题相关的新闻配图，整理成「配图候选清单」发给蛮子。

**搜索策略**：
1. 搜索主题关键词 + `新闻配图` / `site:ws.126.net` / `site:bjnews.com.cn`
2. 优先抓财经/新闻媒体的报道配图（新浪财经、网易、贝壳财经、新京报等）
3. 图片URL格式：找 `ws.126.net`、`bjnews.com.cn`、`sina.com.cn`、`163.com` 等图床链接

**搜索query公式**：
```
#保险/财富类主题
"130亿" OR "境外所得补税" OR "CRS" 配图 新闻
# 具体产品主题
"产品名"新闻图2026
# 政策解读主题
"政策名" 税务 合规 配图
```

**输出格式——配图候选清单**：
```markdown
## 📷 配图候选（图源均已注明，可直接引用）

| # | 主题 | 图源 |链接 | 备注 |
|---|------|------|------|------|
| 1 | 境外账户对账 | 网易财经 | https://nimg.ws.126.net/... | 需备注来源 |
| 2 | CRS数据交换示意 | 新京报 | https://... | 需备注来源 |
```

**原则**：
- 配图用于正文辅助（非封面），图源信息存Notion备注，发布时附在文末「图片来源」区
- 优先选**有明确来源、可追溯**的新闻图片，不使用来历不明的图
- 如配图用于商业用途，建议另行联系图源授权；新闻报道配图一般可合理引用

---

## Step 3：Claire文风（"不躺平的钱"账号）

### 铁律

- 开头从具体事件/数据切入，**禁止**"随着/当今/在xxx时代"开头
- 善用01/02/03分段，每节有小标题核心句
- 用具体场景+数字承载情绪，不用大词（人生/永远/彻底）
- 结尾抛问题，不做全文总结
- 作者落款：**环球经纪人Claire**

### 结构模板

```
开头：具体事件/数据切入，给结论
↓ 01 升级了什么（核心论点，必须有具体数字）
↓ 02 深层价值（传承/功能/逻辑进化）
↓ 值不值得研究（判断标准 + 咨询入口）
固定尾部：作者+咨询入口
```

### 4件套标准

| 件 | 内容 | 用途 |
|----|------|------|
| 标题 | 问题导向/反常识/对比警示三选一 | 飞书发给用户 |
| 100字摘要 | 说清楚核心观点 | 微信草稿箱描述 |
| 朋友圈内容 | ~80字+hashtag，引发好奇不硬广 | 朋友圈发布 |
| 封面图Prompt | 凹版版画风格提示词 | 蛮子用豆包/即梦生成 |

**正文配图（4件套之五，可选）**：
| 件 | 内容 | 用途 |
|----|------|------|
| 外部配图链接 | 配图候选清单（链接形式） | 蛮子点链接查看，确认后嵌入正文 |

### 敏感内容红线（Claire文风铁律）

写港险/跨境金融相关文章时，**严禁主动提及**以下话题：

- **购汇额度**：购汇5万美元限额、个人外汇额度等 —— 这些话题敏感且容易被监管关注，**不在文章中提及**，不主动解释
- **外汇管制相关**：不提"钱怎么出去""外汇额度够不够"——这些是灰色地带，说了反而招惹是非

**当用户主动问起外汇/购汇问题时**：告知这是合规敏感话题，建议客户私下咨询，不在公开文章里展开。

### 法规引用规范

引用法律原文时：
1. **先引原文**（用 `>` 引用块），一字不改
2. **再做解读** —— 解读要简短，用"也就是说""换句话说"开头
3. **不主动过度解读** —— 悬而未决的事（"由XX部门制定"）用陈述句，不渲染焦虑

### 推荐阅读板块规范

- **位置**：文末，放在正文和作者落款之间
- **推荐语**：用一句客观的话说明文章价值，不硬广
- **格式**：`• **《标题》**（来源）+ 一句话描述 + 原文链接`
- **数量**：一般3-4篇，太多显得堆砌
- **视频入口**：等用户补充链接，不主动追问

### 16字诀整合（如相关）

写港险合规类文章时，可参考Notion学习库里的会议纪要结论（ID: 379cd9aa41cc80e78c32f0d5b1a01310）：

> 本人赴港、合规投保、资金留痕、国家默许

---

## Step 4：Midnight Ink 黑金封面 + 正文配图

### 封面（必须生成）

| 封面 | 尺寸 | viewport |
|------|------|---------|
| 21:9 主封面 | 2100×900 | 2100×900 |
| 1:1 方封面 | 1080×1080 | 1080×1080 |

### 正文配图（Midnight Ink风格，可选）

正文如需配图（章节分隔、数据展示等），生成黑金风格图：
- 尺寸：1200×630（横版）或 1080×1080（方版）
- 风格：深色底+金色accent，与封面一致
- 命令同封面渲染，分辨率调整即可

### Playwright渲染

```bash
# 渲染封面（封面HTML需含 id="cover-21x9" 和 id="cover-1x1"）
node scripts/render-covers.js /path/to/index.html /path/to/output/
```

Playwright在 `/tmp/node_modules/playwright`，首次安装后运行：
```bash
cd /tmp && node_modules/.bin/playwright install chromium
```

**⚠️ 只渲染单个封面时**：脚本会因找不到另一个 id 而报错。解决方案：给每个尺寸准备单独的 HTML 文件（只含目标 id），分别渲染一次。例如：
```bash
# 先生成21:9
node scripts/render-covers.js /tmp/cover_21x9.html /tmp/
# 再生成1:1
node scripts/render-covers.js /tmp/cover_1x1.html /tmp/
```

---

## Step 5：交付

### 发飞书给蛮子

```
send_message(action='send', target='feishu', message='...')
```

### 草稿箱推送（直接API推送，默认方式）

草稿箱推送标准流程（2026-06-09验证通过）：
1. 获取access_token：`GET https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=...&secret=...`
2. 上传封面图：type=**thumb**（不是image），获取thumb_media_id
3. HTML正文`<img src>`使用mmbiz绝对URL（上传后返回的URL），不能用本地路径
4. 调用`draft/add`，传入articles数组（含thumb_media_id+author+title+digest+content）

常见错误：
- `errcode 44003` + empty news data → HTML的`<img src>`用了本地路径，content为空
- `errcode 40007` + invalid media_id → thumb_media_id类型错，必须type=thumb上传
- `errcode 40013` → access_token无效或appid错误

封面图可复用，同一账号media_id只需上传一次。

### 存Notion（同步进行）

数据库ID：`34acd9aa-41cc-818f-aae0-c6ce9e77036f`（注意第二段是`818f`，勿与`818d`混淆）

页面字段：`名称`(title)、`状态`(select)、`发布日期`(date)、`类型`(select)、`网址`(url)

正文写入：PATCH `/v1/blocks/{page_id}/children`，block_id去连字符。

---

## 关键坑点

1. **Python路径**：hermes-agent venv没有pip，必须用 `/usr/bin/python3`
2. **Playwright路径**：必须在 `/tmp` 下运行，`require('/tmp/node_modules/playwright')`
3. **Notion block_id**：必须是纯UUID（去连字符），否则报 validation_error
4. **封面图生成**：不用fal.ai，走HTML+Playwright截图路径
5. **Midnight Ink背景**：grain + paper-wash + frame-img 三层必须同时存在，缺一不可
6. **草稿箱`<img>`**：必须用mmbiz绝对URL，本地路径导致content为空报错
7. **封面图type**：必须`type=thumb`，`type=image`会报40007错误
8. **中文数字范围字符`~`损坏**：波浪号`~`（U+007E）在中文语境下会被渲染引擎或LLM误处理为"58万"而非"5~8万"。含范围的数字用`~`连接时，生成后必须人工校验显示正确性。可改用`至`、`到`字代替`~`。
9. **草稿箱字段字节限制**（2026-06-12 验证）：`title` ≤32字节、`author` ≤8字节、`digest` ≤~120字节。超标推不进去，**解法**：先用短字段临时通过，再去微信公众平台网页端手动改回正式内容。详见 `references/wechat-draft-api-limits.md`
10. **封面上传64KB上限**：PNG >64KB 报40006；21:9封面压缩到宽535px（≈61KB）才可上传
11. **复用已有素材作为thumb_media_id**：直接调用素材库中已有的media_id，省去上传步骤且绕过64KB限制
12. **草稿箱API不强制验证字段限制**：微信后台网页编辑不校验字段长度，蛮子偏好手动粘贴方式最快
13. **Feishu通知消息污染（模型工具文本混入正文）**：模型有时将自身工具调用格式（`[TOOL_CALL]\n{tool name=...}`）混入回复正文，发到飞书后显示为乱码。**缓解**：发飞书前主动引用纯文字内容；如果已混入工具文本，说明"消息已送达飞书，忽略格式问题"。配置层无解——`mirrored` 标志是正常安全机制，与此现象无关。
14. **Feishu bot被踢出群聊（[230002]）**：cron job的`deliver: "origin,feishu"`推送全部失败，报`[230002] Bot/User can NOT be out of the chat`。所有飞书推送静默fallback到origin（当前会话），造成消息堆积。**解法**：把bot重新加回飞书群；临时把cron job的deliver改为`"origin"`只发这里，修好飞书再改回`"origin,feishu"`。
15. **解析脚本路径**：实际路径 `~/skills/wechat-article-parser/`（无`.hermes`前缀），不是 `~/.hermes/skills/`

---

## 关联技能

```
wechat-article-parser         # 文章解析脚本
content-multiplatform          # Claire文风参考（bukeping_articles_02_05.md）
guizang-social-card-skill     # Midnight Ink模板和装饰元素
```
