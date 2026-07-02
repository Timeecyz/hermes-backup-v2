---
name: wechat-article-writing
description: 微信公众号文章生成+发布工具（WAW）。触发词：WAW、写公众号、生成公众号文章、公众号改写、生成引流文章、生成配图、文章转写、Claire风格文章、发布公众号。核心功能：生成文章→生成配图提示词→存Notion→推草稿箱，一条龙完成。
---

# 公众号文章改写+生成+发布 Skill（WAW）

> **触发规则**：当用户消息中包含"写公众号"、"生成公众号文章"、"WAW"、"发布公众号"等关键词时，自动启用本技能。

将微信公众号文章快速转化为符合 Claire CHEN 风格的爆款引流公众号文章，配套生成配图提示词，**自动推送到微信草稿箱**，一条龙完成。

---

## ⚡ 自动执行流程（零配置启动）

> **⚠️ CRITICAL PITFALL: Never write a bare article body**
>
> The #1 mistake is delivering only the article body without the full 15-module Claire structure.
> **When in doubt, ALWAYS load this skill FIRST before writing.**
> The skill defines the complete output shape — skipping it means missing the header, footer, 4-step deliverables, and prompts that the user expects.
>
> This skill was actively consulted mid-session and the agent still omitted the Claire 15-module structure. That failure mode is now hard-coded as a mandatory gate below.

## ⚡ Pre-Flight Check（收到链接后立即执行！）

> ⚠️ **这个步骤在任何情况下不能跳过。**
> 
> 今天（2026-06-29）的教训：用户说"富卫"但给了友邦链接，管家直接开始写，写完才发现是友邦的文章，白跑一趟。
> 
> **触发条件**：收到公众号文章链接时，在做任何其他动作之前，先：
> 1. 快速提取文章标题（用解析脚本的初步输出即可）
> 2. 对照用户说的"发富卫"/"发友邦"，确认匹配
> 3. 不匹配 → 立即问用户："你发的是[标题]，是今天要发的这篇吗？"
> 4. 匹配 → 才进入Step 1 解析文章

### ⚡ 自动执行流程（零配置启动）

**Before writing ANY article, always load this skill first.** The skill defines the complete output shape.

```python
# First: load the skill
skill_view(name="wechat-article-writing")
```

**Then execute the full pipeline:**

```
1. 识别主题 → 2. 搜索数据 → 3. 写文章（含完整15模块 Claire结构）
→ 4. 生成配图提示词 → 5. 保存到Notion
→ 6. 推送微信草稿箱 → 7. 输出四件套
```

---

### ⚠️ PITFALL: Notion API Block Append Endpoint

When appending blocks to a Notion page, the correct endpoint is **`blocks/{PAGE_ID}/children`** (NOT `pages/{PAGE_ID}/blocks`). The latter returns `invalid_request_url`.

Workaround: connection resets are common on bulk block writes. Use batched writes (4 blocks per batch) with retry logic (3 attempts, 1s sleep between batches).

---

## 📥 输入方式

支持三种方式，任意一种即可启动：

| 方式 | 说明 | 示例 |
|------|------|------|
| 甩链接 | 直接丢公众号原文链接 | `帮我写公众号：https://mp.weixin.qq.com/s/xxx` |
| 甩主题 | 描述需求，我搜索+写 | `写一篇关于HIBOR的科普公众号` |
| 甩关键词 | 简短关键词启动 | `写公众号：世代悦享3` |

---

## 📊 数据搜索规范（必须执行！）

### 搜索要求

**每次写文章前，必须搜索最新数据！**

| 步骤 | 操作 | 要求 |
|------|------|------|
| 1 | 搜索核心主题数据 | 至少2个权威来源（官网、监管机构、主流财经媒体） |
| 2 | 提取关键数据 | 数字、百分比、对比数据必须标注来源 |
| 3 | 标注数据来源 | 正文内嵌格式 + 文末数据来源专区 |

---

## 📝 文章输出规范（15模块 + 强制结尾四件套）

### Claire CHEN 固定15模块格式

