# Cursor Agent Team Pack

A **standalone** portable pack of MCP server, Cursor rules/agents/skills, and workspace template for multi-agent orchestration. Copy it into your project or use it as your workspace root—no `agent-automation` dependency, no new repo or push required.

---

## What you get

- **MCP server** — Tools for workspace status, task tracking, and orchestration
- **Roles & agents** — Designer, Tech Approver, Planner, Cost Analyst, Lead Engineer, Junior Engineers, and more
- **Git workflow** — Feature-branch flow that stops at push (you create PRs manually)
- **Workspace template** — Shared `PROJECT_WORKSPACE.md` for agent collaboration
- **Rules & skills** — Cursor rules and skills that guide agents

---

## Setup: No Auto-Creation

`workspace_config.yaml` and `PROJECT_WORKSPACE.md` are **not** auto-created. You must create them or delegate to the Orchestrator.

| Task | You do it | Or Orchestrator does it |
|------|-----------|-------------------------|
| Copy .cursor to workspace root | `cp -r cursor-agent-team-pack/.cursor .` | Delegate to Junior Engineer 1 to copy pack's .cursor to workspace root |
| Create `workspace_config.yaml` | Copy from pack root, set `workspace_root` | Delegate to Junior Engineer 1 |
| Create `PROJECT_WORKSPACE.md` | Copy from `WORKSPACE_TEMPLATE.md`, fill Dashboard/Plan/Next Actions | Delegate to Junior Engineer 1 |
| Configure MCP (`mcp.json`) | Replace `<PACK_ROOT>` with your pack path | — |
| Configure hooks | Copy `.cursor/hooks/` and set paths | — |

**Personal configs:** Do not commit personal paths. Use placeholders in the pack; users set real values in their workspace copy.

---

## Copy .cursor to your workspace root

The pack repo only contains the pack; **Cursor uses `.cursor` at the workspace root**. You must copy the pack's `.cursor` into your workspace root so Cursor can find rules, agents, skills, hooks, and MCP config.

- **If workspace root is the parent of the pack** (e.g. `my-repo/cursor-agent-team-pack/`): copy `cursor-agent-team-pack/.cursor` to the workspace root:
  ```bash
  cp -r cursor-agent-team-pack/.cursor .
  ```
- **If workspace root is the pack itself**: no copy needed — Cursor already sees the pack's `.cursor`.

