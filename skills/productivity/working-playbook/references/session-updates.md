# working-playbook 更新记录（2026-06-14）

## 本次session验证的行为模式

### 蛮子的节奏信号（已验证）
- 说"继续盘点"→当前议题完成，立即进入下一个
- 说"继续推送"→执行上一步骤，不重复确认
- 说"这个暂时不用了"→跳过当前提议，立即停
- 说"继续"→直接推进，不要问"确认吗"
- 说"你先XXX吧"→立即执行，不解释步骤
- 说"先把XXX同步存进GitHub"→立即执行，不解释步骤
- 说"你先更新到Notion吧"→直接写Notion，不问确认
- 发图片链接+说"帮我分析"→直接分析，不问"要不要"

### 蛮子的财务分析特质（本次session新确认）
- 主业连续3个月为0时会"有点慌"，这是真实的警报信号
- 她的判断是"靠业务大单补差口，甚至在吃老本"——她自己清楚
- 说"就是因为意识到这个问题，所以才要开始引起重视了"→她已有判断，我只需要给行动方案
- 需要直接说"怎么做"，不要解释"为什么"超过两句

### GitHub备份要点（本次session踩坑验证）
- 仓库在 Timeecyz 名下，不是 op7418
- 仓库名：hermes-backup-v2（新创建）
- 敏感信息（GitHub token、Notion API key）明文写入脚本 → GitHub push protection会拒绝
- 正确做法：`os.environ.get("TOKEN_NAME", "")`
- .gitignore必须排除：state.db、sessions/、cache/、node_modules、.env、credentials
- git remote URL：`https://github.com/Timeecyz/hermes-backup-v2.git`

### Notion写入要点（本次session验证）
- 写完blocks后要立即告诉她"已更新到Notion+链接"
- 页面结构：先用标题+段落建骨架，再逐块写入
- 分块写入（PATCH）比分段写入稳定

## 待完成事项
- 代持协议补签：刘建川、文鹏程、吕博、姐姐姐夫（明天）
- 保单盘点：带现金价值的储蓄型保单可提取金额
- 姐姐代持资产具体金额确认（明天）