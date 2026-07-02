# 晨报悬案回顾 — 参考文档

> 定时任务自动扫描昨日对话，识别悬案、写入 Notion Quick Notes、输出晨报摘要。

## 任务触发

- **Cron 时间**：工作日 06:30
- **任务名**：晨报悬案回顾
- **执行方式**：session_search 查询 state.db（注意：不要用 search API 在 integration 下查，返回 0 结果）

## 数据库信息

| 字段 | 值 |
|------|-----|
| Notion API Key | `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` |
| Quick Notes DB ID | `318cd9aa-41cc-80a2-a014-f82b2e49a671` |
| DB 类型 | Database (不是 Page) |

## 页面标题格式

```
【悬案】YYYY.MM.DD 待跟进事项
```

## Tags

```json
["悬案回顾", "Reminder"]
```

## 执行流程

### Step 1：搜索昨日对话

使用 `session_search` 工具：
- `sort=newest` 获取最新会话
- 关键词：`未完成 待办 之后再说 回头再聊 记一下 存一下 帮我`
- 同时查昨天（session_search 默认）和前天（备用）

### Step 2：识别悬案类型

从用户消息中提取，分三类：

| 类型 | 信号词 | 说明 |
|------|--------|------|
| 待确认/回复 | "确认""选A/B/C""回复" | 蛮子需做判断 |
| 待提供信息 | "帮我""提供""告诉我" | 蛮子需提供数字/链接 |
| 待执行 | "我来做""我说要做的" | 我承诺但未交付 |

### Step 3：写入 Notion

1. **创建 Notion Page**（parent = database_id）
2. **页面属性**：
   - `title`：标题 `【悬案】YYYY.MM.DD 待跟进事项`
   - Tags multi-select: `["悬案回顾", "Reminder"]`
3. **页面内容 blocks**：
   - `heading_2` + `heading_3` 分层
   - `bulleted_list_item` + `paragraph` 描述
   - 按状态分组（🔴需蛮子回复 / 🟡需蛮子信息 / 🟡待执行 / ⚪暂存 / ✅已完成）

### Step 4：输出晨报摘要

格式：
```
🌅 蛮子，早上好！
昨天我们聊到一半的事，帮你整理好了：

📌 待跟进（N条）
1. [事项] — [状态/来源]
...

💡 有几件可以今天处理？
```

## Notion API 调用注意

**创建 Page 到 Database**：
```python
payload = {
    "parent": {"database_id": DB_ID},
    "properties": {"title": {"title": [{"text": {"content": page_title}}]}},
    "children": blocks
}
urllib.request.Request("https://api.notion.com/v1/pages", data=json.dumps(payload).encode(), ...)
```

**Python 语法注意**：execute_code 中的 list 变量定义要避免多行 dict 嵌套导致的语法错误。用单独变量定义每个 block，再汇总到 list 更稳定。

## 已知悬案来源

以下是从历史对话中积累的持续悬案（可作为上下文参考）：

- 130亿境外补税文章（6月10日）→ 选标题C，确认后推草稿箱
- 趁早/松生文章（6月10日晚）→ 方向 A/B/C 未选
- 汇丰报告文章（6月11日）→ 爆款标题3选1未确认
- 高考后教育金规划（6月9日延续）→ 需提供大学费用目标+退休年龄
- 高考封面图（6月10日）→ guizang-card-skill 生成正文配图，对话中断未完成
- 重疾险讲解香港vs内地（2W2H框架）— 6月5日挂起
- 公众号引导关注文字最终版 — 6月5日未确认
- 昊总端午节PPT GitHub上传中断 — 6月5日
- 飞书DM推送失败（open_id cross app错误）— 6月6日
- gstack安装待决策 — 6月6日
- Hermes升级 Kevin三篇消化中 — 6月6日

## 更新日志

- **2026-06-12**：新增本参考文档。已知悬案清单来源确认（6月11日晨报内容）。