| 序号 | 模块 | 说明 |
|------|------|------|
| 1 | 自我介绍 | 💡 Claire CHEN 固定开头 |
| 2 | 公众号名片 | 欢迎关注，一起守住财富 |
| 3 | 推荐关注 | |
| 4 | 上期回顾 | 系列文章引流上期（可选） |
| 5 | 问题引入 | 读者疑问切入 |
| 6 | 正文 | PART 01/02/03... 分节，数据有来源标注 |
| 7 | 写在最后 | 行动建议 + 风险提醒 |
| 8 | 下期预告 | 系列文章才有 |
| 9 | 公众号名片 | 重复出现加强印象 |
| 10 | 互动引导 | 点赞/留言/分享 |
| 11 | 往期推荐 | 3-5篇相关文章 |
| 12 | 名片图片 | **此处插入图片：名片** |
| 13 | 风险提示 | 声明文字 |
| 14 | 喜欢作者 | 赞赏引导 |
| 15 | 作者署名 | 环球经纪人Claire |

---

### 🖼️ 配图插入标记规范（强制！）

| 用途 | 插入标记 | 比例 |
|------|---------|------|
| 封面图 | **此处插入图片：封面-fengmian** | 2.35:1 |
| 数据/信息图 | **此处插入图片：数据图-序号** | 16:9 |
| 对比图 | **此处插入图片：对比图-序号** | 16:9 |
| 总结图 | **此处插入图片：总结图** | 16:9 |
| 风险提示图 | **此处插入图片：风险图** | 16:9 |
| 名片图 | **此处插入图片：名片** | 1:1 |

---

## 🚨 蛮子公众号封面规范（必须遵守！）

### 默认风格：Midnight Ink 深色暖金（2026-06-03起）

蛮子确认：以后所有公众号封面默认用 **Midnight Ink 深色暖金**，无需再问。

**配色：**
| 元素 | 色值 |
|------|------|
| 背景 | `#0e0d0c` (深黑) |
| 强调色 | `#d4a04a` (暖金) |
| 文字 | `#ece2cf` (米白) |
| 次要文字 | `rgba(236,226,207,.40-.55)` |

**Midnight Ink 的 ONLY official dark Editorial 配色，不能用其他深色变体。**

### 封面图比例（微信标准）
| 用途 | 比例 | 尺寸 |
|------|------|------|
| 封面图（消息列表） | 2.35:1 | 940×400px |
| 封面图（转发卡片） | 1:1 | 1080×1080px |
### 封面图生成工具（2026-06-25 修订——中文内容必须用 PIL）

**配图统一走 guizang-social-card-skill，禁止调用 image_generate/fal.ai。**

中文内容（公众号封面、金句卡片）必须用 Python PIL 渲染：
- guizang-social-card-skill 内置 `references/chinese-font-render-pil.md` 参考文档
- PIL 渲染输出 PNG → MiniMax VLM 验证 → 发飞书蛮子确认 → 蛮子手动上传微信公众号素材库
- 英文金句卡片可用 HTML + Playwright

**当前已验证路径（2026-06-20）：**
公众号封面图（21:9 + 1:1）→ guizang-social-card-skill → PIL → 发飞书 → 蛮子手动上传

---

### 蛮子文章发布流程（必须遵守！）

1. 文章写完后，**先发飞书给蛮子确认**，不直接推送草稿箱
2. 蛮子确认OK后，才走 wenyan-cli 推送或手动粘贴草稿箱
3. 配套4件套（封面图Prompt+摘要+爆款标题+朋友圈转发内容）要一起给她
4. 发飞书用 `send_message`，target: `feishu:ou_72dbf7598ab4270ed7f5180bf41fd689`
5. **作者署名注意**：两个公众号署名不同——
   - 「不躺平的钱」：**环球经纪人Claire**
   - 「高能量女孩日记」：**傲娇陈蛮子**
6. **播客转文章**（「高能量女孩日记」常见场景）：文末必须加来源标注（播客名+集数）+ 文末引导关注公众号回复关键词获取文稿

### 播客转公众号文章标准模板（2026-07-02验证）

文章开头加：
```
*本文来自播客「纵横四海」EP83——《少有人走的路》：每个人都有自己的奥德赛，听后感。*
```

文章结尾加：
```
**作者：傲娇陈蛮子**
**来源：播客「纵横四海」EP83《少有人走的路》**

---

如果你觉得这篇文章有用，欢迎**关注「高能量女孩日记」**，并在后台回复**"关键词"**——我把该集播客全文文稿整理好了，分享给你。
```

### 蛮子文章改写偏好
改完后直接飞书发给她，不走草稿箱推送。她看完确认后再更新草稿箱。

