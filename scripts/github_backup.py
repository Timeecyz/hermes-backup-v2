#!/usr/bin/env python3
"""每晚备份 Hermes 核心文件到 GitHub hermes-backup 仓库"""
import os, json, base64, subprocess
from pathlib import Path

import os
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO = "Timeecyz/hermes-backup"
BRANCH = "master"

def api(url, method="GET", data=None):
    cmd = ["curl", "-s", "-X", method, url,
           "-H", f"Authorization: token {TOKEN}",
           "-H", "Accept: application/vnd.github.v3+json"]
    if data:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(data)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return json.loads(r.stdout)

def get_sha(path):
    url = f"https://api.github.com/repos/{REPO}/contents/{path}?ref={BRANCH}"
    r = api(url)
    return r.get("sha")

def upsert_file(path, content, msg):
    data = {
        "message": msg,
        "content": base64.b64encode(content.encode()).decode(),
        "branch": BRANCH
    }
    sha = get_sha(path)
    if sha:
        data["sha"] = sha
    url = f"https://api.github.com/repos/{REPO}/contents/{path}"
    return api(url, method="PUT", data=data)

def backup_file(local_path, remote_path, desc):
    if not os.path.exists(local_path):
        print(f"  [SKIP] {local_path} 不存在")
        return
    content = Path(local_path).read_text()
    result = upsert_file(remote_path, content, f"backup: {desc}")
    if "content" in result:
        print(f"  ✅ {remote_path}")
    else:
        print(f"  ❌ {remote_path}: {result.get('message', result)}")

BASE = Path.home() / ".hermes"
files = [
    ("memories/MEMORY.md",  BASE / "memories/MEMORY.md",  "记忆文件"),
]

print("📦 开始备份到 GitHub...")
for remote, local, desc in files:
    backup_file(str(local), remote, desc)
print("✅ 备份完成")
