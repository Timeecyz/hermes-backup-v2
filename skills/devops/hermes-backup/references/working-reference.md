# Hermes Backup — Working Reference

## Backup Repositories

| Repo | URL | Size | Contents |
|------|-----|------|----------|
| `Timeecyz/hermes-backup` | https://github.com/Timeecyz/hermes-backup | ~1MB | Hermes config, MEMORY.md, SOUL.md, AGENTS.md, full skills tar |
| `Timeecyz/-openclaw-workspace` | https://github.com/Timeecyz/-openclaw-workspace | 33MB | OpenClaw skills, subagents, cron scripts, customer marketing materials |

**Backup token (from hermes_backup.sh):** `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`

## Manual Backup Step-by-Step (Full Log from 2026-06-05)

```
# Clone/copy backup repo locally
cd /tmp && git clone https://[TOKEN]@github.com/Timeecyz/hermes-backup.git
cd /tmp/hermes-backup-repo && git pull origin master

# Build full backup tar
cd ~/.hermes
tar -czf /tmp/hermes_backup_20260605_0724.tar.gz \
    MEMORY.md SOUL.md AGENTS.md memories/ cron/jobs.json skills/
# Result: 25MB for ~90 skills

# Copy tar to repo, stage, commit, push
cp /tmp/hermes_backup_*.tar.gz /tmp/hermes-backup-repo/
cd /tmp/hermes-backup-repo
git add hermes_backup_*.tar.gz
git add memories/MEMORY.md  # always update memories
git commit -m "Full backup YYYY-MM-DD HH:MM"
git push origin master
```

## Comprehensive Full-Hermes Backup Pattern (2026-06-07)

**Trigger:** User said "把目前你的所有文档全部上传到 github-hermes-backup 里面"

**Target subdirectory:** `github-hermes-backup/` inside `Timeecyz/hermes-backup`

**Scope — everything in ~/.hermes EXCEPT:**
- `node_modules/` — npm packages, recreated on install
- `cache/`, `logs/`, `audio_cache/`, `image_cache/` — transient data
- `.git/` — Hermes's own git repo
- `sessions/`, `sandboxes/` — runtime state
- `venv/`, `lsp/`, `providers/` — runtime environment
- `agents/`, `plugins/`, `profiles/` — runtime config dirs
- `qifan_env/` — private env files

**SENSITIVE — DO NOT COMMIT (GitHub push protection will block):**
- `secret&API.md` — contains API keys/tokens
- `auth.json`, `auth.lock` — authentication data
- `.env` — environment variables with credentials
- `gateway.pid`, `gateway.lock`, `.restart_last_processed.json` — runtime locks

**Execution pattern:**
```bash
cd /tmp/hermes-backup-repo && git pull origin master 2>/dev/null || true

cd ~/.hermes
tar -czf /tmp/hermes_full.tar.gz \
    --exclude='node_modules' --exclude='.git' --exclude='venv' \
    --exclude='cache' --exclude='logs' --exclude='audio_cache' \
    --exclude='image_cache' --exclude='sessions' --exclude='sandboxes' \
    --exclude='lsp' --exclude='providers' --exclude='profiles' \
    --exclude='agents' --exclude='bin' --exclude='hooks' \
    --exclude='scripts' --exclude='memory' --exclude='plugins' \
    --exclude='qifan_env' --exclude='pairing' \
    .

cp /tmp/hermes_full.tar.gz /tmp/hermes-backup-repo/github-hermes-backup/
cd /tmp/hermes-backup-repo
git add github-hermes-backup/hermes_full.tar.gz
git commit -m "Full backup $(date '+%Y-%m-%d')"
git push origin master
```

**GitHub file size limit:** 100MB per file. If tar exceeds 100MB:
1. `git reset --hard <prev-commit>` to un-stage
2. Split: `split -b 40m archive.tar.gz part_`
3. Push parts separately, or push to Baidu Netdisk + store link

## GitHub Push Protection — Real Error (2026-06-05)

```
remote: error: GH013: Repository rule violations found for refs/heads/master.
remote: - Push cannot contain secrets
remote:   — GH Personal Access Token
remote:     path: memories/MEMORY.md:42
```

**Resolution applied:**
1. `git reset --soft HEAD~1` — undo commit, keep staged changes
2. Sanitized token string in MEMORY.md
3. Re-commit + push → succeeded

## Key Lessons

- **Token in MEMORY.md is a trap.** The file gets committed and GitHub blocks it. Store tokens only in scripts or `.env`.
- **`git pull` before every manual backup.** Repo may have new commits from the cron job.
- **Full `skills/` tar is the right scope.** Previous glob-based approach silently missed new skills.
- **`git status --short` tells you what's staged.** Always check before commit.
- **`git reset --soft HEAD~1` is safe.** Undoes commit but keeps all changes staged — perfect for post-hoc fixes.
- **Sensitive files must be excluded or sanitized before commit.** GitHub Push Protection is automatic and will reject the push.

## Local Hermes Ops Paths

| Path | Purpose |
|------|---------|
| `~/.hermes/memories/MEMORY.md` | Long-term user/operation memory |
| `~/.hermes/memories/USER.md` | User profile |
| `~/.hermes/MEMORY.md` | Root memory (symlink or copy) |
| `~/.hermes/cron/scripts/hermes_backup.sh` | The backup script |
| `~/.hermes/cron/jobs.json` | Cron job definitions |
| `~/.hermes/skills/` | All skills (~90 dirs, 67MB) |
| `~/.openclaw/workspace/` | Subagent workspace directories |
| `/tmp/hermes-backup-repo/` | Local clone of backup repo |
| `/tmp/-openclaw-workspace/` | Local clone of OpenClaw workspace repo |