# MCP Server for Agent Automation System

MCP (Model Context Protocol) server that exposes tools for agents to automatically check tasks, workspace status, and manage state.

**Team pack usage**: When running from `cursor-agent-team-pack`, set `PYTHONPATH` to include the pack root and the `lib` folder (e.g. `WORKSPACE_PATH:WORKSPACE_PATH/lib`) so the server can import `parser`, `workspace_config`, `state_tracker`, `work_log_utils`, `router` from `lib/`. See the pack root `README.md` for setup.

## Overview

This MCP server integrates with the existing agent automation system to provide programmatic access to:
- Pending tasks for specific roles
- Workspace status and approvals
- Task completion tracking
- Role-specific task lists

## Installation

```bash
cd mcp-server
pip install -r requirements.txt
```

## Tools

### 1. check_my_pending_tasks(role: string)

Returns pending tasks for a specific role that need action.

**Parameters:**
- `role`: Role name (e.g. "Designer", "Tech Approver", "Planner", "Cost Analyst", "Lead Engineer")

**Returns:**
- `pending_tasks`: List of tasks with type, item_id, and description
- `task_count`: Number of pending tasks
- `role_status`: Current role status from workspace
- `has_tasks`: Boolean indicating if tasks exist

**Example:**
```json
{
  "role": "Tech Approver",
  "pending_tasks": [
    {
      "type": "approval_request",
      "item_id": "#001",
      "description": "Review and respond to #001 from Designer"
    }
  ],
  "task_count": 1,
  "has_tasks": true
}
```

### 2. get_workspace_status(repo?: string)

Returns current workspace state. Optionally pass `repo` to use that repo's PROJECT_WORKSPACE.md (e.g. `repo="weather-app"` → `weather-app/PROJECT_WORKSPACE.md`). When omitted, uses single-workspace behavior (workspace_root/PROJECT_WORKSPACE.md). Configure `repos` in workspace_config.yaml for per-repo paths.

**Parameters:**
- `repo`: Optional repo name (e.g. "weather-app", "deal-tracker-api"). When provided, resolves workspace path from that repo's config.

**Returns:**
- `project_status`: Overall project status
- `pending_approvals`: List of open approval requests
- `blockers`: List of active blockers
- `recent_work_log`: Recent work log entries
- `current_phase`: Current project phase
- `next_actions`: Next actions from dashboard

### 3. mark_task_complete(task_id: string, role: string)

Marks a task as complete in the state tracker.

**Parameters:**
- `task_id`: Task identifier (approval ID, work log timestamp, etc.)
- `role`: Role name completing the task

**Returns:**
- `success`: Boolean indicating success
- `task_type`: Type of task (approval or task)
- `message`: Confirmation message

### 4. get_my_role_tasks(role: string)

Gets all tasks for a specific role from the workspace.

**Parameters:**
- `role`: Role name (e.g. "Lead Engineer", "Junior Engineer 1", "Junior Engineer 2", "Designer", "Tech Approver", "Planner", "Cost Analyst")

**Returns:**
- `tasks`: List of all tasks with status
- `current_status`: Current role status
- `blockers`: Role-specific blockers
- `next_action`: Next action for the role

### 5. get_pending_orchestrator_prompt()

Reads the pending orchestrator run-cycle prompt (written by the stop hook when a subagent chat stops). Returns the prompt and clears the file. Call at the start of an Orchestrator cycle; if non-empty, treat as the run-cycle instruction.

### 6. get_role_guidance(role: string)

Returns role guidance from pack `.cursor/skills/<role>/SKILL.md` or `.cursor/agents/<role>.md`. Use when deciding which role to delegate to. Only roles defined in config/roles.yml are supported (e.g. Designer, Tech Approver, Planner, Cost Analyst, Lead Engineer, Junior Engineer 1, Junior Engineer 2, Reviewer, Tester).

**Parameters:**
- `role`: Role name (e.g. "Lead Engineer", "Junior Engineer 1", "Junior Engineer 2", "Reviewer", "Tester", "Designer", "Tech Approver", "Planner", "Cost Analyst")

**Returns:**
- `role`, `content` (text or summary), `source` (file path), `error` (if any)

### 7. list_roles()

