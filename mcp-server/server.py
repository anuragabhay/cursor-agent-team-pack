#!/usr/bin/env python3
"""
MCP Server for Agent Automation System.
Exposes tools for agents to check tasks, workspace status, and mark tasks complete.
"""

import asyncio
import sys
from pathlib import Path
from typing import Any, Sequence

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("Error: MCP SDK not installed. Run: pip install mcp", file=sys.stderr)
    sys.exit(1)

# Ensure pack lib is on path (server.py lives in mcp-server/, pack root is parent)
_pack_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))

# Import tools
from tools.task_checker import check_my_pending_tasks
from tools.workspace_status import get_workspace_status
from tools.workspace_section import get_workspace_section
from tools.task_complete import mark_task_complete
from tools.role_tasks import get_my_role_tasks
from tools.pending_prompt import get_pending_orchestrator_prompt
from tools.role_guidance import get_role_guidance, list_roles
from tools.workflow_config import get_workflow_config
from tools.delegation_log import record_delegation
from tools.greenfield_gate import get_greenfield_next_step


# Initialize MCP server
server = Server("agent-automation")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="check_my_pending_tasks",
            description="Check for pending tasks for a specific role. Returns tasks that need action, including approvals and work items.",
            inputSchema={
                "type": "object",
                "properties": {
                    "role": {
                        "type": "string",
                        "description": "Role name (e.g. 'Designer', 'Tech Approver', 'Planner', 'Researcher', 'Cost Analyst', 'Lead Engineer', 'Junior Engineer 1', 'Junior Engineer 2', 'Reviewer', 'Tester')"
                    }
                },
                "required": ["role"]
            }
        ),
        Tool(
            name="get_workspace_status",
            description="Get current workspace status including pending approvals, blockers, project phase, and recent work log entries. Optionally pass repo (e.g. 'weather-app', 'deal-tracker-api') to use that repo's PROJECT_WORKSPACE.md.",
            inputSchema={
                "type": "object",
                "properties": {
                    "repo": {
                        "type": "string",
                        "description": "Optional repo name (e.g. 'weather-app', 'deal-tracker-api'). When provided, uses that repo's PROJECT_WORKSPACE.md. When omitted, uses single-workspace behavior."
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="get_workspace_section",
            description="Return only relevant sections of PROJECT_WORKSPACE.md instead of full file. Use for token efficiency when agents need specific context.",
            inputSchema={
                "type": "object",
                "properties": {
                    "section": {
                        "type": "string",
                        "description": "Section to return: 'dashboard', 'next_actions', 'work_log', 'plan', 'recent_steps', 'approvals', 'blockers', or 'all'"
                    },
                    "work_log_entries": {
                        "type": "integer",
                        "description": "Max work log entries when section is work_log or all (default 5).",
                        "default": 5
                    },
                    "repo": {
                        "type": "string",
                        "description": "Optional repo name for multi-repo workspace."
                    }
                },
                "required": ["section"]
            }
        ),
        Tool(
            name="mark_task_complete",
            description="Mark a task as complete in the state tracker. Prevents duplicate triggers and logs completion.",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task identifier (approval ID like '#001', work log timestamp, or task hash)"
                    },
                    "role": {
                        "type": "string",
                        "description": "Role name completing the task (e.g. 'Lead Engineer', 'Designer', 'Tech Approver', 'Planner', 'Cost Analyst')"
                    }
                },
                "required": ["task_id", "role"]
            }
        ),
        Tool(
            name="get_my_role_tasks",
            description="Get all tasks for a specific role from the workspace, including status, dependencies, and blockers.",
            inputSchema={
                "type": "object",
                "properties": {
                    "role": {
                        "type": "string",
                        "description": "Role name (e.g. 'Designer', 'Tech Approver', 'Planner', 'Cost Analyst', 'Lead Engineer')"
                    }
                },
                "required": ["role"]
            }
        ),
        Tool(
            name="get_pending_orchestrator_prompt",
            description="Read the pending orchestrator run-cycle prompt (written by the stop hook when a subagent chat stops). Returns the prompt and clears the file. Call this at the start of an Orchestrator cycle; if prompt is non-empty, treat it as the run-cycle instruction so the loop continues without the user pasting.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_role_guidance",
            description="Get role guidance from .cursor/skills/<role>/SKILL.md or .cursor/agents/<role>.md. Use when deciding which role to delegate to (e.g. Lead Engineer, Junior Engineer 1, Junior Engineer 2, Reviewer, Tester, Designer, Tech Approver, Planner, Researcher, Cost Analyst).",
            inputSchema={
                "type": "object",
                "properties": {
                    "role": {
                        "type": "string",
                        "description": "Role name (e.g. 'Lead Engineer', 'Designer', 'Tech Approver', 'Planner', 'Cost Analyst', 'Reviewer', 'Tester')"
                    }
                },
                "required": ["role"]
            }
        ),
        Tool(
            name="list_roles",
            description="List role names and one-line 'when to use' from config/roles.yml. Includes Lead Engineer, Junior Engineer 1, Junior Engineer 2, Reviewer, Tester, Designer, Tech Approver, Planner, Researcher, Cost Analyst.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_workflow_config",
            description="Read workflow.yml, roles.yml, decisions.yml. Returns workflow stages, role list with slash commands, and priority-ordered decision rules. Use for current-stage logic and role list.",
            inputSchema={
                "type": "object",
                "properties": {
                    "workspace_root": {
                        "type": "string",
                        "description": "Optional workspace root path; pack root is derived from TEAM_PACK_ROOT or heuristic."
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="record_delegation",
            description="Append one JSON line to state/delegation_log.jsonl (audit trail). Call after delegating via Cursor Task tool with subagent_type and a short prompt_summary.",
            inputSchema={
                "type": "object",
                "properties": {
                    "subagent_type": {
                        "type": "string",
                        "description": "Subagent role key (e.g. lead-engineer, planner).",
                    },
                    "prompt_summary": {
                        "type": "string",
                        "description": "Short summary of the delegation prompt (max ~500 characters; truncated if longer).",
                    },
                    "workspace_root": {
                        "type": "string",
                        "description": "Optional workspace root path for context in the log line.",
                    },
                },
                "required": ["subagent_type", "prompt_summary"],
            },
        ),
        Tool(
            name="get_greenfield_next_step",
            description="Greenfield pipeline gate: which subagent to delegate next (research doc, plan cites research, then lead-engineer). Call before first Task delegation on new standalone products. Use mode=extension to skip gates.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_slug": {
                        "type": "string",
                        "description": "Kebab-case project folder name (e.g. calendar-app).",
                    },
                    "mode": {
                        "type": "string",
                        "description": 'greenfield (default) or extension — extension skips file gates.',
                        "default": "greenfield",
                    },
                    "workspace_root_override": {
                        "type": "string",
                        "description": "Optional absolute workspace root; must exist if set. Defaults to workspace_config resolution.",
                    },
                },
                "required": ["project_slug"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> Sequence[TextContent]:
    """Handle tool calls."""
    try:
        if name == "check_my_pending_tasks":
            role = arguments.get("role", "")
            if not role:
                return [TextContent(
                    type="text",
                    text='{"error": "role parameter is required"}'
                )]
            
            result = check_my_pending_tasks(role)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        
        elif name == "get_workspace_status":
            repo = arguments.get("repo")
            result = get_workspace_status(repo=repo)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        
        elif name == "get_workspace_section":
            section = arguments.get("section", "")
            work_log_entries = arguments.get("work_log_entries", 5)
            repo = arguments.get("repo")
            result = get_workspace_section(section=section, work_log_entries=work_log_entries, repo=repo)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        
        elif name == "mark_task_complete":
            task_id = arguments.get("task_id", "")
            role = arguments.get("role", "")
            
            if not task_id or not role:
                return [TextContent(
                    type="text",
                    text='{"error": "task_id and role parameters are required"}'
                )]
            
            result = mark_task_complete(task_id, role)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        
        elif name == "get_my_role_tasks":
            role = arguments.get("role", "")
            if not role:
                return [TextContent(
                    type="text",
                    text='{"error": "role parameter is required"}'
                )]
            
            result = get_my_role_tasks(role)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        
        elif name == "get_pending_orchestrator_prompt":
            result = get_pending_orchestrator_prompt()
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_role_guidance":
            role = arguments.get("role", "")
            if not role:
                return [TextContent(
                    type="text",
                    text='{"error": "role parameter is required"}'
                )]
            result = get_role_guidance(role)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]
        
        elif name == "list_roles":
            result = list_roles()
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_workflow_config":
            workspace_root = arguments.get("workspace_root")
            result = get_workflow_config(workspace_root)
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]

        elif name == "record_delegation":
            subagent_type = arguments.get("subagent_type", "")
            prompt_summary = arguments.get("prompt_summary", "")
            workspace_root = arguments.get("workspace_root")
            if not (subagent_type or "").strip() or not (prompt_summary or "").strip():
                return [TextContent(
                    type="text",
                    text='{"ok": false, "logged": false, "error": "subagent_type and prompt_summary are required"}'
                )]
            result = record_delegation(
                subagent_type=subagent_type,
                prompt_summary=prompt_summary,
                workspace_root=workspace_root,
            )
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]

        elif name == "get_greenfield_next_step":
            project_slug = arguments.get("project_slug", "")
            mode = arguments.get("mode", "greenfield")
            workspace_root_override = arguments.get("workspace_root_override")
            if not (project_slug or "").strip():
                return [TextContent(
                    type="text",
                    text='{"error": "project_slug parameter is required"}'
                )]
            result = get_greenfield_next_step(
                project_slug=project_slug.strip(),
                mode=mode or "greenfield",
                workspace_root_override=workspace_root_override,
            )
            import json
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, default=str)
            )]

        else:
            return [TextContent(
                type="text",
                text=f'{{"error": "Unknown tool: {name}"}}'
            )]
    
    except Exception as e:
        import traceback
        error_msg = {
            "error": str(e),
            "traceback": traceback.format_exc()
        }
        import json
        return [TextContent(
            type="text",
            text=json.dumps(error_msg, indent=2)
        )]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

