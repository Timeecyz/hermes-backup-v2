---
name: hermes-backup
description: Hermes backup-to-GitHub workflow — backup script management, GitHub push protection recovery, and full-skills backup strategy. Use when (1) managing or updating hermes_backup.sh, (2) troubleshooting a GitHub push failure due to secret scanning, (3) running manual backups, or (4) modifying the backup scope.
version: 1.0.0
author: Hermes Agent
platforms: [linux]
metadata:
  hermes:
    tags: [backup, github, devops, hermes-ops]
    related_skills: [git]
---

# Hermes Backup

## Overview

Backup of Hermes config, memories, and skills runs daily at 03:00 via cron job `hermes-backup-to-github` and pushes to `Timeecyz/hermes-backup`.

**Backup script:** `~/.hermes/cron/scripts/hermes_backup.sh`
**Backup repo:** `/tmp/hermes-backup-repo` (cloned from `Timeecyz/hermes-backup`)
**Backup token:** stored in script itself (HTTPS git auth)

## Backup Scope

The backup script archives selected Hermes directories into a timestamped `.tar.gz` and stores it in the backup repo. Archives are kept for 5 days.

**Script scope (tar.gz based):**
```
MEMORY.md        — root memory
SOUL.md          — core values
AGENTS.md        — agent definitions
memories/       — USER.md + MEMORY.md (long-term memory)
config.yaml      — Hermes config
cron/jobs.json  — cron job definitions
skills/          — FULL skills directory (all skills, not hand-picked)
```

**To change backup scope:** Edit the `tar` section in `hermes_backup.sh`. When adding a new skills glob, prefer `skills/` (full directory) over individual `skills/skill-name/` globs.

## Full-Directory Backup (Preferred over tar.gz)

When doing a manual full backup of all `.hermes/` contents, dump into the `github-hermes-backup/` subdirectory of the repo (not the repo root). This makes restores cleaner.

**Exclusions** (large/runtime directories to skip during tar):
```
--exclude='node_modules'   --exclude='.git' --exclude='venv'
--exclude='cache'          --exclude='logs'         --exclude='audio_cache'
--exclude='image_cache'    --exclude='sessions'     --exclude='sandboxes'
--exclude='lsp'            --exclude='providers'   --exclude='profiles'
--exclude='agents'         --exclude='bin'          --exclude='hooks'
--exclude='scripts'        --exclude='memory'       --exclude='plugins'
--exclude='qifan_env'      --exclude='pairing'
```

**Full-directory backup workflow:**
```bash
# 1. Clone (if not already)
git clone https://github.com/Timeecyz/hermes-backup.git /tmp/hermes-backup-repo

# 2. Copy .hermes content into the repo subdirectory
rm -rf /tmp/hermes-backup-repo/github-hermes-backup
cp -a ~/.hermes /tmp/hermes-backup-repo/github-hermes-backup

# 3. Enter repo, permanently exclude large runtime files
cd /tmp/hermes-backup-repo

# Create/update .gitignore to permanently exclude state.db (200MB, exceeds 100MB GitHub limit)
cat > github-hermes-backup/.gitignore << 'EOF'
state.db
state.db-shm
state.db-wal
EOF

# 4. Remove large files from staging (if already tracked)
git rm --cached github-hermes-backup/state.db github-hermes-backup/state.db-shm github-hermes-backup/state.db-wal 2>/dev/null

# 5. Sanitize ALL sensitive tokens in .env, cron output, skill files, etc.
# Notion tokens
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" \) \
  -exec sed -i 's/ntn_[A-Za-z0-9_-]*/[NOTION_TOKEN_REDACTED]/g' {} \;
# Custom API keys (sk- prefix)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/sk-[A-Za-z0-9_-]*/[CUSTOM_API_KEY_REDACTED]/g' {} \;
# GitHub PATs (ghp_ prefix)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/ghp_[A-Za-z0-9_-]*/[GITHUB_PAT_REDACTED]/g' {} \;
# Tavily keys (tvly- prefix)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/tvly-[A-Za-z0-9_-]*/[TAVILY_API_KEY_REDACTED]/g' {} \;

# 6. Stage, amend (rewrite the previous commit to keep history clean), push
git add github-hermes-backup/
git commit --amend -m "Full hermes backup $(date '+%Y-%m-%d %H:%M') (secrets redacted, state.db excluded)"
GIT_TERMINAL_PROMPT=0 git push origin master
```

