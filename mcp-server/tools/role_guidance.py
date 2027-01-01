"""
Tool: get_role_guidance
Returns role guidance from .cursor/skills/<role>/SKILL.md or .cursor/agents/<role>.md.
Only roles defined in config/roles.yml are supported (by display_name or key).
"""

import yaml
from pathlib import Path
from typing import Optional

def _workspace_root() -> Path:
    """Resolve workspace root via workspace_config (WORKSPACE_ROOT env or workspace_config.yaml)."""
    try:
        from workspace_config import get_workspace_root
        return get_workspace_root()
    except ImportError:
        return Path(__file__).resolve().parent.parent.parent


def _pack_root() -> Path:
    """Pack root: cursor-agent-team-pack (parent of mcp-server)."""
    return Path(__file__).resolve().parent.parent.parent


def _load_roles_yml() -> dict:
    """Load config/roles.yml from pack root. Return {roles: {key: {display_name, ...}}}."""
    pack = _pack_root()
    path = pack / "config" / "roles.yml"
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            return data
        except (OSError, yaml.YAMLError):
            pass
    return {}


def _display_name_to_key(role: str, roles_data: dict) -> Optional[str]:
    """Resolve display name to roles.yml key (e.g. Designer -> designer). Only roles in roles.yml are supported."""
    roles = (roles_data or {}).get("roles", {})
    role_stripped = role.strip()
    for key, cfg in roles.items():
        if isinstance(cfg, dict) and (cfg.get("display_name") or "").strip() == role_stripped:
            return key
    # Try role as key (e.g. "lead-engineer" or "junior-engineer-1")
    key_candidate = role_stripped.lower().replace(" ", "-")
    if key_candidate in roles:
        return key_candidate
    return None


def get_role_guidance(role: str, workspace_root: Optional[str] = None) -> dict:
    """
    Get guidance for a role by reading .cursor/skills/<role-dir>/SKILL.md or .cursor/agents/<role>.md.
    Only roles defined in config/roles.yml are supported (by display_name or key).
    If role is not in roles.yml, returns an error.

    Args:
        role: Role display name or key from config/roles.yml (e.g. "Lead Engineer", "Designer", "tech-approver").
        workspace_root: Workspace root path; defaults to config workspace_path parent or pack parent.

    Returns:
        Dict with keys: role, content (str or summary), source (file path), error (if any).
    """
    roles_data = _load_roles_yml()
    role_stripped = role.strip()

    role_key = _display_name_to_key(role_stripped, roles_data)
    if not role_key:
        return {
            "role": role,
            "content": None,
            "source": None,
            "error": f"Role '{role}' is not defined in config/roles.yml. Only roles from config/roles.yml are supported.",
        }

    # Use pack_root for .cursor/agents and .cursor/skills (pack is standalone)
    pack = _pack_root()
    skills_dir = pack / ".cursor" / "skills"
    agents_dir = pack / ".cursor" / "agents"

    skill_path = skills_dir / role_key / "SKILL.md"
    agent_path = agents_dir / f"{role_key}.md"

    for path in (skill_path, agent_path):
        if path.exists():
            try:
                content = path.read_text(encoding="utf-8", errors="replace").strip()
                return {
                    "role": role,
                    "content": content[:4000] if len(content) > 4000 else content,
                    "source": str(path),
                    "error": None,
                }
            except OSError as e:
                return {
                    "role": role,
                    "content": None,
                    "source": str(path),
                    "error": str(e),
                }

    return {
        "role": role,
        "content": None,
        "source": None,
        "error": f"No role file found for '{role}' (key: {role_key}). Tried {skill_path}, {agent_path}.",
    }


def list_roles(workspace_root: Optional[str] = None) -> list:
    """
    Return list of role names and one-line "when to use" from config/roles.yml.
    Uses display_name from roles.yml. Only roles defined in config/roles.yml are returned.
    """
    pack = _pack_root()
    roles_data = None
    path = pack / "config" / "roles.yml"
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                roles_data = yaml.safe_load(f) or {}
        except (OSError, yaml.YAMLError):
            pass

    if roles_data and roles_data.get("roles"):
        result = []
        for key, cfg in roles_data["roles"].items():
            if not isinstance(cfg, dict):
                continue
            display_name = (cfg.get("display_name") or "").strip()
            when_to_use = (cfg.get("when_to_use") or "—").strip()
            if display_name:
                result.append({"role": display_name, "when_to_use": when_to_use})
        if result:
            return result

    # Fallback when roles.yml is missing
    fallback = [
        ("Lead Engineer", "Part 1 of dev split; core implementation, config, venv, main tests"),
        ("Junior Engineer 1", "Part 2 of dev split; implementation, tests, docs, work log, commit/push"),
        ("Junior Engineer 2", "Part 3 of dev split; implementation, tests, docs, work log, commit/push"),
        ("Reviewer", "Code review, quality review"),
        ("QA Reviewer", "QA-focused review"),
        ("UI Reviewer", "UI/UX review"),
        ("Tester", "Test execution, test plans, QA"),
        ("Designer", "Design, how to implement, architecture validation"),
        ("Planner", "Task breakdown, acceptance criteria, scope"),
        ("Researcher", "Compare 2–3 approaches, greenfield research artifact before Planner locks stack"),
        ("Tech Approver", "Technology, architecture approval"),
        ("Cost Analyst", "Cost tracking and analysis only"),
    ]
    return [{"role": name, "when_to_use": desc} for name, desc in fallback]
