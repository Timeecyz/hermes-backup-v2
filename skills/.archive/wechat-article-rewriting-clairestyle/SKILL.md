---
name: wechat-article-rewriting-clairestyle
description: 微信公众号文章全流程重写助手（WARC）。当用户提供微信公众号文章链接、HTML/Markdown文件或明确重写意图时使用此技能。完整流程：抓取文章 → 结构拆解+仿写 → Claire风格重写 → 监察官核查 → 生成四件套 → 存入本地 → 飞书确认 → 推送草稿。
强制规则: 1）所有数据必须标注具体出处（机构名+时间+数据值） 2）原文数据必须保留，仅换表达方式，不能删除或模糊化 3）文章必须通过监察官核查才可发出
version: "1.2.0"
icon: 📝
os: linux, macos
tags: wechat, article, rewriting, notion, publish
---

# WARC - 微信公众号Claire风格重写助手

**⚠️ 配图工具使用规则（2026-06-25 修订——与下方 2026-06-05 规则冲突，以此条为准）**

**image_generate / fal.ai 已硬性禁用**，不论任何情况，不再调用。

蛮子配图统一走 guizang-social-card-skill：
- **公众号封面图（21:9 + 1:1）**→ guizang-social-card-skill → PIL 渲染 → MiniMax VLM 验证 → 发飞书蛮子确认 → 蛮子手动上传微信公众号素材库
- **金句卡片 / Pull Quote Card**→ guizang-social-card-skill → PIL 渲染（中文内容禁止 HTML+Playwright，沙盒字体缺失会显示方块）→ 验证 → 发飞书 → 蛮子手动上传
- **章节配图**→ 蛮子在豆包/即梦生成后发给我，我负责上传素材库 + 推送草稿

**⚠️ 与下方 2026-06-05/06 规则冲突，以此条为准。**

---

## 触发条件

满足以下任一条件即自动激活本技能：

1. **微信公众号链接** — 用户发送 mp.weixin.qq.com/s/... 链接
2. **HTML/Markdown文件** — 用户发送 .html 或 .md 文件，或直接粘贴文章正文
3. **播客/非公众号内容** — 用户提供播客文字稿、PDF、Notion笔记等来源，要求改写成公众号文章
4. **明确意图** — 用户说"帮我改成Claire风格"/"改成公众号内容"/"重写"/"写一篇公众号文章"等

用户发送文件后未说明平台时，默认按「不躺平的钱」Claire风格处理。

## 重要规则（必须遵守）

### ⚠️ 数据引用规则

1. **所有数据必须标注具体来源**
   - 不能只写"根据市场数据"，要写"根据香港保监局2025年数据"
   - 不能只写"机构上调目标价"，要写"高盛于2026年5月上调友邦目标价至120港元"
   - 具体到：机构名、时间、数据值

2. **原文数据要保留，换表达方式**
   - 原文："友邦连续12年香港第一"
   - 重写后："根据香港保监局最新数据，友邦已连续12年位列香港新造保单总保费第一名"（保留数据，换表达）
   - 不能删除数据、不能模糊化数据

3. **数据格式规范**
   - 百分比要保留：新业务价值增长15%至55.16亿美元
   - 排名要保留：连续12年香港第一
   - 时间要保留：2025年10月入选D-SII名单
   - 对比数据要保留：市值大涨60%以上

---

## 工作流程（6步）

### STEP 0：确认文章角度（必先执行，不许跳步）

改写文章前，**必须先问蛮子想要哪个方向**，不能凭默认理解直接动笔。

常见方向选项：
- A. [具体方向A]
- B. [具体方向B]
- C. 其他（用户补充）

蛮子回复方向后，记录在任务里，然后才进入 STEP 1 写稿。

**⚠️ 禁止：** 蛮子还没选方向就开始写。

### Step 1：抓取文章（仅公众号来源需要）

使用 `wechat-article-parser` 脚本抓取文章内容：