**Typical size after exclusions:** ~150-200MB compressed, ~300-400MB in repo, ~4000-5000 files.

**On repo sync before push:** If `git pull` times out (network issues), skip it and push anyway. Your commit is saved locally. Push is only rejected if remote has commits you don't have (non-fast-forward). For full-directory dumps the local state is authoritative.
```

## GitHub Push Protection — Recovery Workflow

GitHub scans commits for secrets. If a token/repo key appears in any committed file, push is rejected:

```
remote: - Push cannot contain secrets
remote:   — Notion API Token — path: github-hermes-backup/.env:422
remote:   — GH Personal Access Token — path: github-hermes-backup/secret&API.md:56
```

**Common sources of leaked tokens — check ALL of these:**
1. `.env` — NOTION_API_KEY, CUSTOM_API_KEY (sk-*), MINIMAX_CODING_API_KEY (sk-*), TAVILY_API_KEY (tvly-*), LIGHTCLAW_API_KEY, WEIXIN_TOKEN
2. `cron/output/*.md` — tokens that appeared in cron job prompts
3. `skills/*/references/*.md` — tokens hardcoded in documentation
4. `memories/MEMORY.md` — accidentally pasted tokens
5. `secret&API.md` — credentials file (should not be in backup repo)
6. `skills/.curator_backups/*.json` — old backup snapshots containing tokens in job prompts
7. Any file with `ntn_`, `ghp_`, `sk-`, `tvly-` prefix values

**Recovery steps:**
```bash
cd /tmp/hermes-backup-repo

# 1. Reset the last commit (keep changes staged)
git reset --soft HEAD~1

# 2. Sanitize ALL sensitive files — replace real tokens with [REDACTED]
# Notion tokens (ntn_...)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/ntn_[A-Za-z0-9_-]*/[NOTION_TOKEN_REDACTED]/g' {} \;
# GitHub PATs (ghp_...)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/ghp_[A-Za-z0-9_-]*/[GITHUB_PAT_REDACTED]/g' {} \;
# Custom API keys (sk-...)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/sk-[A-Za-z0-9_-]*/[CUSTOM_API_KEY_REDACTED]/g' {} \;
# Tavily keys (tvly-...)
find github-hermes-backup -type f \( -name "*.md" -o -name "*.json" -o -name ".env" \) \
  -exec sed -i 's/tvly-[A-Za-z0-9_-]*/[TAVILY_API_KEY_REDACTED]/g' {} \;

# 3. Permanently exclude state.db (200MB — GitHub hard limit is 100MB)
echo "state.db"      > github-hermes-backup/.gitignore
echo "state.db-shm" >> github-hermes-backup/.gitignore
echo "state.db-wal" >> github-hermes-backup/.gitignore
git rm --cached github-hermes-backup/state.db github-hermes-backup/state.db-shm github-hermes-backup/state.db-wal 2>/dev/null