---

### 人类化改写流程（humanizer-zh）

当蛮子要求"去AI味""润色""改写"时，必须调用 `humanizer-zh` skill 进行润色。

**「高能量女孩日记」蛮子文风特征（去AI味必读）：**
- 干脆利落，善用01/02/03数字分段
- 不用"太香了/绝绝子/大家/相信我"等词
- 有锐度有温度，不用大词（人生/永远/彻底）
- 结尾抛问题把话头还给读者，不做全文总结
- 用具体场景和数据承载情绪

**humanizer-zh 执行流程：**
1. 输出第一版改写
2. 自问："下面这段为什么一眼像AI写的？" 列出残留痕迹
3. 再输出一版彻底去AI味的最终版
4. **关键：完成后必须朗读一遍**，感觉不自然的地方继续调

### 2. 获取微信读书 API Key（必须先查 secret&API.md！）

**蛮子明确要求：不要问，先查。**

查 `~/.hermes/secret&API.md`，找 `微信读书` 部分：
- 有 key → 直接用（环境变量 `WEREAD_API_KEY=wrk-xxxx`）
- 没 key → 用公开信息整理核心内容存 Notion，callout 标注「微信读书API未配置，暂无个人划线笔记，后续补充」

### 3. 生成封面图

**默认风格：Midnight Ink 深色暖金（2026-06-03起）**

蛮子确认：以后所有公众号封面默认用 **Midnight Ink 深色暖金**，无需再问。

**配色：**
| 元素 | 色值 |
|------|------|
| 背景 | `#0e0d0c` (深黑) |
| 强调色 | `#d4a04a` (暖金) |
| 文字 | `#ece2cf` (米白) |
| 次要文字 | `rgba(236,226,207,.40-.55)` |

**封面图比例（微信标准）**
| 用途 | 比例 | 尺寸 |
|------|------|------|
| 封面图（消息列表） | 2.35:1 | 940×400px |
| 封面图（转发卡片） | 1:1 | 1080×1080px |

**封面图生成工具：** 子 Agent 调用 `guizang-social-card-skill`，theme=`midnight-ink`，输出 21:9 + 1:1 配对封面，蛮子确认后再用。

**配图比例：**
| 用途 | 比例 |
|------|------|
| 封面图（消息列表） | 2.35:1 |
| 封面图（转发卡片） | 1:1 |
| 数据图/信息图 | 16:9 |

---

## 📦 存档与Notion保存

### 文章目录结构

```
gongzhonghaoneirong/{系列}/{序号-中文描述}/
├── 公众号文章.md              # 完整文章（含所有标记）
├── 配图提示词.md             # 所有配图的AI生成提示词
├── 公众号推荐概要.md          # 120字推荐概要
├── 朋友圈转发文案.md          # 3条朋友圈文案
├── 00-fengmian.png           # 封面图（消息列表 2.35:1）
├── 00-fengmian-card.png       # 封面图（转发卡片 1:1）
├── 01-xxx.png                # 数据图（16:9）
├── 02-xxx.png                # 信息图（16:9）
└── 03-xxx.png                # 总结图（16:9）
```

### Notion保存（公众号内容库）

文章完成后，将以下内容存入 Notion 公众号内容库（ID: `34acd9aa-41cc-818f-aae0-c6ce9e77036f`）：

| 字段 | 内容 |
|------|------|
| 名称 | 文章标题 |
| 状态 | 草稿/待发布/已发布 |
| 类型 | 系列/热点/科普/产品解析 |
| 标签 | 根据主题打标签 |
| 配图 | 封面图文件 |
| 发布日期 | 计划发布日期 |
| 负责人 | Claire CHEN |

---

## 🔥 微信草稿箱推送流程

### 第一步：获取Access Token

```python
APPID = 'wx37f93a23f90770b4'
APPSECRET = 'c5fc89db461f4de7d55b65091979ce66'
r = requests.get('https://api.weixin.qq.com/cgi-bin/token', params={
    'grant_type': 'client_credential', 'appid': APPID, 'secret': APPSECRET
})
TOKEN = r.json()['access_token']
```

**服务器出口IP白名单：** `43.162.90.214`（需在微信公众平台后台添加）

### 第二步：上传封面图（永久素材）