```bash
/usr/bin/python3 /home/agentuser/skills/wechat-article-parser/scripts/wechat_parser.py "<URL>"
```

加 `--save --output /tmp/article.json` 可保存JSON备份。

**注意：** 备用路径 `/home/agentuser/skills/wechat-article-parser/scripts/wechat_parser.py`。

### STEP 2：拆解文章热门结构 + 爆款要素 + 仿写全文

1. 拆解原文结构（选题切入/核心观点/论证逻辑/结尾方式）
2. 提取爆款要素（哪句话/哪个观点最吸引人）
3. **标注所有数据及其来源**
4. 仿写完整全文（保持原意，但更符合传播逻辑）

**⚠️ 开头逻辑规则（2026-06-08 新增）：**
改写市场事件/政策解读类文章时，禁止直接给结论。必须先还原读者的"担心链"：
> 看到X现象 → 产生Y误解 → 我的回答是什么

例：股价跌 → "公司出问题了" → 股价≠保单，是两个东西

没有这个过渡，文章逻辑链断裂，读者不知道你为什么突然说"跟保单没关系"。

**常见错误模式：**
- ❌ 直接说"这次的下跌跟你保单没关系" → 读者问号：什么下跌？
- ✅ 先引用后台真实问题 → 解释为什么读者会往那边想 → 再给答案

**开头模板（政策/市场事件类）：**
```
这周后台收到最多的问题是：「XXX」
我能理解这种担心。
很多人看到X，本能地觉得"Y"。这个逻辑对普通上市公司或许成立，但对保险公司来说，股价和保单是两个完全不同的东西。
这篇文章，先帮你把这个基础逻辑讲清楚……
```

### STEP 3：Claire风格重写 + 生成四件套

**Claire风格特征：**
- 沉稳、有深度、接地气、不装逼
- 财富管理专业人士应有的调性
- 像朋友聊天，不打官腔
- 有思考深度但不教条
- **结论前置**（重要）：短句section（工具说明类、操作指引类）原文的结构是"先抛结论+再跟操作"，节奏快、信息密度高。改写时不要把这种结构改成"标题→说明"或"结论在后面"的写法。

**Claire风格：结论前置结构规范（2026-06-15 新增）**

原文短句section的结构特征：
- 标题 = 结论/结果（"出入境记录怎么查"、"转账限额可以调"）
- 下一句 = 操作说明

**❌ 错误改写（结论后置，读起来像使用指南目录）：**
```
**出境记录怎么查**
微信搜索"移民局"小程序即可下载，不需要跑柜台。
```

**✅ 正确改写（结论前置，和原文节奏一致）：**
```
**需要出境记录？微信3秒搞定**
微信搜索"移民局"小程序，直接下载，不需要跑柜台，不需要等。
```

**规则：** 工具类/操作类短句section，改写后必须仍是结论在前、操作在后，不要把结论埋在说明后面。

**四件套内容：**
1. **标题选项（3选1）** — 吸引点击、有记忆点
2. **推荐摘要（≤120字）** — 让人一眼想读
3. **朋友圈文案（3条）** — 不同角度、可直接用
4. **文生图提示词** — 每篇文章生成配图提示词（蛮子在豆包生成）

**Claire品牌配图标准结构（5张图）：**

| 序号 | 图片位置 | 命名 | 风格定位 |
|------|---------|------|---------|
| 1 | 文章最开头（片头） | `header.jpg` | 温暖场景隐喻，情绪引导，不是数据 |
| 2 | 封面图 | `cover_v2.jpg` | 大字排版typography，编辑感留白，简约不冰冷 |
| 3 | PART 01 配图 | `part01_v2.jpg` | 手绘信息卡，数据+图标隐喻，温暖不警报 |
| 4 | PART 03 配图 | `part03_v2.jpg` | 手绘信息卡，2×2网格逻辑图 |
| 5 | 文章结尾（片尾） | `footer.jpg` | 温情收尾，呼应主题，无CTA压迫感 |

