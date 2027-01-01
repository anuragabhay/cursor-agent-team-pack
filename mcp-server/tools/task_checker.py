"""
Tool: check_my_pending_tasks
Returns pending tasks for a specific role from the automation system.
Only roles defined in config/roles.yml are supported (by display_name).
"""

import sys
from pathlib import Path
from typing import Dict, Any, List

# Add pack root and lib to path (pack layout: .../cursor-agent-team-pack/mcp-server/tools, lib at pack root)
_pack_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))
sys.path.insert(0, str(_pack_root / "mcp-server"))

from parser import WorkspaceParser
from router import AgentRouter
from state_tracker import StateTracker
from workspace_config import load_config
from tools.role_utils import resolve_agent_key_for_config


def check_my_pending_tasks(role: str, config_path: str = None) -> Dict[str, Any]:
    """
    Check for pending tasks for a specific role.
    Only roles defined in config/roles.yml are supported (by display_name, e.g. Designer, Tech Approver, Lead Engineer).
    If role is not in roles.yml, returns empty pending_tasks and has_tasks: false with an error indicator.

    Args:
        role: Role display name from config/roles.yml (e.g. "Designer", "Tech Approver", "Lead Engineer").
        config_path: Path to config.yaml (default: pack config/)

    Returns:
        Dictionary with pending tasks, approvals, and context
    """
    config = load_config(config_path)
    agents_config = config.get("agents", {})

    agent_key = resolve_agent_key_for_config(role, agents_config, config_path)
    if not agent_key:
        return {
            "role": role,
            "agent_key": None,
            "pending_tasks": [],
            "task_count": 0,
            "role_status": {},
            "workspace_path": config.get("workspace_path", ""),
            "has_tasks": False,
            "error": f"Role '{role}' is not defined in config/roles.yml. Only roles from config/roles.yml are supported.",
        }

    # Initialize components
    parser = WorkspaceParser(config['workspace_path'])
    router = AgentRouter(config=config)
    state_tracker = StateTracker(
        db_path=config['state_db'],
        json_backup_path=config['json_backup']
    )

    # Parse workspace
    parsed_data = parser.parse_all()

    # Get triggers for this agent
    agents_to_trigger = router.find_agents_to_trigger(parsed_data)
    agent_triggers = None
    for agent_info in agents_to_trigger:
        if agent_info['agent_key'] == agent_key:
            agent_triggers = agent_info
            break

    # Filter out already processed tasks
    pending_tasks = []
    if agent_triggers:
        for trigger in agent_triggers['triggers']:
            trigger_type = trigger['type']
            item_id = trigger.get('item_id', '')

            # Check if already processed
            if trigger_type == 'approval_request' and item_id:
                if state_tracker.is_approval_processed(item_id):
                    continue

            pending_tasks.append({
                'type': trigger_type,
                'item_id': item_id,
                'item': trigger.get('item', {}),
                'description': _get_task_description(trigger_type, trigger.get('item', {}))
            })

    role_status = parser.parse_role_status(role)

    return {
        'role': role,
        'agent_key': agent_key,
        'pending_tasks': pending_tasks,
        'task_count': len(pending_tasks),
        'role_status': role_status,
        'workspace_path': config['workspace_path'],
        'has_tasks': len(pending_tasks) > 0
    }


def _get_task_description(trigger_type: str, item: Dict[str, Any]) -> str:
    """Generate human-readable task description."""
    if trigger_type == 'approval_request':
        approval = item
        return f"Review and respond to {approval.get('approval_id', 'approval')} from {approval.get('requested_by', 'unknown')}"
    elif trigger_type == 'architecture_review':
        approval = item
        return f"Review architecture design - {approval.get('approval_id', 'approval')}"
    elif trigger_type == 'architecture_approved':
        return "Start implementation planning - Architecture has been approved"
    elif trigger_type == 'requirements_ready':
        return "Start architecture design - Requirements are complete"
    elif trigger_type == 'implementation_ready':
        return "Proceed with implementation - Ready to start development"
    else:
        return f"Handle {trigger_type.replace('_', ' ')}"