```python
from PIL import Image, ImageDraw
import io

# 生成封面图（深蓝+金色主题，比例2.35:1）
img = Image.new('RGB', (940, 400), '#1a3a5c')
d = ImageDraw.Draw(img)
# 添加标题文字...
buf = io.BytesIO()
img.save(buf, 'PNG', quality=85)
buf.seek(0)

# 上传为永久素材
r2 = requests.post(
    f'https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={TOKEN}&type=image',
    files={'media': ('cover.png', buf, 'image/png')}
)
THUMB_MEDIA_ID = r2.json()['media_id']
```

### 第三步：MD转WeChat HTML

### 第四步：推送到草稿箱（⚠️ 必须用 urllib，不能用 requests）

**⚠️ 重要：requests.post 的 json= 参数会导致中文乱码（变\u转义），必须换用 urllib**

```python
import urllib.request, json

# token 获取、封面上传用 requests（没问题）
# 推送草稿必须用 urllib！

article = {
    'title': '微信标题（≤11字）',
    'author': 'Claire',
    'digest': '摘要（≤27字，勿超）',
    'content': html_content,
    'thumb_media_id': THUMB_MEDIA_ID,
    'need_open_comment': 1,
    'only_fans_can_comment': 0,
}

# ✅ 正确方式
payload = json.dumps({'articles': [article]}, ensure_ascii=False).encode('utf-8')
req = urllib.request.Request(
    'https://api.weixin.qq.com/cgi-bin/draft/add?access_token=' + TOKEN,
    data=payload,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
r3 = urllib.request.urlopen(req)
result = json.loads(r3.read())
print(result)  # {'media_id': '...', 'item': [...]}

# ❌ 错误方式：requests.post + json= 会导致乱码
# r3 = requests.post(url, json={'articles': [article]}, headers={...})
```

---

## ✅ 结尾四件套（自动输出！）

### 1. 爆款标题（3个供选择）

| # | 标题 | 风格 |
|---|------|------|
| A | {标题A} | {风格描述} |
| B | {标题B} | {风格描述} |
| C | {标题C} | {风格描述} |

### 2. 公众号推荐概要（≤120字）

摘要必须控制在120字以内（蛮子硬约束）。
- 直接说内容，不说"本文将…"
- 包含1-2个核心数字或关键词
- 最后一句是行动钩子或情绪落点

### 3. 朋友圈转发文案（2条选择）

朋友圈文案不用"痛点/数字/互动"三段式模板，直接给两个差异版本：
- 版本A：简洁版（5-8句，说清楚核心故事）
- 版本B：情绪版（以金句开场，有画面感）

### 标题生成规范（关键！）

蛮子说"标题不太好"是高频信号——初始标题往往不够好。
每次给标题前，先问：**文章的核心反差/翻转是什么？**

| 标题风格 | 公式 | 适用场景 |
|---------|------|---------|
| 反差型 | "有钱人从不问X，只问Y" | 认知翻转类 |
| 数字型 | "X岁开始Y，第N年起每年Z" | 方案/案例类 |
| 情绪型 | "她做了X，说了一句话" | 故事类 |

禁忌：主标题确定后，副标题不要重复主标题的同一个词。主副标题形成"问题-答案"或"现象-本质"关系。

标题方向确认后，再出副标题选项，蛮子选完再出四件套。

> 注意：先生成标题方向，蛮子确认后再出四件套。不要在标题方向未确认前就完成四件套。

### 附：视频脚本调试沉淀

视频脚本调试方法论已沉淀至 `wechat-video-script-skill`。
当蛮子说"写视频脚本"时，调用该skill而不是在文章skill里处理视频内容。
当蛮子说"帮我看看脚本吸引力"时，用该skill的"情绪诊断"流程先说问题，再写优化版。
---
{pain point}
{core message}
💡 {highlight 1}
💡 {highlight 2}
👉 {cta}
#保险科普 #香港保险 #财富管理

---

### 选项2：数字冲击型
---
{numbers/phenomenon}
{interpretation}
✨ {highlight 1}
✨ {highlight 2}
{interaction}
#港险新知 #{topic}

---

### 选项3：互动提问型
---
{question that prompts thinking}
{professional answer}
你们觉得呢？留言聊聊 👇
{topic tags}

---

## 🎨 配图提示词生成规范

