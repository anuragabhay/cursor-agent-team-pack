"""
Tool: get_workflow_config
Reads workflow.yml, roles.yml, decisions.yml from pack config/.
Uses pack_root (TEAM_PACK_ROOT env, or workspace_root/cursor-agent-team-pack, or workspace_root).
"""

from pathlib import Path
from typing import Any, Optional

import yaml

# Add pack root and lib to path
import sys
_pack_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))


def _get_config_base(workspace_root: Optional[str] = None) -> Path:
    """Resolve pack root and return config directory."""
    from pack_root import get_pack_root
    pack_root = get_pack_root()
    return pack_root / "config"


def get_workflow_config(workspace_root: Optional[str] = None) -> dict[str, Any]:
    """
    Read workflow.yml, roles.yml, decisions.yml from pack config/ and return
    workflow stages, current-stage logic if applicable, and role list with slash commands.

    Args:
        workspace_root: Optional workspace root; pack_root is derived from TEAM_PACK_ROOT or heuristic.

    Returns:
        Dict with workflow (stages), greenfield_pipeline (from workflow.yml when present),
        roles (list with display_name, slash, when_to_use), decisions (rules list),
        error if any file missing/invalid.
    """
    base = _get_config_base(workspace_root)
    result: dict[str, Any] = {
        "workflow": None,
        "stages": [],
        "greenfield_pipeline": [],
        "roles": [],
        "decisions": [],
        "error": None,
    }

    # workflow.yml (optional - provide fallback if missing)
    wf_path = base / "workflow.yml"
    if wf_path.exists():
        try:
            with open(wf_path, "r") as f:
                wf = yaml.safe_load(f)
            result["workflow"] = {"name": wf.get("name"), "description": wf.get("description")}
            stages = wf.get("stages") or {}
            result["stages"] = [
                {
                    "id": s.get("id"),
                    "name": s.get("name"),
                    "description": s.get("description"),
                    "next": s.get("next"),
                    "roles": s.get("roles", []),
                    "parallel_ok": s.get("parallel_ok", []),
                }
                for s in stages.values()
            ]
            gfp = wf.get("greenfield_pipeline") or []
            if isinstance(gfp, list):
                result["greenfield_pipeline"] = [
                    {
                        "id": item.get("id"),
                        "order": item.get("order"),
                        "subagent": item.get("subagent"),
                        "description": item.get("description"),
                    }
                    for item in gfp
                    if isinstance(item, dict)
                ]
        except Exception as e:
            result["error"] = f"workflow.yml: {e}"
            return result
    else:
        # workflow.yml optional - use minimal default
        result["workflow"] = {"name": "dev", "description": "Development"}
        result["stages"] = [{"id": "dev", "name": "Development", "roles": [], "parallel_ok": []}]

    # roles.yml
    roles_path = base / "roles.yml"
    if roles_path.exists():
        try:
            with open(roles_path, "r") as f:
                roles_data = yaml.safe_load(f)
            roles_dict = roles_data.get("roles") or {}
            result["roles"] = [
                {
                    "id": rid,
                    "display_name": r.get("display_name"),
                    "slash": r.get("slash"),
                    "when_to_use": r.get("when_to_use"),
                    "concurrency_max": r.get("concurrency_max"),
                    "parallel_ok": r.get("parallel_ok"),
                }
                for rid, r in roles_dict.items()
            ]
        except Exception as e:
            result["error"] = result["error"] or f"roles.yml: {e}"
    else:
        result["error"] = (result["error"] or "") + "; roles.yml not found"

    # decisions.yml (optional)
    dec_path = base / "decisions.yml"
    if dec_path.exists():
        try:
            with open(dec_path, "r") as f:
                dec_data = yaml.safe_load(f)
            result["decisions"] = dec_data.get("rules") or []
        except Exception as e:
            result["error"] = (result["error"] or "") + f"; decisions.yml: {e}"

    return result
