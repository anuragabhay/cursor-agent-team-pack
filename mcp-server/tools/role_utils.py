"""
Shared role resolution for MCP tools.
Loads config/roles.yml from pack or workspace; maps display names to keys.
Only roles defined in config/roles.yml are supported.
"""

import yaml
from pathlib import Path
from typing import Optional


def _pack_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent


def _workspace_root() -> Path:
    try:
        from workspace_config import get_workspace_root
        return get_workspace_root()
    except ImportError:
        return _pack_root()


def load_roles_yml() -> dict:
    """Load config/roles.yml from workspace root or pack root."""
    root = _workspace_root()
    pack = _pack_root()
    for base in (root, pack):
        path = base / "config" / "roles.yml"
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f) or {}
            except (OSError, yaml.YAMLError):
                pass
    return {}


def build_role_to_agent_key(roles_data: dict) -> dict:
    """
    Build mapping: display_name -> agent_key (snake_case for router/config).
    Only entries from config/roles.yml are included.
    """
    roles = (roles_data or {}).get("roles", {})
    out = {}
    for key, cfg in roles.items():
        if not isinstance(cfg, dict):
            continue
        display_name = (cfg.get("display_name") or "").strip()
        if display_name:
            agent_key = key.replace("-", "_")
            out[display_name] = agent_key
    if "Lead Engineer" not in out:
        out["Lead Engineer"] = "lead_engineer"
    if "Junior Engineer 1" not in out:
        out["Junior Engineer 1"] = "junior_engineer_1"
    if "Junior Engineer 2" not in out:
        out["Junior Engineer 2"] = "junior_engineer_2"
    if "CEO" not in out:
        out["CEO"] = "ceo"
    return out


def resolve_agent_key_for_config(role: str, agents_config: dict, config_path: str = None) -> Optional[str]:
    """
    Resolve role (display name from roles.yml) to agent_key for use with config['agents'] and router.
    Only roles defined in config/roles.yml are supported. Returns None if role is not in roles.yml.
    """
    roles_data = load_roles_yml()
    role_to_key = build_role_to_agent_key(roles_data)
    agent_key = role_to_key.get(role.strip())
    if not agent_key:
        key_candidate = role.strip().lower().replace(" ", "-").replace("_", "-")
        roles = (roles_data or {}).get("roles", {})
        if key_candidate in roles:
            agent_key = key_candidate.replace("-", "_")
        else:
            return None
    return agent_key
