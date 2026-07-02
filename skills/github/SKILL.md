---
name: github
description: "Interact with GitHub using the `gh` CLI. Use `gh issue`, `gh pr`, `gh run`, and `gh api` for issues, PRs, CI runs, and advanced queries."
---

# GitHub 全技能 Umbrella

本 umbrella 整合所有 GitHub 相关技能，按场景选择对应子技能：

---

## 🗂️ 子技能速查

### `github-auth` — GitHub 认证设置
**触发**：首次使用 GitHub、认证失败、`gh auth status` 报错
**内容**：HTTPS Token / SSH Key 两种认证方式 + 检测流程 + 故障排查
**关键脚本**：`scripts/gh-env.sh` — 自动检测可用认证方式

### `github-pr-workflow` — PR 生命周期
**触发**："创建 PR"、"推送分支"、"合并代码"、"修复 CI"
**内容**：分支创建 → 提交规范 → PR 创建 → CI 监控 → 自动修复 → 合并
**参考**：`references/ci-troubleshooting.md`、`references/conventional-commits.md`

### `github-code-review` — Code Review
**触发**："review PR"、"review 代码"、"检查代码"
**内容**：本地 diff 审查 / GitHub PR 审查 / 审查清单 / 完整工作流
**参考**：`references/review-output-template.md`

### `github-issues` — Issue 管理
**触发**："创建 issue"、"管理 issue"、"搜索 issue"
**内容**：创建 / 标签 / 分配 / 评论 / 关闭 / 批量操作
**模板**：`templates/bug-report.md`、`templates/feature-request.md`

### `github-repo-management` — 仓库管理
**触发**："clone 仓库"、"fork"、"创建仓库"、"设置保护规则"、"发布 release"
**内容**：创建 / clone / fork / 同步 / 设置 / 保护规则 / secrets / releases
**参考**：`references/github-api-cheatsheet.md`、`references/token-acquisition.md`

### `codebase-inspection` — 代码库分析
**触发**："代码行数"、"语言统计"、"代码库大小"
**内容**：pygount 使用 + 排除目录 + 格式选择 + 陷阱规避

---

## 快速入口

| 场景 | 直接调用 |
|------|---------|
| 首次认证 GitHub | `skill_view(name="github-auth")` |
| 日常 PR 工作流 | `skill_view(name="github-pr-workflow")` |
| Review PR 代码 | `skill_view(name="github-code-review")` |
| 管理 Issues | `skill_view(name="github-issues")` |
| 仓库创建/配置 | `skill_view(name="github-repo-management")` |
| 代码库统计 | `skill_view(name="codebase-inspection")` |

---

## 认证检测（任何 GitHub 操作前先运行）

```bash
# 检测可用工具和认证状态
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  echo "AUTH_METHOD=gh"
elif [ -n "$GITHUB_TOKEN" ]; then
  echo "AUTH_METHOD=curl"
elif [ -f ~/.hermes/.env ] && grep -q "^GITHUB_TOKEN=" ~/.hermes/.env; then
  echo "AUTH_METHOD=curl"
elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
  echo "AUTH_METHOD=curl"
else
  echo "AUTH_METHOD=none — 需要先运行 github-auth"
fi
```

---

## 通用 gh/git 速查

### gh CLI（已认证时）
```bash
gh pr list --author @me          # 我的 PR
gh pr view 123                   # 查看 PR
gh pr checks 123                 # CI 状态
gh issue list --state open       # Open Issues
gh run list --limit 5            # 最近 CI runs
```

### git + curl（gh 不可用时）
```bash
# 提取 owner/repo
REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)

# 提取 token
GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
```

### ⚠️ git clone HTTPS 超时（防火墙拦截 443 端口）
当 `git clone` 超时但 API 可用时，用 REST API 绕过：
```bash
# Step 1: 获取文件树
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"

# Step 2: 下载任意文件（按 blob SHA）
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/{owner}/{repo}/git/blobs/{sha}" \
  | python3 -c "import sys,json,base64; print(base64.b64decode(json.load(sys.stdin)['content']).decode())"
```
