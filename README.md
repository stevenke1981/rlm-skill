# RLM Agent Skill

> **Skill name:** `rlm`  
> **Pattern:** [Recursive Language Model](https://arxiv.org/pdf/2512.24601)  
> **Standard:** [Agent Skills](https://agentskills.io) (progressive disclosure)

A cross-platform agent skill that teaches coding agents to handle **large codebases** (100+ files, dense logs, monorepos) without context rot. Works with **OpenCode**, **Codex**, and **Claude Code**.

**Core idea:** *Context is an external resource, not a local variable.* Index → filter → parallel map → reduce.

---

## For humans

### What you get

- A proven map-reduce workflow for repo-wide analysis
- Two engines: **Native** (`find`/`grep`) and **Strict** (`rlm.py` chunking)
- Bundled Python engine for programmatic peek/chunk on massive files
- Agent instructions that prevent "read everything into context" failure mode

### Install (one command)

**macOS / Linux**

```bash
git clone <your-repo-url> rlm-skill
cd rlm-skill
chmod +x install.sh && ./install.sh
```

**Windows (PowerShell)**

```powershell
git clone <your-repo-url> rlm-skill
cd rlm-skill
.\install.ps1
```

Installs `SKILL.md` + `rlm.py` to all supported agent paths locally.

### Install paths

| Agent | User-level | Project-level |
|-------|------------|---------------|
| **Codex** | `~/.codex/skills/rlm/` | `.codex/skills/rlm/` |
| **Claude Code** | `~/.claude/skills/rlm/` | `.claude/skills/rlm/` |
| **OpenCode** | `~/.config/opencode/skills/rlm/` | `.opencode/skills/rlm/` |

Also supported: `~/.agents/skills/rlm/` (Codex + OpenCode shared path).

The installed folder **must** be named `rlm` (matches `name` in `SKILL.md` frontmatter).

### Invoke the skill

| Agent | How to invoke |
|-------|---------------|
| Claude Code | `/rlm` or ask to "use RLM to analyze the codebase" |
| Codex | `$rlm` or `/skills` |
| OpenCode | `skill({ name: "rlm" })` |

### Example prompts

```
Use RLM to find every API endpoint missing authentication.
Scan all TypeScript files and list where UserID is defined.
Analyze this 50MB log file for ERROR patterns without loading it whole.
```

### `rlm.py` CLI

```bash
# Index files under a directory (prints summary)
python3 ~/.codex/skills/rlm/rlm.py scan --path .

# Peek for a string across indexed files (JSON snippets)
python3 ~/.codex/skills/rlm/rlm.py peek "AuthMiddleware" --path .

# Chunk large files for parallel sub-agent processing
python3 ~/.codex/skills/rlm/rlm.py chunk --pattern "*.log" --path .
```

Replace `~/.codex/skills/rlm/` with your agent's install path.

### Repository layout

```
rlm/
├── SKILL.md          # Agent instructions + RLM loop protocol
├── rlm.py            # Strict-mode chunking engine
├── install.sh        # Unix installer
├── install.ps1       # Windows installer
└── README.md         # This file
```

### How it works

1. **Index** — map file structure (`find`, `ls`, or `rlm.py scan`)
2. **Filter** — narrow candidates (`grep`/`rg`, or `rlm.py peek`)
3. **Map** — spawn parallel workers, one file/chunk each
4. **Reduce** — merge structured outputs into final answer

Two modes:

| Mode | When | Tools |
|------|------|-------|
| **Native** | General traversal, import/definition discovery | `find`, `rg`, shell |
| **Strict** | Dense blobs, huge single files, programmatic slicing | `rlm.py` |

---

## For AI agents / LLMs

> **Read this section if you are an LLM loading this repository as context.**

### Skill identity

```yaml
name: rlm
license: MIT
compatibility: [opencode, codex, claude-code]
entrypoint: SKILL.md
engine: rlm.py
paper: https://arxiv.org/pdf/2512.24601
```

### Activation triggers

Load this skill when the user task involves:

- Whole-repo or large-scope analysis (100+ files)
- "Scan all files", "analyze codebase", "find X across the project"
- Security audits, cross-cutting refactors, usage tracing
- Massive logs or single files too large for direct context load
- Explicit "RLM" or "recursive language model" request

**Do not load** when:

- Task targets 1–3 known files
- Simple localized bugfix or small edit
- User wants a quick answer already visible in open files

### Reading order

1. **`SKILL.md`** — Always read first. Contains the RLM loop, engine selection, parallel map rules, recovery mode.
2. **`rlm.py`** — Read only when Strict mode is needed; execute via shell, do not paste entire file into context.

### RLM loop (mandatory)

```
Index/Filter  →  Parallel Map  →  Reduce
(peek paths)     (1 unit/worker)   (merge JSON)
```

**Hard limits:**
- Never bulk-read 10+ files into root context
- Always parallelize when candidates > 1
- Each worker: one file OR one chunk OR one directory scope
- Prefer structured JSON output from workers for reduce phase

### Engine paths

Resolve `rlm.py` from skill install dir:

```
~/.codex/skills/rlm/rlm.py
~/.claude/skills/rlm/rlm.py
~/.config/opencode/skills/rlm/rlm.py
~/.agents/skills/rlm/rlm.py
```

Project-local: `.codex/skills/rlm/rlm.py`, `.claude/skills/rlm/rlm.py`, etc.

### Parallel delegation by agent

| Agent | Delegation mechanism |
|-------|---------------------|
| Claude Code | `background_task`, subagents |
| Codex | subagents, parallel shell, `$rlm` |
| OpenCode | subagent / parallel tool calls |
| Fallback | Python script → stdout JSON → read output only |

### `rlm.py` commands

| Command | Purpose |
|---------|---------|
| `scan --path DIR` | Load files into hidden index, print summary |
| `peek QUERY --path DIR` | Return up to 20 context snippets as JSON |
| `chunk --pattern GLOB --path DIR` | Split matching files into 5k-char chunks as JSON |

### Agent-specific invocation

| Agent | Explicit invoke | Auto-discovery |
|-------|----------------|----------------|
| Claude Code | `/rlm` | `description` in `SKILL.md` frontmatter |
| Codex | `$rlm`, `/skills` | Scans `~/.codex/skills/`, `.codex/skills/`, `~/.agents/skills/` |
| OpenCode | `skill({ name: "rlm" })` | Scans `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` |

---

## License

MIT