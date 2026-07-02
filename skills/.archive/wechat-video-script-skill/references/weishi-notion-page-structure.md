# 魏女士视频脚本 Notion 页面结构

**页面ID：** `389cd9aa41cc8130bbdedc835fd9ace7`
**数据库ID（视频脚本库）：** `35ccd9aa-41cc-80f2-b550e111aeceb6bd`

---

## 页面字段（properties）

| 字段 | API key | 类型 | 值 |
|------|---------|------|-----|
| 名称 | `名称` | title | "魏女士视频脚本 \| 第3集 \| 晚年现金流" |
| 状态 | `状态` | select | "已完成" |
| 发布日期 | `发布日期` | date | null（未发布） |
| 负责人 | `负责人` | rich_text | "Claire" |
| 类型 | `类型` | select | "视频脚本" |
| 标签 | `标签` | multi_select | [] |
| 配图 | `配图` | files | [] |
| 网址 | `网址` | url | null |

---

## 页面子页面块（block children）

```
## 📋 基本信息
- 主角：魏女士，54岁
- 投入：每年10万 × 5年 = 50万（美元）
- 提取：72岁起每年7.5万美金...
- 情绪切入点：...

## 📺 最终脚本
[完整脚本正文]

## 💬 金句清单
- 金句1
- 金句2

## 🎬 出场方式
方案B：黑场字幕先出3-4秒...

## 🔢 数字核对
[核对清单]

## 🔄 调试过程
[调试历史]
```

---

## 五件套字段（需要新加到数据库）

建议在视频脚本库里新增字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| 标题 | title | 爆款标题3选1 |
| 简介 | rich_text | 100字摘要 |
| 标签 | multi_select | 发布标签 |
| 评论引流词 | rich_text | 置顶评论用 |
| 朋友圈引流词 | rich_text | 朋友圈转发用 |

---

## 已验证的 Notion API 调用

**读取页面：**
```
GET https://api.notion.com/v1/pages/{page_id}
Header: Authorization: Bearer {NOTION_API_KEY}
```

**读取block children：**
```
GET https://api.notion.com/v1/blocks/{page_id}/children?page_size=100
```

**写入block（追加）：**
```
PATCH https://api.notion.com/v1/blocks/{page_id}/children
{
  "children": [
    {
      "type": "heading_2",
      "heading_2": {
        "rich_text": [{"type": "text", "text": {"content": "## 💬 五件套"}}]
      }
    },
    {
      "type": "bulleted_list_item",
      "bulleted_list_item": {
        "rich_text": [{"type": "text", "text": {"content": "标题：..."}}]
      }
    }
    ...
  ]
}
```

**Notion API Key（已验证可用）：**
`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`

**环境变量读取方式（已失效）：**
execute_code 的 sandbox 不继承 shell 环境变量。需要硬编码 token，或在调用前用 `os.environ.setdefault` 或直接写字符串。

---

## 五件套生成标准

蛮子每次视频脚本交付，必须同步产出：
1. **标题**：3选1（情绪共鸣型/问题导向型/反差警示型）
2. **简介**：~100字，说清楚核心观点
3. **标签**：5-8个，相关话题标签
4. **评论引流词**：置顶用，一句话让人想评论
5. **朋友圈引流词**：~80字+hashtag，引发共鸣或好奇

**注意**：这些字段目前需要手动填入Notion页面（五件套新字段尚未添加到数据库schema）
