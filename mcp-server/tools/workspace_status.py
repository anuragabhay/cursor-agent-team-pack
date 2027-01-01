"""
Tool: get_workspace_status
Returns current workspace state including approvals, blockers, and project status.
"""

import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add pack root and lib to path (pack layout: .../cursor-agent-team-pack/mcp-server/tools, lib at pack root)
_pack_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))

from parser import WorkspaceParser
from workspace_config import load_config


def get_workspace_status(config_path: str = None, repo: Optional[str] = None) -> Dict[str, Any]:
    """
    Get current workspace status.
    
    Args:
        config_path: Path to config.yaml (default: pack config/)
        repo: Optional repo name (e.g. 'weather-app', 'deal-tracker-api'). When provided,
              resolves workspace_path from that repo's config (e.g. weather-app/PROJECT_WORKSPACE.md).
              When None, uses single-workspace behavior (workspace_root/PROJECT_WORKSPACE.md).
    
    Returns:
        Dictionary with workspace status, approvals, blockers, etc.
    """
    config = load_config(config_path, repo=repo)
    
    # Initialize parser
    parser = WorkspaceParser(config['workspace_path'])
    
    # Parse workspace
    parsed_data = parser.parse_all()
    
    # Get project status
    project_status = parsed_data.get('project_status', {})
    
    # Get recent work log
    recent_work_log = parsed_data.get('recent_work_log', [])[:5]
    
    return {
        'workspace_path': config['workspace_path'],
        'project_status': project_status,
        'pending_approvals': parsed_data.get('approval_requests', []),
        'approval_count': len(parsed_data.get('approval_requests', [])),
        'blockers': parsed_data.get('blockers', []),
        'blocker_count': len(parsed_data.get('blockers', [])),
        'recent_work_log': recent_work_log,
        'last_updated': project_status.get('last_updated', ''),
        'current_phase': project_status.get('current_phase', ''),
        'overall_status': project_status.get('overall_status', ''),
        'active_agents': project_status.get('active_agents', ''),
        'next_actions': project_status.get('next_actions', '')
    }