# 4. Re-commit and push
git add -A
git commit --amend -m "Full hermes backup $(date '+%Y-%m-%d %H:%M') (all secrets redacted)"
GIT_TERMINAL_PROMPT=0 git push origin master
```

**Prevention:** Never write raw tokens into any file under `~/.hermes/` that gets backed up. Store tokens only in:
- The backup script (which is not committed to the backup repo)
- `~/.hermes/.env` — but .env itself must be REDACTED before every backup commit (the real file stays on disk, only a redacted version goes to GitHub)

### Curated Staging (Preferred over Full-Directory Copy)

The safest approach is **explicit file curation**, NOT copying the entire `~/.hermes/` directory and trying to sanitize it afterward. Sanitization is never complete — GitHub catches things you miss.

**Step-by-step:**
1. `git init` a fresh repo (or reset an existing one)
2. `git add` only the specific files/dirs you want — no wildcards that pull in everything
3. Before adding, check each file for secret patterns: `grep -rl "ntn_\|ghp_\|sk-\|tvly_" <files>`
4. Push — if GitHub rejects, you know exactly which file(s) caused it

**Files safe to stage (no secrets):**
- `AGENTS.md`, `SOUL.md`, `MEMORY.md`, `task.md`, `config.yaml`
- `memories/`, `profiles/`, `scripts/`, `plugins/`, `cron/jobs.json`
- `skills/*/SKILL.md` — explicitly stage only SKILL.md, not the entire skills directory
- `.gitignore`

**Files to NEVER stage:**
- `.env` (contains real tokens)
- `secret&API.md`
- `cron/output/` (job prompt outputs contain tokens)
- `skills/.archive/`, `skills/.curator_backups/` (contain old snapshots with tokens)
- `state.db*`, `kanban.db*` (runtime DBs, huge size)
- `sessions/`, `cache/`, `logs/`, `node_modules/`, `venv/`

**Embedded git repos in `skills/` must be excluded.** If `skills/guizang-ppt-skill` or any other skill is itself a git repo (has its own `.git/`), `git add skills/` will recursively add it as a submodule reference, which causes warnings and complications. Use `find skills -maxdepth 2 -name 'SKILL.md' ! -path 'skills/.archive/*' ! -path 'skills/.curator_backups/*' -exec git add {} \;` instead to add only the skill definition files.

**GitHub Push Protection works at commit time**, not just push time. If a secret is in any file that gets staged, GitHub blocks the push even if that file was never pushed before. The block happens on the first push that contains the secret.

## Key Lessons from Production Recovery

**The `.env` file is the #1 source of leaks.** It is NOT enough to sanitize only the files GitHub reports — scan the ENTIRE repo tree with the patterns below before every push. In one session, GitHub flagged 5 separate files containing the same Notion token: `.env`, `cron/output/*.md`, `secret&API.md`, `skills/.curator_backups/*.json`, and `skills/*/references/*.md`. The same token appeared in all of them.

**state.db must be excluded AND gitignored on every run.** It is 200MB and silently re-added every time you copy the `.hermes` directory into the backup repo. The fix is two-step: (1) `git rm --cached` to un-stage it, and (2) add it to `.gitignore` so it never re-enters staging on the next backup.

**Push timeout ≠ push failure.** If `git push` times out mid-upload but your local commit is already saved, re-running `git push` will complete the upload. Do NOT `git reset` or amend after a timeout unless you see an actual non-fast-forward rejection.

**Full-directory backup is authoritative.** The local `/tmp/hermes-backup-repo` is the source of truth. If remote has diverged (e.g. a previous timeout left it behind), `git push --force` is safe for this repo since it only backs up, it doesn't collaborate.

## Related Files

| File | Purpose |
|------|---------|
| `~/.hermes/cron/scripts/hermes_backup.sh` | The backup script |
| `/tmp/hermes-backup-repo/` | Local clone of backup repo |
| `Timeecyz/hermes-backup` | GitHub backup repository |
| `Timeecyz/-openclaw-workspace` | Separate 33MB repo for OpenClaw skills/subagents |

## Pitfalls

- **Backup repo not in sync:** `git pull` before every manual backup, otherwise `git push` fails with non-fast-forward
- **Token in committed file:** GitHub Push Protection blocks the push; use the recovery workflow above. Tokens leak through multiple channels: `.env` (most common), `cron/output/*.md` job prompts, `skills/` references, and `skills/.curator_backups/` JSON snapshots. Always run the full sanitization sweep, not just the specific file GitHub reports.
- **Large repo causing timeout:** If `du -sh /tmp/hermes-backup-repo` exceeds 500MB, the backup script will timeout (120s cron limit). Run `git gc --prune=now --aggressive` in the backup repo to compact history before next run. Archive files older than 5 days should also be removed.
- **Large files committed to history:** Run `git rev-list --all --objects | grep $(git rev-list --all --objects | awk '{print $2}' | sort -u | while read hash; do git cat-file --type-and-size $hash 2>/dev/null | tail -c 1; done)` or use GitHub web UI to find large files in history and BFG Repo-Cleaner to remove them from history.
- **`.env` contains real tokens — must sanitize before every commit:** The `.env` file is part of the backup scope. It contains NOTION_API_KEY, CUSTOM_API_KEY, TAVILY_API_KEY, LIGHTCLAW_API_KEY, WEIXIN_TOKEN and more. GitHub scans ALL files, including `.env`. Run `find ... -name ".env" -exec sed -i ...` as part of every commit workflow.
- **state.db (200MB) silently re-added on each backup:** Even after `git rm --cached`, the next full-directory copy puts it back in staging. Fix: create a permanent `.gitignore` entry in the backup directory AND run `git rm --cached` each time before commit.
- **Partial skills backup:** Only commits files staged with `git add`. If new skills dir is empty or the tar is incomplete, they silently don't get backed up. Always run `git ls-files | xargs du -ch | tail -3` to verify total staged size before committing.
- **Verify before you commit:** Always run `git ls-files | xargs du -ch | tail -3` (or `du -sh $(git ls-files)`) to check total staged size. A staged size under 10MB is safe; 100MB+ risks timeouts; 2GB+ will fail (GitHub file limit is 100MB). This is especially important after `git add .` or wildcard adds.
- **Backup script token expires:** Token is hardcoded in `hermes_backup.sh`. If push fails, check token validity at https://github.com/settings/tokens. Better practice: read token from environment variable `${GITHUB_TOKEN}` so the script itself contains no secret and can be safely committed.
- **Scripts with embedded tokens break GitHub Push Protection:** Scripts staged in the backup (`scripts/notion_diary.py`, `scripts/github_backup.py`, `scripts/add_priority.py`, `scripts/hermes_backup.sh`) must read tokens from `os.environ` or `${ENV_VAR}`, never hardcode them. When GitHub scans the commit and finds `ghp_` or `ntn_` in any staged file — including scripts — it blocks the push. Fix: replace `TOKEN = "ghp_..."` with `import os; TOKEN = os.environ.get("GITHUB_TOKEN", "")`.
- **Large file >100MB push rejection:** GitHub has a hard 100MB single-file limit. When a large video/mp4 exceeds this:
  1. `git reset --hard <prev-commit>` to un-stage the oversized file (the commit stays in local ref but isn't pushed)
  2. Split into 40MB parts: `split -b 40m video.mp4 video_part_`
  3. Copy parts to backup repo and commit+push separately
  4. Or push to a separate cloud storage (Baidu Netdisk, Google Drive) and store the link instead
  5. Do NOT wait for Git LFS — it requires repo admin enabling and a separate install on the client
- **Push times out after 180-300s for large repos (~4600 files, 1.6M lines):** The commit itself is saved locally; re-running `git push` completes the upload. Do NOT amend or reset on timeout — check `git status` first. If it says "Your branch is ahead of 'origin/master' by 1 commit", just re-push without amending.
- **GitHub Push Protection scans ALL files including .env, .json, .md in every subdirectory.** A single Notion token can appear in 5+ files simultaneously (`.env`, `cron/output/*.md`, `secret&API.md`, `skills/.curator_backups/*.json`, `skills/*/references/*.md`). Running sanitization only on the files GitHub reports is insufficient — always run a full-tree sweep for each token pattern.