**配图提示词生成规范：**
每篇文章生成 1张封面图 + N张章节配图，通用公式：
```
Minimalist financial tech illustration, dark midnight ink background (#0D0D0D),
gold accent lines (#C9A84C), [具体场景/主体],
clean professional design, suitable for WeChat article cover,
no text, no specific numbers visible
```

**配图素材搜索规范（2026-06-15 新增）：**

当文章涉及具体产品/品牌（ZA Bank、众安银行等）时，按以下优先级搜索可用图片：

1. **品牌官方CDN** — 官网域名下的SVG/PNG（如 cdn.zaticdn.com、alicdn.zaticdn.com）
2. **来源文章自带配图** — 原推文里的图片直链（通过 web_extract 提取）
3. **第三方权威转载** — 知乎/什么值得买/数字游民等平台的配图（验证URL可访问后使用）
4. **AI生成** — 蛮子在豆包/即梦生成

**已知可用的 ZA Bank 图片资源（2026-06-15 验证）：**
- 开户攻略封面：`https://static.shuziyoumin.vip/img/Poster-ZABank-full.png`（100KB，开户全步骤图）
- 官方Logo：`https://cdn.zaticdn.com/if/ipage/prd/project/zati-header/assets/image/logo-40.svg`
- 品牌图：`https://www.kdkh.com/wp-content/uploads/2024/09/ZA-Bank-logo.png`（40KB）
- 官方英文Logo：`https://alicdn.zaticdn.com/zaip/zaip-toolweb-file-service/upload/2k1ABfF7Dp9xKv9mszXPJk-i18n.svg`

**搜索策略：**
- 知乎/小红书/什么值得买等平台的APP实操截图无法提取独立URL（嵌入平台内）
- 直接访问 Google Play / App Store 页面截图超时，不可靠
- 优先选择「第三方完整攻略文章」里的配图（常有步骤全图）

验证图片可用性：
```python
import urllib.request
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as resp:
    ct = resp.headers.get('Content-Type', '')
    size = resp.headers.get('Content-Length', '?')
    print(f"{ct} | {size} bytes")
```

**双语气泡卡制作流程（2026-06-06 已验证）：**
引言卡片需出英文原句 + 中文翻译两个版本，Midnight Ink 黑金风格：
1. 用 `write_file` 将 HTML写入 `/tmp/<slug>/index-en.html`（英文版）和 `/tmp/<slug>/index-zh.html`（中文版）
2. 用 `terminal` + Playwright 对每个 HTML 截图：`page.$('#card-id'); el.screenshot(...)`
3. 英文版先出，确认排版OK后再复制生成中文版（结构完全一致，只改文字）
4. 发送顺序：EN版 → 确认 → ZH版 → 发飞书给蛮子

**配图工具规则（2026-06-05 确认，已更新2026-06-06）：**
- **fal.ai / image_generate 已禁用**（不论任何情况，不再调用）
- **guizang-card-skill HTML + Playwright 截图 = 唯一路径**
- 蛮子在豆包/即梦生成后发给我，我负责上传推送
- 中文金句卡片底部品牌栏格式：
  ```
  公众号：不躺平的钱          Claire CHEN
  ```
  用 HTML + Playwright 渲染时，在 `.content` 下加 `.brand-strip` div（高度96px，金色上边框，账号左/名字右）。

**⚠️ Playwright 渲染关键坑（2026-06-12 验证）：**

1. **不要用 `bash -e` + node inline** —— bash 把 `#cover-21x9` 当注释解析，导致语法错误。必须写到 `.js` 文件再运行。

2. **字体方块问题**：Playwright 沙盒无法访问 Google Fonts CDN。修复方法：
   - 删除 HTML 中的 `<link>` Google Fonts 引用
   - CSS 字体栈改用系统字体 fallback（Source Han Serif SC / Noto Serif CJK SC / Songti SC / PingFang SC / Microsoft YaHei）