**手绘草书风规范：**
- ✅ 纸质肌理米色/米白色背景，温暖手工质感
- ✅ 红色/黑色大号毛笔草书字体
- ✅ 中文草书，流畅韵律感，清晰可读
- ✅ 2-4个清晰小节，每节简短精炼
- ✅ 简单有趣的手绘图标
- ✅ 充足留白空间
- ❌ 冰冷金融图表、写实风格、高科技感

| 序号 | 类型 | 比例 | 必须性 |
|------|------|------|-------|
| 01 | 封面图 | 2.35:1 | 必须 |
| 02 | 数据图 | 16:9 | 每个核心数据点 |
| 03 | 信息图 | 16:9 | 每2-3个要点 |
| 04 | 总结图 | 16:9 | 结尾行动建议 |
| 05 | 风险图 | 16:9 | 风险提示区块 |
| 06 | 名片图 | 1:1 | 作者署名区 |

---

## 🎬 视频号脚本规范（视频号教育金系列）

当蛮子说"视频号脚本"、"拍视频"、"视频文案"时启用此模块。

### 视频号合规红线（绝对禁止！）

| 禁止内容 | 违规后果 |
|---------|---------|
| 具体公司名（如"安盛"、"友邦"等） | 限流/封号 |
| 具体产品名（如"盛利2"、"充裕未来"等） | 限流/封号 |
| "保证领取"、"写进合同"等确定收益表述 | 违规 |
| 具体收益率数字（如"6%"） | 违规 |
| "本金不变"、"本金回来" | 误导性表述 |

### 合规可用表述

- ✅ "境外储蓄计划"、"美元储蓄"
- ✅ "账户"、"规划"
- ✅ "孩子18岁出国"、"大学学费"
- ✅ 结尾必须加免责声明

### 免责声明标准文本

```
内容仅供参考，不构成投资建议。保险产品由保险公司承保，详情请参阅产品说明书。
```

### 脚本结构模板

```markdown
【开场钩子】（0:00-0:20）
*画面：XXX场景*
叙述：{引发好奇的具体问题/场景}

*剪辑提示：特写表情/细节镜头*

---

【核心数据1：存钱计划】（0:20-0:50）
*画面：简单动画——时间轴*
叙述：{具体年龄+存钱计划}

*剪辑提示：数字动画逐年累加，"X年"节点用箭头强调*

---

【核心数据2：第一个提取场景】（X:X0-X:X0）
*画面：{相关真实场景素材}*
叙述：{提取金额+用途}

*剪辑提示：素材+配图标动画*

---

【核心数据3：第二个提取场景】（X:X0-X:X0）
*画面：{相关真实场景素材}*
叙述：{提取金额+用途}

*剪辑提示：素材+时间轴动画*

---

【金句收尾】（X:X0-X:X0）
*画面：黑底白字大字居中*
叙述：{金句}

*剪辑提示：金句卡片3秒停留*

---

【互动引导 + 合规声明】（X:X0-X:X0）
*画面：白底文字+底部小字免责声明*
叙述：{互动问题}

*剪辑提示：底部加免责声明小字*
```

### 素材来源

| 场景 | 搜索关键词 | 链接 |
|------|-----------|------|
| 母子/亲子 | `mother child hugging / parent child school` | https://www.pexels.com/search/videos/ |
| 大学留学 | `university campus / graduation ceremony / student library` | https://www.pexels.com/search/videos/ |
| 妈妈生活 | `woman traveling / afternoon tea / happy retired` | https://www.pexels.com/search/videos/ |
| 通用素材 | `business meeting / family finance` | https://www.pexels.com/search/videos/ |

- Pexels所有视频免费商用，无需署名
- 视频号比例9:16竖版，素材选竖版或中性比例再裁剪
- 金句卡片和免责声明用PIL生成（知识分子干净风v3）

### 提词器脚本格式

给蛮子的提词器脚本：纯文字版，无格式符号，直接粘贴使用。
每段建议朗读时长写在括号里。

---

## 📌 合规底线（绝对禁止突破）

- ❌ 不承诺收益
- ❌ 不保证理赔
- ❌ 不虚构数据
- ❌ 禁止"保本""稳赚""零风险"等违规表述
- ✅ 分红产品必须区分"保证收益"与"非保证收益"
- ✅ 跨境保单必须提示：监管、汇率、税务、法律适用

---

## 🚀 执行检查清单