Returns list of role names and one-line "when to use" from config/roles.yml. Includes Lead Engineer, Junior Engineer 1, Junior Engineer 2, Reviewer, Tester, Designer, Tech Approver, Planner, Cost Analyst. Use when deciding which role to delegate to.

### 8. get_workflow_config(workspace_root?: string)

Reads `config/workflow.yml`, `config/roles.yml`, and `config/decisions.yml` from the pack. Returns workflow stages, role list with slash commands, and priority-ordered decision rules. Use for current-stage logic and when the Orchestrator needs the canonical role list.

**Returns:**
- `workflow`: name, description
- `stages`: list of stage id, name, description, next, roles, parallel_ok
- `roles`: list of role id, display_name, slash, when_to_use, concurrency_max, parallel_ok
- `decisions`: list of decision rules (priority, condition, action, target_role_from)
- `error`: if any file is missing or invalid

## Standalone MCP Server (Any Host)

The MCP server runs standalone and can be connected from **Cursor**, **Claude Code**, **Vertex AI**, **Augment**, or any MCP client.

### Workspace Configuration

Set the workspace root so paths resolve correctly:

- **Environment variable**: `WORKSPACE_ROOT=/path/to/your-workspace` or `TEAM_PACK_ROOT=/path/to/cursor-agent-team-pack`
- **Config file**: Create `workspace_config.yaml` at pack root with `workspace_root: /path/to/your-workspace` (or `.` for current dir)
- **Default**: Pack root is derived from TEAM_PACK_ROOT env, or `workspace_root/cursor-agent-team-pack` if it exists, else workspace_root

### Running the Server

```bash
cd cursor-agent-team-pack/mcp-server
pip install -r requirements.txt

# With PYTHONPATH so tools can import workspace_config, pack_root, parser, etc.
WORKSPACE_ROOT=/path/to/your-workspace PYTHONPATH=/path/to/cursor-agent-team-pack:/path/to/cursor-agent-team-pack/lib python server.py
```

Or from the pack root:

```bash
cd /path/to/cursor-agent-team-pack
PYTHONPATH=.:./lib python mcp-server/server.py
```

### Cursor Integration

Add to Cursor's MCP configuration (`.cursor/mcp.json` or Cursor settings). Replace `<PACK_ROOT>` with the absolute path to cursor-agent-team-pack:

```json
{
  "mcpServers": {
    "agent-automation": {
      "command": "<PACK_ROOT>/mcp-server/venv/bin/python",
      "args": ["<PACK_ROOT>/mcp-server/server.py"],
      "env": {
        "PYTHONPATH": "<PACK_ROOT>:<PACK_ROOT>/lib"
      }
    }
  }
}
```

When Cursor opens the workspace, set `WORKSPACE_ROOT` in env if your workspace root differs from the pack root.

### Claude Code / Other MCP Clients

Configure your MCP client to run the server with:

- `command`: path to venv python (e.g. `<PACK_ROOT>/mcp-server/venv/bin/python`)
- `args`: `["<PACK_ROOT>/mcp-server/server.py"]`
- `env`: `PYTHONPATH=<PACK_ROOT>:<PACK_ROOT>/lib`, `WORKSPACE_ROOT=/path/to/workspace` (if needed)

### Usage

Agents can call MCP tools directly:

```
@check_my_pending_tasks role="Lead Engineer"
@get_workspace_status
@get_pending_orchestrator_prompt
```

The tools return structured JSON with pending tasks, workspace status, and role guidance.

## Integration

The MCP server integrates with existing automation system components:
- **Parser**: Reads and parses PROJECT_WORKSPACE.md
- **Router**: Determines which agents should be triggered
- **State Tracker**: Tracks processed tasks and prevents duplicates

## Benefits

- **True Automation**: Agents automatically discover tasks via MCP
- **Structured Responses**: JSON instead of parsing markdown
- **Real-time**: No file polling needed
- **Native Integration**: Works seamlessly with Cursor MCP

## Development

### Testing

Test the server manually:
```bash
python server.py
```

The server uses stdio for communication, so it's designed to be called by MCP clients.

### Adding New Tools

1. Create tool function in `tools/` directory
2. Add tool definition to `list_tools()`
3. Add handler to `call_tool()`
4. Update this README

## License

Part of the Agent Automation System for Multi-Agent Autonomous Development Workspace.