3. **Midnight Ink 背景三层**：grain + paper-wash 必须同时存在。`frame-img` 是配图容器，无配图时只靠 grain + paper-wash 足够。

### STEP 3b：文章含金句时，生成配套金句卡片（2026-06-06 新增）

**判断标准：** 文章有≥3句值得单独成卡的引用句时，自动触发，无需用户要求
**卡片数量：** 1张/句，最多不超过5张
**风格：** Midnight Ink 黑金风格（理财/财富类内容专用）
**工具：** guizang-card-skill 的「文章金句卡片模式」

**工作流：**
1. 写文章时标注每句金句的"出现位置"（章节）
2. 写完文章+四件套后，**主动生成金句卡片**并随文章一起发飞书确认
3. 蛮子确认后，配图和文章一起手动插入草稿箱

**⚠️ 不要等用户要求。** 有金句的文章，金句卡片是标准输出的一部分，用户说"写得好多了"意味着内容方向已确认，此时应主动生成卡片附上。缺少卡片是输出不完整，不是用户没要求。

---

### STEP 4：监察官核查（强制步骤，不可跳过）

**⚠️ 警告：这是本次对话最重要的教训之一（2026-06-15 新增）。**

**问题：** 本技能在2026-06-15之前，监察官核查被当成可选项——"发飞书前跑一下脚本"，结果蛮子主动问"你走审查官流程没有"，说明核查被跳过了。这是内容质量的硬门槛，**不能凭感觉跳过**。

**正确做法：STEP 3（Claire重写+四件套）完成后、STEP 6（飞书确认）之前，必须先完整运行STEP 4核查，通过后才能发飞书。顺序不能颠倒。**

**禁止：** 写完文章直接发飞书 → 蛮子问"核查了吗" → 临时补做。

---

**强制步骤顺序（写死）：**
```
STEP 3 完成 → STEP 4 监察官核查 → 通过 → STEP 6 飞书确认蛮子
                                              ↓
                                     蛮子确认OK
                                              ↓
                                     推送草稿箱 + 存Notion
```

---

**运行方式：**
```bash
python3 ~/.hermes/skills/wechat-article-rewriting-clairestyle/scripts/article_verifier.py --file /path/to/article.md
```

**核查维度：**

| 维度 | 说明 |
|------|------|
| `disclaimer_required` | 预期回报类陈述是否附有"非保证/可能为零"风险声明 |
| `policy_risk` | 政策相关陈述（外汇额度、签注政策）是否注明"以官方最新规定为准" |
| `knowledge` | 关键事实是否与Notion知识库一致 |
| `accuracy_check` | 数字、排名、公司名称是否准确 |
| `search_verification` | 高风险政策点自动触发百度搜索，标注搜索结果 |

**Notion知识库路径：**
- 页面ID：`37fcd9aa-41cc-8163-8470-ed12e60edaac`
- 数据库：`34acd9aa-41cc-818f-aae0-c6ce9e77036f`（公众号内容库，类型=知识库）
- 链接：https://app.notion.so/37fcd9aa41cc81638470ed12e60edaac

**核查未通过的处理：**
1. 脚本输出会标注具体问题和对应原文位置
2. 逐条修复（参考脚本输出的 guidance）
3. 修复后重新运行脚本验证
4. 全部通过后才能进入 STEP 5（飞书确认）

**高风险声明清单（必须附带免责声明）：**
- 预期回报5%~7% → 必须加"非保证，可能为零"
- 外汇额度5万美元 → 必须加"以国家外汇管理局最新规定为准"
- L签注政策 → 必须加"各口岸政策不同，以边检最新要求为准"
- 保险公司评级 → 必须加"评级可能随财务状况调整"

### STEP 5：存入本地文件备份

文件：
- `{标题}_原文.md` — 抓取的原文
- `{标题}_CLAIR版.md` — Claire风格重写版（含四件套）

