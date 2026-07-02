---
name: software-development
description: Software development lifecycle skills — planning, implementation, verification, debugging, and code quality.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [software-development, planning, implementation, debugging, testing, code-quality, review]
    related_skills: [plan, spike, systematic-debugging, test-driven-development, requesting-code-review, python-debugpy, node-inspect-debugger]
---

# Software Development — Class-Level Skill Umbrella

This is the top-level umbrella for software development lifecycle skills. Each section below is a self-contained skill that can be loaded individually. Use the triggering pattern to load the specific skill you need.

---

## Skill Map

| Skill | When to Load |
|-------|--------------|
| **`plan`** | Writing an implementation plan before any code is written |
| **`spike`** | Exploring feasibility before committing to a full build |
| **`test-driven-development`** | Implementing any feature or bug fix with TDD discipline |
| **`systematic-debugging`** | Investigating any bug or unexpected behavior |
| **`requesting-code-review`** | Verifying your own changes before commit/push |
| **`python-debugpy`** | Debugging Python — pdb, debugpy remote, post-mortem |
| **`node-inspect-debugger`** | Debugging Node.js — --inspect, CDP, Chrome DevTools |

---

## How to Use These Skills

### Planning before building

Load `plan` when the user wants a written implementation plan instead of immediate execution.

### Exploration before commitment

Load `spike` when the user wants to validate an idea before committing to a real build — feasibility checks, approach comparisons, quick prototypes.

### Implementation discipline

Load `test-driven-development` for any production code. The iron law: no production code without a failing test first.

### Bug investigation

Load `systematic-debugging` for any technical issue. The iron law: no fixes without root cause investigation first.

### Pre-commit verification

Load `requesting-code-review` after implementing a feature, before `git commit` or `git push`. No agent should verify its own work.

### Python debugging

Load `python-debugpy` when `console.log` / `print` isn't enough — breakpoint debugging, remote debugpy, post-mortem on exceptions.

### Node.js debugging

Load `node-inspect-debugger` when debugging Node.js processes — `--inspect`, CDP programmatic debugging, Chrome DevTools attach.

---

## Skill Sections

### plan

**Trigger:** `/plan`, "write a plan", "implementation plan", "break down the work"

**What it does:** Writes an actionable markdown plan to `.hermes/plans/`. Bite-sized tasks (2-5 min each), exact file paths, complete code examples, exact commands with expected output, verification steps.

**Key principle:** A good plan makes implementation obvious. If someone has to guess, the plan is incomplete.

---

### spike

**Trigger:** "spike this", "let me try", "quick prototype", "feasibility", "is this possible", "compare A vs B"

**What it does:** Throwaway experiments to validate an idea before building. Decompose → research → build → verdict. Spikes are disposable by design.

**Key principle:** The spike most likely to kill the idea runs first. No point prototyping the easy parts if the hard part doesn't work.

---

### test-driven-development

**Trigger:** "TDD", "test-first", "write tests", "test-driven"

**What it does:** Enforces RED-GREEN-REFACTOR cycle. Write failing test → watch it fail → write minimal code → watch it pass → refactor.

**Iron law:** NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST.

---

### systematic-debugging

**Trigger:** "debug", "fix the bug", "investigate", "why is this broken", "something's wrong"

**What it does:** 4-phase root cause debugging. Phase 1: understand (read errors, reproduce, check changes, gather evidence, trace data flow). Phase 2: pattern analysis. Phase 3: hypothesis + test. Phase 4: implement fix.

**Iron law:** NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.

---

### requesting-code-review

**Trigger:** "commit", "push", "ship", "verify", "review before merge", "done"

**What it does:** Automated verification pipeline before code lands. Static security scan, baseline-aware quality gates, independent reviewer subagent, auto-fix loop.

**Key principle:** No agent should verify its own work. Fresh context finds what you miss.

---

### python-debugpy

**Trigger:** "debug python", "pdb", "debugpy", "python debugger", "breakpoint debugging"

**What it does:** Three tools by situation: `breakpoint()` + pdb (simplest, local), `python -m pdb` (no source edits), `debugpy` (remote/headless, DAP protocol).

**Key patterns:** Post-mortem on exceptions, remote attach to long-lived processes (gateway, daemon), pytest debugging with `-p no:xdist`.

---

### node-inspect-debugger

**Trigger:** "debug node", "node inspect", "chrome devtools", "cdp", "node debugger"

**What it does:** Node.js debugging via `--inspect` + Chrome DevTools Protocol. `node inspect` CLI REPL, programmatic CDP via `chrome-remote-interface`, heap/CPU profiling.

**Key patterns:** Attach to running process via SIGUSR1, debugging ui-tui Ink components, `--inspect-brk` for pre-launch breakpoints.

---

---

### subagent-driven-development

**Trigger:** "execute the plan", "dispatch subagents", "implement the plan", "task delegation"

**What it does:** Execute implementation plans by dispatching fresh subagents per task with two-stage review (spec compliance then code quality). Each task: dispatch implementer → spec reviewer → quality reviewer → mark complete → next task.

**Key principle:** Fresh subagent per task + two-stage review = high quality, fast iteration. Never let implementer self-review.

---

### writing-plans

**Trigger:** "write an implementation plan", "break down the work", "plan a feature"

**What it does:** Writes comprehensive implementation plans. Bite-sized tasks (2-5 min each), exact file paths, complete code examples, exact commands with expected output, verification steps. Pairs with `subagent-driven-development` for execution.

**Key principle:** A good plan makes implementation obvious. If someone has to guess, the plan is incomplete.

---

### debugging-hermes-tui-commands

**Trigger:** "debug TUI slash commands", "slash command not working", "debug hermes tui", "command autocomplete broken"

**What it does:** Debug Hermes TUI slash commands across three layers: Python command registry (`hermes_cli/commands.py`), tui_gateway JSON-RPC bridge, and Ink/TypeScript frontend. Fixes missing autocomplete, inconsistent CLI/TUI behavior, and config persistence issues.

**Key principle:** Command definitions must be registered consistently across Python and TypeScript. The Python `COMMAND_REGISTRY` is the source of truth for CLI dispatch, gateway help, autocomplete data, and messaging platform command menus.

---

## How the Umbrella Works

Each skill above is fully self-contained. This umbrella provides discovery: when you encounter a software development scenario, load the appropriate skill from this map rather than trying to guess the workflow from first principles.

The skills are ordered by typical workflow sequence:

1. **writing-plans** (before writing any code) → **subagent-driven-development** (execute)
2. **plan** (alternative plan format, simpler)
3. **spike** (exploration before planning)
4. **test-driven-development** (while writing code)
5. **systematic-debugging** (when something breaks)
6. **requesting-code-review** (before committing)
7. **python-debugpy** or **node-inspect-debugger** (specialized debugging)
8. **debugging-hermes-tui-commands** (Hermes-specific TUI debugging)