- [ ] 识别到"写公众号"触发词
- [ ] 已搜索主题相关权威数据（≥2个来源）
- [ ] 文章包含 Claire 15模块
- [ ] 关键数据有来源标注
- [ ] 文末有数据来源专区
- [ ] 配图位置有明确标记
- [ ] **已推送到微信草稿箱**
- [ ] **已保存到Notion公众号内容库**
- [ ] 文章结尾有四件套
- [ ] 已生成配图提示词

## ⚠️ 数字核查规范（所有文章必须执行）

当文章涉及任何数据时（年龄、金额、年份、收益率、分红实现率、评级、业绩增长），**监察官必须逐条验算**，不能信任原始输入或 subagent 的估算。

**关键原则：先有原文数据，才能写文章。禁止在未读取原文的情况下估算数字。**

**Subagent 写作的，必须先把原文内容传入 context，不能让 subagent 自己搜索数据。**

违规模式（2026-06-27 实测）：subagent 在未读取原文的情况下，估算产品名+数字（用"盈聚天下/盈聚世代"等原文未提及的名字，用31%代替实际的7%），监察官发现后才修正。

正确流程：
1. 主 agent 先 `web_extract` 或 Playwright 抓取原文
2. 主 agent 提取并核实关键数字（产品名、兑现率、评级、时间）
3. 将**已核实的数据**注入 sub-agent prompt，而非让 sub-agent 自己搜索
4. sub-agent 写作完成后，主 agent 再次比对原文验算

| 数据类型 | 核查方法 |
|---------|---------|
| 分红实现率/业绩数字 | 必须与原文逐条核对，产品名+数字+年份缺一不可 |
| 评级/机构名称 | 必须标注（如"穆迪Baa1"，不能简化成"穆迪A2"） |
| 客户案例年龄/金额 | 验算：投保年龄+缴费年限+第N年=实际领款年龄 |
| 业绩增长百分比 | 区分年份（2024年 vs 2026年Q1是完全不同的数字） |

**Subagent 写作后，监察官核查流程不可跳过：**
1. 读取原文内容（浏览器/Playwright抓取）
2. 对比 subagent 输出的数字与原文
3. 发现差异 → 列出"修正项：原文→修正后"告知用户
4. 用户确认方向后 → 再修正文章

### 验算规则

| 字段类型 | 验算方法 |
|---------|---------|
| 投保/领款年龄 | 投保年龄 + 缴费年限 + 第N年 = 实际年龄 |
| 领款金额 | 原文字面数字 vs 验算数字必须完全一致 |
| 累计年份 | 终止年龄 - 起始年龄 = 持有年限 |
| 汇率换算 | 需标注汇率假设（如"约"），不得写死 |
| 倍数/收益 | 本金 vs 总领取 vs 剩余，三数逻辑自洽 |

### 常见错误模式（适用于所有文章）

| 错误 | 原因 | 正确做法 |
|------|------|---------|
| 分红实现率数字与产品名对不上 | subagent 估算数字而非引用原文 | 必须找到原文对应数字 |
| 评级年份/级别混淆 | 穆迪Baa2上调至Baa1 ≠ A3升至A2（不同指标） | 评级原文怎么写，文章就怎么用 |
| 业绩增长数字张冠李戴 | 把2024年数字安到2026年身上 | 数字必须带年份，且与原文一致 |
| 年龄差1岁 | 35岁投保+15年=50岁，但第15年末=51岁 | 缴费完成后才开始计算持有期 |
| 年龄差2岁 | 54岁投保+18年=72岁，写成70岁 | 第18年≠72-54，直接加会少1年 |
| 累计金额对不上 | 取整+复利滚存混算 | 分段列出：取本金+历年领取+剩余 |

### 发现错误的处理方式

1. 在回复中明确列出"修正项：原文→修正后"
2. 修改文章后，告知用户核查发现的问题
3. 确认用户同意后，再推进下一步（封面图/视频脚本）

### 飞书DM已知限制

飞书跨应用发送DM（open_id跨app）返回 `99992361 open_id cross app`，是已知限制。文章直接展示给用户审阅，不要花时间反复重试。

---

## 附录：蛮子内容存储决策指南

- `references/memory-vs-skill.md` — 存 memory 还是存 skill 的判断标准，蛮子自述原则
- `references/wechat-playwright-fetch.md` — 微信公众号文章 Playwright 移动端抓取方案（含解析脚本）
## 附录：公众号文章工具链（wechat-article-search 内容摘要）