**配图路径存放：** `~/.openclaw/workspace-customer-marketing/gongzhonghaoneirong/{系列}/{标题}/配图/`

### STEP 6：飞书确认 → 推送草稿箱

**⚠️ 草稿推送流程（2026-06-02确认）：必须先飞书确认，再推草稿箱**

蛮子的工作流有两步：
1. **第一步**：内容先发飞书给蛮子确认（`target: feishu:ou_72dbf7598ab4270ed7f5180bf41fd689`）
2. **第二步**：蛮子确认OK后，再推送草稿箱

**依赖技能 - urllib 推送草稿（避免 requests 乱码）：**

```python
import urllib.request, json

APPID = 'wx37f93a23f90770b4'
APPSECRET = 'c5fc89db461f4de7d55b65091979ce66'
r = urllib.request.urlopen('https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=' + APPID + '&secret=' + APPSECRET)
TOKEN = json.loads(r.read())['access_token']

article = {
    'title': '文章标题',
    'author': '环球经纪人Claire',
    'digest': '摘要',
    'content': '<p>正文HTML</p>',
    'thumb_media_id': '<封面图media_id>',
    'need_open_comment': 1,
    'only_fans_can_comment': 0
}

payload = json.dumps({'articles': [article]}, ensure_ascii=False).encode('utf-8')
req = urllib.request.Request(
    'https://api.weixin.qq.com/cgi-bin/draft/add?access_token=' + TOKEN,
    data=payload,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
r2 = urllib.request.urlopen(req)
result = json.loads(r2.read())
print(result)
```

**关键点：**
- `ensure_ascii=False` → 保持UTF-8中文不转义
- `.encode('utf-8')` → 直接发送UTF-8字节
- `urllib.request.Request` → 直接控制请求体编码

**获取 thumb_media_id（必须用 add_material，不能用 media/upload）：**
```bash
curl -s -F "media=@/tmp/cover.jpg" \
  "https://api.weixin.qq.com/cgi-bin/material/add_material?access_token=${TOKEN}&type=thumb"
# 返回 media_id 格式：XDSxRVK2ZHBjglHZA5gSc...（固定长度，非 x 开头）
```

---

## 数据保留检查清单

重写完成后，自查以下数据是否已保留：

- [ ] 机构名称 + 具体目标价/评级
- [ ] 时间节点（如"2025年10月"、"过去一年"）
- [ ] 百分比数据（增长率、收益率等）
- [ ] 排名数据（"连续12年第一"）
- [ ] 金额数据（55.16亿美元、120港元等）
- [ ] 数据来源标注（香港保监局、高盛、瑞银等）

---

## 已知Bug与修复记录

### Bug：草稿内容乱码（Unicode 转义序列）

问题：推送到草稿箱的文章，正文显示为 `\u53cb\u90a6...` 而不是正常中文

根本原因：requests.post(url, json={'articles': [...]}) 时，中文被转为 Unicode 转义序列

**修复方案：** 改用 urllib.request.Request + json.dumps(ensure_ascii=False).encode('utf-8')（见 STEP 6 代码）

### Bug：IP 不在白名单（40164/40001）

诊断：先查服务器 IP `curl -s ifconfig.me`，确认是否已加入微信公众平台 IP白名单

当前服务器 IP：111.229.192.217

### Bug：草稿 thumb_media_id 无效（40007）

根本原因：thumb_media_id 需要**永久素材**（通过 add_material 接口上传）的 media_id，不能用 media/upload 的临时 media_id

正确流程：用 curl 上传图片到 add_material 接口获取永久素材 media_id

**临时解决方案（无封面图时）：**
推草稿前先调用 `draft/batchget` 取任意已有草稿的 `thumb_media_id`，填入新草稿的 `thumb_media_id` 字段（微信接受不同草稿共用同一永久素材 media_id）。配图确认后再更新草稿封面。

