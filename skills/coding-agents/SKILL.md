---
name: coding-agents
description: Delegate coding tasks to autonomous coding agents — Claude Code, Codex, OpenCode. Orchestrate via Hermes terminal/process tools.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [coding-agent, claude-code, codex, opencode, autonomous, coding, orchestration]
    related_skills: [claude-code, codex, opencode]
---

# Coding Agents — Class-Level Skill Umbrella

This umbrella covers orchestration of autonomous coding agents via Hermes terminal tools. Each agent has its own section; load the specific one you need.

## Skill Map

| Skill | Best For |
|-------|----------|
| **`claude-code`** | Anthropic's Claude Code — rich TUI, print mode, PR reviews, MCP integration |
| **`codex`** | OpenAI Codex — git-native, worktree parallelism, PR reviews |
| **`opencode`** | OpenCode CLI — provider-agnostic, open-source, TUI + CLI |

---

## How to Choose

### Claude Code (`claude-code`)
- Best overall experience on macOS/Linux
- Rich print mode with structured JSON output
- Strong MCP integration story
- Best for PR reviews and interactive sessions

### Codex (`codex`)
- Best for git-native workflows (requires git repo)
- Worktree parallelism for batch issue fixing
- Good for teams already using OpenAI tooling

### OpenCode (`opencode`)
- Provider-agnostic (works with OpenRouter, Anthropic, etc.)
- Open-source, transparent
- Best when you want to avoid vendor lock-in

---

## Universal Orchestration Patterns

### Print Mode (Preferred for Automation)
All three agents support a one-shot/non-interactive mode that exits when done:
- **Claude Code:** `claude -p 'task' --max-turns 10`
- **Codex:** `codex exec 'task'`
- **OpenCode:** `opencode run 'task'`

### Interactive/Background Mode (For Long Tasks)
For tasks requiring iteration, start the TUI in background:
```python
terminal(command="<agent>", workdir="~/project", background=true, pty=true)
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")
process(action="submit", session_id="<id>", data="follow-up task")
```

### Always Set workdir
Keep the agent focused on the right project directory. Never leave workdir unset.

### Always Set --max-turns (Print Mode)
Prevents runaway loops and runaway costs. Start with 5-10 for most tasks.

### Monitor and Report
After completion, summarize: files changed, tests run, remaining risks, next steps.

---

## Skill Sections

### claude-code

**Trigger:** "use claude code", "claude-code", "delegate to claude"

**What it does:** Anthropic's Claude Code v2.x — reads files, writes code, runs shell commands, spawns subagents, manages git workflows. Supports print mode (non-interactive, preferred for automation) and interactive PTY via tmux.

**Key features:**
- Print mode: `claude -p 'task' --max-turns 10`
- JSON structured output with session_id, cost, token usage
- MCP server integration
- PR review pattern with worktree
- Parallel Claude instances via tmux

**Auth:** Browser OAuth for Pro/Max, or `ANTHROPIC_API_KEY` env var.

---

### codex

**Trigger:** "use codex", "codex", "delegate to codex"

**What it does:** OpenAI's Codex CLI — autonomous coding agent, git-native. Requires running inside a git repository.

**Key features:**
- One-shot: `codex exec 'task'`
- `--full-auto` for sandboxed auto-approve
- `--yolo` for no-sandbox fastest mode
- Worktree parallelism for batch issue fixing
- PR review workflow

**Auth:** `OPENAI_API_KEY` or Codex OAuth via `codex auth login`.

---

### opencode

**Trigger:** "use opencode", "opencode", "delegate to opencode"

**What it does:** OpenCode CLI — provider-agnostic, open-source AI coding agent with TUI and CLI. Works with OpenRouter, Anthropic, and other providers.

**Key features:**
- One-shot: `opencode run 'task'`
- Interactive TUI in background via `pty=true`
- `--model provider/model` to force specific model
- `--continue` / `-c` to resume sessions
- Built-in PR review command

**Auth:** `opencode auth login` or set provider env vars (`OPENROUTER_API_KEY`, etc.).

**Important:** Do NOT use `/exit` to quit — it opens an agent selector. Use Ctrl+C (`\x03`) or `process(action="kill")`.

---

## Cross-Skill Notes

- All three agents need `pty=true` for interactive TUI sessions
- All three have print/one-shot modes that don't need PTY
- Claude Code has the richest structured output; Codex and OpenCode are simpler
- For parallel work, use separate workdirs/worktrees to avoid collisions
- OpenCode is the only truly provider-agnostic option
