#!/bin/bash
# hermes_backup.sh — 备份 Hermes 配置到 hermes-backup 仓库
# 用法: ./hermes_backup.sh

set -e

HERMES_HOME="$HOME/.hermes"
BACKUP_REPO="/tmp/hermes-backup-repo"
GITHUB_TOKEN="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"
REPO_URL="https://${GITHUB_TOKEN}@github.com/Timeecyz/hermes-backup.git"

BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="hermes_backup_${BACKUP_DATE}.tar.gz"

echo "[$(date)] Hermes backup started"

# Pull latest from backup repo
cd "$BACKUP_REPO"
GIT_TERMINAL_PROMPT=0 git pull origin master --quiet 2>/dev/null || true

# Archive key hermes directories
cd "$HERMES_HOME"
tar -czf "/tmp/${ARCHIVE_NAME}" \
    MEMORY.md \
    memories/ \
    cron/jobs.json \
    skills/SKILL.md \
    skills/sales* \
    skills/wechat* \
    skills/hk-insurance* \
    skills/insurance* \
    skills/marketing* \
    skills/notion* \
    skills/微信* \
    2>/dev/null || true

# Copy archive into repo (keep last 5)
cp "/tmp/${ARCHIVE_NAME}" "$BACKUP_REPO/"
cd "$BACKUP_REPO"

# Clean old archives (keep last 5)
ls -t hermes_backup_*.tar.gz 2>/dev/null | tail -n +6 | xargs rm -f 2>/dev/null || true

# Commit and push
git add -A
git status --short | grep "^[MADRC]" || { echo "No changes, skip push"; exit 0; }
git commit -m "Backup $(date '+%Y-%m-%d %H:%M')"
GIT_TERMINAL_PROMPT=0 git push origin master --quiet

# Cleanup
rm -f "/tmp/${ARCHIVE_NAME}"

echo "[$(date)] Hermes backup completed"