```python
import urllib.request, json
APPID = 'wx37f93a23f90770b4'
APPSECRET = 'c5fc89db461f4de7d55b65091979ce66'
r = urllib.request.urlopen('https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=' + APPID + '&secret=' + APPSECRET)
TOKEN = json.loads(r.read())['access_token']

# 借用已有草稿的 thumb_media_id
list_payload = json.dumps({"offset": 0, "count": 1}).encode('utf-8')
req = urllib.request.Request(f'https://api.weixin.qq.com/cgi-bin/draft/batchget?access_token={TOKEN}',
    data=list_payload, headers={'Content-Type': 'application/json; charset=utf-8'})
drafts = json.loads(urllib.request.urlopen(req).read())
MEDIA_ID = drafts["item"][0]["content"]["news_item"][0]["thumb_media_id"]
```

### 已知限制：vision_analyze 间歇性 404（已替代）

**MiniMax VLM 为主要读图方式。** 完整调用代码见 `references/minimax-vlm-image-reading.md`。

**使用示例：**
```python
import urllib.request, json, base64

with open("/path/to/image.jpg", "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode()

payload = {"prompt": "你的问题", "image_url": f"data:image/jpeg;base64,{img_b64}"}
data = json.dumps(payload).encode()
req = urllib.request.Request(
    "https://api.minimaxi.com/v1/coding_plan/vlm",
    data=data,
    headers={"Authorization": "Bearer <API_KEY>", "Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(req, timeout=60) as resp:
    result = json.loads(resp.read())
print(result["content"])
```

---

## 知识管理规范（蛮子工作流，2026-06-03确立）

### 信息三层分类

| 信息类型 | 存储位置 | 例子 |
|---------|---------|-----|
| TO DO、进行中的任务、做一半的session | `~/.hermes/task.md` | 今日任务清单、文章写到一半 |
| 配置/凭证/API/数据库ID | `~/.hermes/secret&API.md` | Notion Token、微信公众号凭证 |
| 核心事实、用户偏好、长期规则 | memory | 蛮子风格偏好、发布规则 |

**规则：找不到API/凭证 → 先搜 `~/.hermes/secret&API.md`，搜不到再问蛮子。**

---

## 使用示例

**用户输入：** `https://mp.weixin.qq.com/s/xxxxx`

**AI 自动执行：**
1. 抓取文章
2. 拆解+仿写（保留所有数据及来源）
3. Claire风格重写+四件套
4. 存入本地文件备份
5. 发飞书给蛮子确认
6. 蛮子确认后，用 urllib 推送到公众号草稿

---

## 场景：更新已有草稿的数据（不换结构）

**触发条件：** 用户发送新链接 + 说"调整草稿/更新产品数据"，且说明"保留原有文章结构不变，只是改掉里面的数据"

**识别信号：**
- "调整微信公众号后台的文章草稿"
- "更新产品数据"
- "保留原有的文章结构不变，只是改掉里面的数据"
- "数据参考微信链接里这篇文章"

**工作流：**

1. **抓取参考文章的数据**（用 web_extract 或 wechat_to_md.py）
2. **从后台找已有草稿**（用 draft/batchget 找到 media_id）
3. **保留原文结构，只替换数据字段**（所有数字、百分比、金额）
4. **生成新四件套**（标题/摘要/朋友圈文案随新数据更新）
5. **发飞书确认** → 蛮子确认后推送更新

**关键原则：** 不要重新写全文、不要改结构、不要改变切入角度。只替换数据（数字+来源+逻辑描述中的具体金额）。

**数据替换检查清单：**
- [ ] 总保费 / 保单基本金额
- [ ] 自付比例 / 自付金额
- [ ] 贷款比例 / 贷款金额
- [ ] 预期退保价值
- [ ] 贷款本息
- [ ] 净收益
- [ ] 年化回报率
- [ ] 任何百分比/金额/时间数据