> `wechat-article-search` 已合并至此技能，此处保留摘要便于直接查用。
>
> **微信文章抓取**（Playwright 移动端方案）见 `references/wechat-playwright-fetch.md` — iPhone UA + 393×852 viewport 可绕过微信验证墙。

---

---

# 🗂️ 附录B：姐妹技能速查（已合并入本 umbrella）

以下技能的功能已整合进上方工作流，保留供直接查阅：

## B1. 微信公众号Claire风格重写（WARC）— `wechat-article-rewriting-clairestyle`

**触发词**：用户提供公众号原文链接、HTML/Markdown文件或明确重写意图时自动激活。

**完整流程**：抓取文章 → 结构拆解+仿写 → Claire风格重写 → 监察官核查 → 生成四件套 → 存入本地 → 飞书确认 → 推送草稿。

**关键差异 vs WAW**：
- WAW = 从零生成 / 改写新文章（用户提供主题/关键词）
- WARC = 改写已有公众号文章（用户提供原文链接）
### 监察官核查（强制步骤，不可跳过）

**Subagent 写作的，必须先把原文内容传入 context，不能让 subagent 自己搜索数据。**

违规模式（2026-06-27 实测）：subagent 在未读取原文的情况下，估算产品名+数字（用"盈聚天下/盈聚世代"等原文未提及的名字，用31%代替实际的7%），监察官发现后才修正。

正确做法：
- 主 agent 先抓取原文（Playwright iPhone 方案）
- 将原文核心数据提取后，**在 subagent goal 里直接传入原文数字**
- subagent 的 context 必须包含：「以下数据来自原文，请勿更改或估算：[原文数字]」

**监察官逐条验算流程不可跳过：**
1. 读取原文内容
2. 对比 subagent 输出数字与原文
3. 发现差异 → 列出"修正项：原文→修正后"
4. 用户确认方向后 → 再修正文章

## B2. 微信公众号草稿箱发布（Publisher）— `wechat-publisher`

**触发词**：「推送文章」「发布草稿」「微信公众号」。

**两种状态**：
- **状态A（最常见）**：文章已在草稿箱，只需发布 → 直接问蛮子要发哪篇
- **状态B**：从零写文章并推送 → 走 WAW 或 WARC 流程

**API凭证**（已配置，直接使用）：
- AppID: `wx37f93a23f90770b4`
- AppSecret: `c5fc89db461f4de7d55b65091979ce66`

**完整推送流程（含封面图）**：
1. 获取 token → 2. PIL压缩封面（<64KB）→ 3. urllib multipart上传永久素材（返回XDSx前缀）→ 4. draft/add推送

**已知坑**：title+author合计≤33字节；正文图片用requests.files{}；永久素材用urllib multipart；execute_code含中文HTML会SyntaxError，正确做法是写脚本到/tmp/再terminal执行。

详见：`references/wechat-draft-api.md`、`references/push-draft-proven.md`

## B3. 微信群聊日报生成 — `wechat-daily-report`

**触发词**：分析微信群聊天记录、生成日报图片。

**输入**：微信群聊天记录JSON文件（含messages数组，每条消息含sender/accountName/timestamp/type/content）。

**三步流程**：
1. `python scripts/analyze_chat.py <聊天记录.json>` → 生成stats.json + simplified_chat.txt
2. AI分析simplified_chat.txt，按`references/ai_prompt.md`格式生成ai_content.json
3. `python scripts/generate_report.py --stats stats.json --ai-content ai_content.json --output report.png`

**输出**：手机端分辨率PNG长图（430×932 @3x，iPhone 14 Pro Max）。

## B4. 微信朋友圈爆款文案生成 — `wechat-moments-viral-generator`

**触发词**：生成朋友圈文案、爆款文案、朋友圈推广。

**输入参数**：product_scene + style（reseller/promote/personal_ip/motivational/flash_sale）+ count。

**输出**：主文案 + 配套emoji + 配图建议 + 最佳发布时间 + 互动引导话术。

---

# 🗂️ 附录C：热点雷达与选题推荐（相关技能）

## C1. 热点雷达 — `wechat-hot-topic-radar`

**触发词**：「热点雷达」「今日热点」「扫描热点」。

每日自动扫描微博/知乎/百度热搜，过滤保险/理财/赚钱/女性成长相关内容，存入Notion热点库并推送飞书。

