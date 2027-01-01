"""
Tool: get_my_role_tasks
Gets all tasks for a specific role from the workspace.
Only roles defined in config/roles.yml are supported (by display_name).
"""

import sys
from pathlib import Path
from typing import Dict, Any, List

# Add pack root and lib to path (pack layout: .../cursor-agent-team-pack/mcp-server/tools, lib at pack root)
_pack_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))

from parser import WorkspaceParser
from workspace_config import load_config
from tools.role_utils import resolve_agent_key_for_config


def get_my_role_tasks(role: str, config_path: str = None) -> Dict[str, Any]:
    """
    Get all tasks for a specific role from the workspace.
    Only roles defined in config/roles.yml are supported (by display_name, e.g. Designer, Tech Approver, Lead Engineer).

    Args:
        role: Role display name from config/roles.yml (e.g. "Designer", "Tech Approver", "Lead Engineer").
        config_path: Path to config.yaml (default: pack config/)

    Returns:
        Dictionary with all tasks, status, dependencies, and blockers
    """
    config = load_config(config_path)
    if not resolve_agent_key_for_config(role, config.get("agents", {}), config_path):
        return {
            "role": role,
            "current_status": "",
            "last_updated": "",
            "tasks": [],
            "task_count": 0,
            "blockers": "",
            "next_action": "",
            "workspace_path": config.get("workspace_path", ""),
            "error": f"Role '{role}' is not defined in config/roles.yml. Only roles from config/roles.yml are supported.",
        }

    parser = WorkspaceParser(config['workspace_path'])
    
    # Get role status
    role_status = parser.parse_role_status(role)
    
    # Parse tasks from role section
    tasks = []
    if 'tasks' in role_status:
        for task_line in role_status.get('tasks', []):
            # Parse task line format: - [x] Task description (✅ date) or - [ ] Task description
            if task_line.strip().startswith('- ['):
                # Extract status and description
                if '[x]' in task_line or '✅' in task_line:
                    status = 'completed'
                elif '🟡' in task_line:
                    status = 'in_progress'
                elif '⏳' in task_line or '⏸️' in task_line:
                    status = 'pending'
                elif '🔄' in task_line:
                    status = 'pending_approval'
                else:
                    status = 'pending'
                
                # Extract description
                description = task_line.split(']', 1)[1].strip() if ']' in task_line else task_line.strip()
                tasks.append({
                    'description': description,
                    'status': status,
                    'raw': task_line.strip()
                })
    
    return {
        'role': role,
        'current_status': role_status.get('current_status', ''),
        'last_updated': role_status.get('last_updated', ''),
        'tasks': tasks,
        'task_count': len(tasks),
        'blockers': role_status.get('blockers', 'None'),
        'next_action': role_status.get('next_action', ''),
        'workspace_path': config['workspace_path']
    }