The copied `.cursor` should contain:
- **rules/** — Cursor rules (e.g. `orchestrator.mdc`, `git-workflow.mdc`)
- **agents/** — Agent definitions (e.g. `lead-engineer.md`, `designer.md`)
- **skills/** — Agent skills (e.g. `git-workflow/SKILL.md`)
- **hooks/** — Stop hook and `hooks.json`
- **mcp.json** — MCP server config (replace `<PACK_ROOT>` with your pack path)

---

## Quick Start

1. **Place the pack** — Copy `cursor-agent-team-pack/` into your project, or use it as your workspace root.
2. **Set your path** — Replace `<PACK_ROOT>` in `.cursor/mcp.json` with the **absolute path** to the pack. Set `workspace_root` in `workspace_config.yaml` (or use env `WORKSPACE_ROOT`).
3. **Configure** — Edit `workspace_config.yaml` (set `workspace_root`), `config/git_config.yaml` (base branch, protected branches), and optionally `config/pr_template.md`.
4. **Install & run MCP** — In `mcp-server/`, run `python3 -m venv venv`, `source venv/bin/activate`, `pip install -r requirements.txt`. Point Cursor MCP at the server (see [MCP setup](#mcp-setup)).
5. **Create your workspace file** — Copy `WORKSPACE_TEMPLATE.md` to your workspace root as `PROJECT_WORKSPACE.md` and fill in Dashboard, Plan, Next Actions. (Not auto-created.)

---

## Pack root resolution

The pack resolves its root directory as follows:

1. **`TEAM_PACK_ROOT`** env — if set and path exists, use it.
2. **`workspace_root / "cursor-agent-team-pack"`** — if that directory exists, use it.
3. **Else** — use `workspace_root` (pack is the workspace root).

`workspace_root` comes from `WORKSPACE_ROOT`/`WORKSPACE_PATH` env or `workspace_config.yaml`.

---

## Where to use this pack

- **Option A**: Copy the entire `cursor-agent-team-pack/` folder into your project (e.g. `my-repo/cursor-agent-team-pack/`).
- **Option B**: Use the pack as the root of a new workspace (rename or use as-is).

Replace `<PACK_ROOT>` in MCP config with the **absolute path** to the pack.

---

## Configuration

| File | What to customize |
|------|-------------------|
| **workspace_config.yaml** | `workspace_root`, `workspace_file` (e.g. `PROJECT_WORKSPACE.md`), `workspace.max_recent_steps`, `max_plan_items`, `max_next_actions`, `workspace.max_cycles_per_request` (default 15; stop-hook loop limit per request), and `sections`. |
| **config/git_config.yaml** | `git.base_branch`, `git.protected_branches`, `git.stop_at` (e.g. `feature_branch_push`), `jira.commit_types`. |
| **config/pr_template.md** | PR body template (Summary, Changes, Testing, Checklist). Agents output PR markdown using this format when feature-branch work is done; you create the PR manually. |

Place `workspace_config.yaml` at the pack root or workspace root. The MCP server and trimming utilities use it to find your workspace file and apply limits.

---

## MCP setup

### Install and run the server

1. Create a venv and install dependencies:
   ```bash
   cd cursor-agent-team-pack/mcp-server
   python3 -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. Ensure **PYTHONPATH** includes the pack root and `lib` folder. When running via Cursor MCP, set this in `.cursor/mcp.json` (see below).

### Point Cursor at the server

1. Open **Cursor Settings → MCP** (or edit the MCP config file Cursor uses).
2. Merge or replace with the contents of `cursor-agent-team-pack/.cursor/mcp.json`.
3. Replace **`<PACK_ROOT>`** in that config with your actual absolute path to the pack so that:
   - `command` points to `<PACK_ROOT>/mcp-server/venv/bin/python`
   - `args` points to `<PACK_ROOT>/mcp-server/server.py`
   - `env.PYTHONPATH` is `<PACK_ROOT>:<PACK_ROOT>/lib`

---

## Hooks

Copy `.cursor/hooks.json` and `.cursor/hooks/stop_hook.py` into your workspace `.cursor/` (or use the pack as the workspace). The stop hook uses pack root resolution (see [Pack root resolution](#pack-root-resolution)); set `TEAM_PACK_ROOT` env if needed.

---

## Roles

| Role | Slash command |
|------|---------------|
| Designer | `/designer` |
| Tech Approver | `/tech-approver` |
| Planner | `/planner` |
| Cost Analyst | `/cost-analyst` |
| Lead Engineer | `/lead-engineer` |
| Junior Engineer 1 | `/junior-engineer-1` |
| Junior Engineer 2 | `/junior-engineer-2` |
| Reviewer | `/reviewer` |
| Tester | `/tester` |
| Writer | `/writer` |
| Researcher | `/researcher` |

- **Designer**: Design and how to implement; architecture alignment and validation.
- **Tech Approver**: Technology and architecture approval.
- **Planner**: Task breakdown, acceptance criteria, scope.
- **Cost Analyst**: Cost tracking and analysis only (no spending approval).
- **Lead Engineer / Junior Engineers**: Implementation, tests, docs.

Role definitions live in `config/roles.yml`; agents in `.cursor/agents/`; skills in `.cursor/skills/`. You can copy these into your project’s `.cursor/` or keep them inside the pack.

---

## Git workflow

- Workflow **stops at feature-branch push**: no automatic PR creation. Branch names and protection come from `config/git_config.yaml` (`base_branch`, `protected_branches`). Don’t push directly to protected branches.
- When work on a feature branch is **complete**, agents output PR markdown using `config/pr_template.md`. **You** create the PR manually in GitHub (or your host) and merge when ready.
- See `.cursor/rules/git-workflow.mdc` for full rules (create feature branch from base, rebase on conflicts, post-merge cleanup).

---

## Workspace file

Use **WORKSPACE_TEMPLATE.md** as a starting point: copy it to your workspace root as `PROJECT_WORKSPACE.md` (or the name set in `workspace_config.yaml`). Fill in Dashboard, Current Plan, Next Actions, and optional Recent Steps / Approvals / Blockers. Section headers in the template match the parser and `workspace_config.yaml` sections.

### External dependencies format

When a plan includes API keys, secrets, or other external services, the Planner outputs an `external_dependencies` block in a standard YAML format. The Orchestrator can parse this to populate the "User setup required" Dashboard row and the "Before first test" checklist. Each dependency lists `type`, `name`, `where` (e.g. `.env`), `user_steps`, and optional `activation_delay`.

---

## Rules, agents, and skills

- **Rules**: `.cursor/rules/` (e.g. `orchestrator.mdc`, `git-workflow.mdc`) — copy into your project’s `.cursor/rules/` or keep inside the pack.
- **Agents**: `.cursor/agents/` (e.g. `lead-engineer.md`, `designer.md`) — same as above.
- **Skills**: `.cursor/skills/` — preserve the folder structure when copying.

You can edit these in place or copy and customize per project.

---

## Reference

### Workspace root and workspace file

- Set **workspace root** via env: `WORKSPACE_ROOT` or `WORKSPACE_PATH` (e.g. `export WORKSPACE_ROOT=/path/to/my-repo`).
- Or in **workspace_config.yaml**: `workspace_root: /path/to/your-workspace` and `workspace_file: "PROJECT_WORKSPACE.md"`.
- The workspace file path is resolved from `workspace_config.yaml` when present; otherwise `PROJECT_WORKSPACE.md` in the workspace root.

### Workspace trimming

Recent Steps, Current Plan, and Next Actions can grow unbounded. Trimming keeps the workspace file manageable. Limits are in `workspace_config.yaml` under `workspace`: `max_recent_steps`, `max_plan_items`, `max_next_actions`. Run `python -m lib.workspace_trim` from the pack root (use `--dry-run` to preview).

### Environment variables

See `.env.example`. Set these in your environment or in a `.env` file (do not commit secrets):

- `WORKSPACE_ROOT` or `WORKSPACE_PATH`: workspace root path (so MCP and hooks find the workspace file).
- `TEAM_PACK_ROOT`: pack root path (optional; overrides heuristic for pack location).
