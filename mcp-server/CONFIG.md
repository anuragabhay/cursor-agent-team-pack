# MCP Server Configuration

## Orchestration vs delegation

**Cursor does not expose `mcp_task`.** Multi-agent orchestration uses the **Cursor `Task` tool** (subagent) with `subagent_type` and `prompt` for each delegation; slash commands are for human visibility only. This MCP server exposes **workspace status**, **role guidance**, **workflow config**, **`get_greenfield_next_step`** (file-based gates), and optional **`record_delegation`** (append-only audit log at `state/delegation_log.jsonl`) after you delegate via `Task`.

**Stop hook:** `.cursor/hooks/stop_hook.py` prepends **`[HOOK_GREENFIELD_GATE]`** to orchestrator follow-ups when it can resolve **`project_slug`** (see `lib/greenfield_hook.py`: env `GREENFIELD_PROJECT_SLUG`, `.cursor/orchestration_context.json` — **Orchestrator may write this file** on greenfield start per `orchestrator.mdc`, `project-slug:` in chat, or **`workspace_config.yaml` `repos`** keys / single-repo default).

## config.json

The `config.json` file provides metadata for the MCP server:

- **workspace_path**: Default workspace file name (`PROJECT_WORKSPACE.md`). The actual path is resolved by `workspace_config.py` using `workspace_root` and optionally per-repo `repos` config.
- **config_path**: Path to pack config directory.
- **tools**: Lists exposed tool names; includes **`record_delegation`** for delegation audit logging.

## Repo-scoped workspace paths

When using a multi-repo workspace, configure `repos` in `workspace_config.yaml` (at workspace root or pack root):

```yaml
repos:
  weather-app:
    workspace_file: "PROJECT_WORKSPACE.md"
  deal-tracker-api:
    workspace_file: "PROJECT_WORKSPACE.md"
```

Then call `get_workspace_status(repo="weather-app")` to read `workspace_root/weather-app/PROJECT_WORKSPACE.md`. When `repo` is omitted, the single-workspace path (`workspace_root/PROJECT_WORKSPACE.md`) is used.

## get_greenfield_next_step

**Purpose:** Make greenfield orchestration actionable via MCP: return the next gate (`research` → `plan` → `implement_ready`) and which subagent to delegate (`researcher`, `planner`, `lead-engineer`). Use before the first `Task` delegation on a **new standalone product** initiative.

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `project_slug` | Yes | Kebab-case folder name (e.g. `calendar-app`). |
| `mode` | No | `greenfield` (default) or `extension` (case-insensitive). In `extension`, no file checks; returns a message to follow `PROJECT_WORKSPACE.md` Next Actions. |
| `workspace_root_override` | No | Absolute path; if set and the path exists, it is used as workspace root instead of `get_workspace_root()`. Useful for tests. |

**Return shape (greenfield mode):**

- `project_slug`, `mode` (`greenfield`)
- `phase`: `research` \| `plan` \| `implement_ready`
- `required_subagent_type`: `researcher` \| `planner` \| `lead-engineer`
- `reason`: short explanation
- `gates`:
  - `research_doc_exists`: first matching research file exists and size **> 80 bytes** (candidates: `docs/<slug>-research.md`, then `docs/research/<slug>.md`)
  - `research_path`: path string or `null`
  - `plan_path`: resolved plan file or `null` (order: `<workspace_root>/<slug>/PROJECT_WORKSPACE.md`, then repo-specific path from `workspace_config.yaml` `repos` if present, then `<workspace_root>/<workspace_file>`)
  - `plan_cites_research`: heuristic — satisfied if **any** of: substring `Research skipped by user request`; plan text contains the **basename** of the research file that satisfied the gate (e.g. `calendar-app-research.md`); plan contains `docs/` and the project `slug` (slug-related path fragment)
- `delegation_hint`: one-sentence prompt stub for the Orchestrator to pass into `Task()`

**Logic summary:** No research doc → `phase=research`, `researcher`. Research OK but no plan or plan does not cite research → `phase=plan`, `planner`. Both OK → `phase=implement_ready`, `lead-engineer`.

**Orchestrator enforcement:** Cursor cannot enforce MCP tool order. The **orchestrator** rule must require calling `get_greenfield_next_step` before delegating on new standalone products.

**Full phase matrix:** See `config/workflow.yml` key `greenfield_pipeline` (includes post-scaffold roles such as Designer, Tester, Junior Engineer). The MCP tool only automates the first three file-based gates; later phases follow `PROJECT_WORKSPACE.md` and the pipeline as documentation.
