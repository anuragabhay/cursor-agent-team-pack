"""
Workspace path resolution for platform-agnostic agent automation.
Set WORKSPACE_ROOT or WORKSPACE_PATH via env; or use workspace_config.yaml (workspace_root, workspace file path).
Config and state paths use pack_root (TEAM_PACK_ROOT env, or workspace_root/cursor-agent-team-pack, or workspace_root).
"""
import os
import yaml
from pathlib import Path
from typing import Optional


def get_workspace_root() -> Path:
    """
    Resolve workspace root (directory containing PROJECT_WORKSPACE.md).
    Priority: WORKSPACE_ROOT env -> WORKSPACE_PATH env -> workspace_config.yaml workspace_root -> parent of this file.
    """
    # 1. Environment variable (WORKSPACE_PATH or WORKSPACE_ROOT)
    env_root = os.environ.get("WORKSPACE_PATH") or os.environ.get("WORKSPACE_ROOT")
    if env_root and env_root.strip():
        p = Path(env_root).resolve()
        if p.exists():
            return p

    # 2. workspace_config.yaml (next to this file or in pack root parent)
    this_file = Path(__file__).resolve()
    lib_parent = this_file.parent  # lib/
    pack_root = lib_parent.parent  # cursor-agent-team-pack
    config_paths = [
        lib_parent / "workspace_config.yaml",
        pack_root / "workspace_config.yaml",
        pack_root.parent / "workspace_config.yaml",
    ]
    for cfg in config_paths:
        if cfg.exists():
            try:
                with open(cfg, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                root = (data or {}).get("workspace_root")
                if root:
                    p = Path(root).resolve()
                    if p.exists():
                        return p
            except (OSError, yaml.YAMLError):
                pass

    # 3. Default: parent of pack root (when lib is inside cursor-agent-team-pack/lib)
    return pack_root.parent


def _load_workspace_config_yaml() -> tuple[Optional[Path], dict]:
    """Load workspace_config.yaml; return (config_path, data). Used for workspace_file and limits."""
    this_file = Path(__file__).resolve()
    lib_parent = this_file.parent
    pack_root = lib_parent.parent
    for base in (lib_parent, pack_root, pack_root.parent):
        cfg = base / "workspace_config.yaml"
        if cfg.exists():
            try:
                with open(cfg, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                return cfg, data
            except (OSError, yaml.YAMLError):
                pass
    return None, {}


def get_workspace_file_path(repo: Optional[str] = None) -> Path:
    """
    Path to the workspace markdown file. Uses workspace_config.yaml workspace_file when present,
    else PROJECT_WORKSPACE.md in get_workspace_root().

    When repo is provided and repos config exists for that repo, returns workspace_root/repo/workspace_file.
    Falls back to workspace_root/workspace_file when repo is None or not in repos.
    """
    if repo:
        return get_workspace_file_path_for_repo(repo)
    _, data = _load_workspace_config_yaml()
    workspace_file = (data or {}).get("workspace_file", "PROJECT_WORKSPACE.md")
    root = get_workspace_root()
    return root / workspace_file.strip("/")


def get_workspace_file_path_for_repo(repo: str) -> Path:
    """
    Resolve workspace file path for a given repo.

    If repos config exists and contains the repo, returns workspace_root/repo/workspace_file.
    Otherwise falls back to get_workspace_file_path() (single-workspace behavior).
    """
    _, data = _load_workspace_config_yaml()
    repos = (data or {}).get("repos") or {}
    if repo in repos:
        repo_cfg = repos[repo]
        workspace_file = (repo_cfg or {}).get("workspace_file", "PROJECT_WORKSPACE.md")
        root = get_workspace_root()
        return (root / repo / workspace_file.strip("/")).resolve()
    return get_workspace_file_path(None)


def get_workspace_limits() -> dict:
    """
    From workspace_config.yaml: workspace.max_recent_steps, max_plan_items, max_next_actions and sections.
    Empty dict if not found. Use for trimming (e.g. lib/workspace_trim.py).
    """
    _, data = _load_workspace_config_yaml()
    data = data or {}
    return {
        "workspace": data.get("workspace", {}),
        "sections": data.get("sections", {}),
        "workspace_file": data.get("workspace_file", "PROJECT_WORKSPACE.md"),
    }


def load_config(config_path: str = None, repo: Optional[str] = None) -> dict:
    """
    Load config with workspace_path and pack-based paths resolved.
    config_path: optional path to config.yaml; defaults use pack_root for state, prompts.
    repo: optional repo name; when set, workspace_path is resolved via get_workspace_file_path_for_repo(repo).
    """
    root = get_workspace_root()
    from pack_root import get_pack_root
    pack_root = get_pack_root()

    cfg_path = Path(config_path) if config_path else pack_root / "config" / "config.yaml"
    if not cfg_path.exists():
        cfg_path = pack_root / "config.yaml"

    state_dir = pack_root / "state"
    prompts_dir = pack_root / "prompts"

    workspace_path_resolved = str(get_workspace_file_path(repo))

    if not cfg_path.exists():
        return {
            "workspace_path": workspace_path_resolved,
            "workspace_root": str(root),
            "poll_interval": 30,
            "prompt_dir": str(prompts_dir),
            "state_db": str(state_dir / "state.db"),
            "json_backup": str(state_dir / "state_backup.json"),
            "agents": {},
            "_config_path": str(pack_root / "config" / "config.yaml"),
        }

    with open(cfg_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    # Resolve workspace_path: use repo-specific path when repo provided, else fall back to config
    if repo is not None:
        workspace_path = workspace_path_resolved
    else:
        workspace_path = data.get("workspace_path", "PROJECT_WORKSPACE.md")
        if not Path(workspace_path).is_absolute():
            workspace_path = str(root / workspace_path.lstrip("/"))

    prompt_dir_raw = data.get("prompt_dir")
    if prompt_dir_raw and Path(prompt_dir_raw).is_absolute():
        prompt_dir = prompt_dir_raw
    else:
        prompt_dir = str(prompts_dir)

    state_db_raw = data.get("state_db")
    if state_db_raw and Path(state_db_raw).is_absolute():
        state_db = state_db_raw
    else:
        state_db = str(state_dir / "state.db")

    json_backup_raw = data.get("json_backup")
    if json_backup_raw and Path(json_backup_raw).is_absolute():
        json_backup = json_backup_raw
    else:
        json_backup = str(state_dir / "state_backup.json")

    result = {
        "workspace_path": workspace_path,
        "workspace_root": str(root),
        "poll_interval": data.get("poll_interval", 30),
        "prompt_dir": prompt_dir,
        "state_db": state_db,
        "json_backup": json_backup,
        "agents": data.get("agents", {}),
        "_config_path": str(cfg_path),
        **{k: v for k, v in data.items() if k not in ("workspace_path", "workspace_root", "poll_interval", "prompt_dir", "state_db", "json_backup", "agents")},
    }
    return result