**过滤关键词优先级**（1-35依次优先）：香港保险 → 跨境理财 → 香港银行卡 → 保险 → 理财 → 存款 → 赚钱 → 养老 → 退休 → 储蓄 → 女性养老金 → 金钱心理学 → 投资认知 → 法律/税务/CRS/资产配置/遗产税/房产税/婚姻财产/财富传承/家族信托/离岸资产/基金/股票/国债/外汇/加密货币 → 财务自由/被动收入/副业/FIRE。

**数据源状态（2026-06实测）**：百度热搜主榜✅可用、百度财经榜✅最有价值（私募/南向资金）、B站热门✅可用；微博/今日头条❌不可用。

**cron配置**：每天08:00自动触发。

## C2. 智能选题推荐 — `wechat-topic-recommender`

**触发词**：「选题推荐」「今日选题」「自动选题」。

热点×历史数据×评分公式 → 选题推荐 → 写入Notion选题库 → 飞书推送。

**评分公式**：推荐分 = 新鲜度分×0.3 + 历史表现分×0.4 + 契合度分×0.3

**行动阈值**：≥4.5分→P1必须写 / 4.0-4.4→P2建议写 / 3.5-3.9→P3观察 / <3.5→不入库。

**关键原则**：热点不能单独写，必须强制关联落地动作（引导开户/投保/咨询）；热点事件型（84阅读0转化）是流量陷阱。

**内容类型基准数据**：实操刚需型（香港银行开户）篇均阅读58.7最高转化⭐⭐⭐⭐⭐；合规透明型（CRS/税务）45精准⭐⭐⭐⭐；专业产品型（香港保险）24.9稳定⭐⭐⭐；热点事件型84阅读0转化⚠️流量陷阱。

### 搜索功能

当用户需要查找微信公众号文章时：

1. **确认关键词** — 用户提供的搜索词
2. **执行搜索** — `node scripts/search_wechat.js "关键词"`
3. **返回结果** — 标题、摘要、发布时间、公众号名称、可访问链接

### 依赖
```bash
npm install -g cheerio
```

### 场景
- 用户说"搜某个关键词的公众号文章"
- 需要快速获取：标题、摘要、发布时间、公众号名称、链接

### wechat-article-to-markdown 补充说明

微信公众号文章转 Markdown（`mp.weixin.qq.com` 链接）时：

- 移动端渲染（iPhone Safari UA + 393×852 viewport）
- 支持临时分享链接（tempkey）正常渲染
- 懒加载图片需滚动触发 `data-src`

使用 `wechat-article-to-markdown-v2` 技能获取完整转换流程。

---

## 🖼️ Pexels配图搜索规范（重要！）

### 搜索技巧

蛮子经常需要配图，以下搜索关键词经过验证：

**教育金主题：**
- `family saving money` / `child saving coins`
- `college savings` / `education savings`
- `money education` / `coin jar`

**香港保单/保险主题：**
- `insurance policy` / `man signs insurance`
- `travel documents` / `passport`
- `insurance contract`

**财务数据演算类（图表配图）：**
- `financial charts` / `financial growth`
- `calculator notebook coins`
- `financial planning flat lay`
- `stock market chart` / `investment growth`

**储蓄/财富主题：**
- `money jar` / `coin jar`
- `gold coins finance`
- `savings jar`

### 常用链接（直接访问下载）

| 类型 | 链接 |
|------|------|
| 储蓄罐全家福 | https://www.pexels.com/search/family%20saving%20money |
| 财务图表 | https://www.pexels.com/search/financial%20charts |
| 计算器+笔记本 | https://www.pexels.com/search/financial%20calculator |
| 股票增长图 | https://www.pexels.com/photo/stock-market-chart-showing-significant-growth-30268012 |
| 财务规划平铺 | https://www.pexels.com/photo/black-calculator-beside-coins-and-notebook-5466785 |
| 教育储蓄 | https://www.pexels.com/search/college%20savings |

### 注意事项

- ⚠️ Pexels 有Cloudflare防爬，直接访问搜索页会触发验证。用 `web_search` 搜索关键词，再从结果中提取图片链接
- ⚠️ Tavily 搜索（`web_search`）间歇性403，换用普通搜索模式
- ✅ 所有Pexels图片免费商用，无需标注来源（但标注更好）
- ✅ 配图插入文章前，建议覆盖原有数据标注或水印