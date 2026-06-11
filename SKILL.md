---
name: rlm
description: >
  Recursive Language Model pattern for large codebases (100+ files, dense logs, monorepos).
  Treat context as external storage — index and filter first, map work in parallel sub-agents,
  then reduce results. Use for: analyze codebase, scan all files, large repository, RLM,
  find usage across project, security audit at scale, cross-file refactors. Do not use for
  single-file edits or tasks that fit in a few file reads.
license: MIT
compatibility: opencode, codex, claude-code
metadata:
  pattern: recursive-language-model
  engine: rlm.py
  paper: https://arxiv.org/pdf/2512.24601
---

# Recursive Language Model (RLM)

## Core philosophy

**Context is an external resource, not a local variable.**

You are the **root node**. Do not bulk-read code into your main context. Write a plan, filter candidates, delegate reads to parallel workers, then synthesize.

## When to use

| Use RLM | Skip RLM |
|---------|----------|
| 100+ files, whole-repo scans | 1–3 targeted files |
| Cross-cutting search ("find all X") | Single function bugfix |
| Dense logs / huge single files | Quick grep in one directory |
| Security/audit sweeps | Small config tweak |

## Engine selection

| Mode | Best for | Tools |
|------|----------|-------|
| **Native** | Structure mapping, filename/import discovery | `find`, `grep`/`rg`, shell |
| **Strict** | Dense blobs, chunked analysis, programmatic slicing | `rlm.py` (bundled with this skill) |

Resolve `rlm.py` relative to this skill's install directory:

```
~/.codex/skills/rlm/rlm.py
~/.claude/skills/rlm/rlm.py
~/.config/opencode/skills/rlm/rlm.py
~/.agents/skills/rlm/rlm.py
```

Or project-local: `.codex/skills/rlm/rlm.py`, `.claude/skills/rlm/rlm.py`, etc.

## The RLM loop

### Phase 1 — Index & filter (peek, don't load)

Goal: list candidate paths without reading full contents.

**Native:**
```bash
find src -type f -name "*.ts"
rg -l "@Controller" src/
rg -l "UserID" --glob "*.py"
```

**Strict:**
```bash
python3 <skill-dir>/rlm.py scan --path .
python3 <skill-dir>/rlm.py peek "class AuthMiddleware"
python3 <skill-dir>/rlm.py chunk --pattern ".log"
```

### Phase 2 — Parallel map (sub-queries)

Goal: one atomic unit per worker, fresh context each time.

**Rules:**
- Launch **3–10 parallel workers** for broad scans (scale to candidate count).
- Each worker gets **one file, one chunk, or one directory** — never the whole repo.
- Prompt each worker with a **single extraction task** and structured output format.

**Claude Code:** `background_task` / subagents
```text
background_task(agent="explore", prompt="Read src/api/routes.ts only. Return JSON: [{path, method, hasAuth}]")
```

**Codex:** subagents, parallel shell, or `$` skill delegation — spawn isolated tasks per file/chunk.

**OpenCode:** delegate via subagent or parallel tool calls with scoped prompts.

**Fallback (any agent):** write a Python script that iterates files, extracts data, prints JSON to stdout; read stdout only.

### Phase 3 — Reduce & synthesize

1. Collect all worker outputs (JSON tables preferred).
2. Merge, dedupe, find gaps.
3. If incomplete, run a **second recursion** on missing paths only.

## Critical rules

1. **Never** `cat *` or load 10+ files into main context at once.
2. **Always** parallelize when file count > 1.
3. **Prefer** `rg -l` / `find` before opening files.
4. **Use** `rlm.py chunk` when a single file exceeds comfortable context size.
5. **Python is memory** — scripts that scan N files and emit summaries beat N inline reads.

## Example: find API endpoints missing auth

**Wrong (monolithic):**
- Read `routes.ts`, `users.ts`, `admin.ts`… until context fills.

**Right (RLM):**
1. **Filter:** `rg -l "@(Get|Post|Put|Delete|Controller)" src/`
2. **Map:** spawn one worker per file → extract endpoints + auth decorators as JSON
3. **Reduce:** merge JSON, flag endpoints where `hasAuth: false`

## Recovery mode

If parallel delegation is unavailable:
1. Write an iterative Python script (or use `rlm.py chunk` + loop).
2. Process files sequentially **outside** main context — only ingest script output.
3. Cap each stdout read; paginate if output is large.

## Reference

Research basis: [Recursive Language Modeling (arXiv:2512.24601)](https://arxiv.org/pdf/2512.24601)