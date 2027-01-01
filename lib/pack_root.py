"""
Pack root resolution for cursor-agent-team-pack.
Resolves the directory containing lib/, config/, prompts/, state/, etc.
"""
import os
import yaml
from pathlib import Path
from typing import Optional


def _get_workspace_root_for_pack() -> Path:
    """Resolve workspace root without importing workspace_config (avoids circular import)."""
    env_root = os.environ.get("WORKSPACE_PATH") or os.environ.get("WORKSPACE_ROOT")
    if env_root and env_root.strip():
        p = Path(env_root).resolve()
        if p.exists():
            return p

    this_file = Path(__file__).resolve()
    lib_parent = this_file.parent
    pack_root_candidate = lib_parent.parent

    for base in (lib_parent, pack_root_candidate, pack_root_candidate.parent):
        cfg = base / "workspace_config.yaml"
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

    return pack_root_candidate.parent


def get_pack_root() -> Path:
    """
    Resolve the pack root (cursor-agent-team-pack directory).

    Priority:
    1. TEAM_PACK_ROOT env var (if set and path exists)
    2. workspace_root / "cursor-agent-team-pack" exists -> use it
    3. Else: use workspace_root (pack is the workspace root)

    workspace_root is derived from: WORKSPACE_ROOT/WORKSPACE_PATH env,
    workspace_config.yaml workspace_root, or parent of pack.
    """
    env_root = os.environ.get("TEAM_PACK_ROOT")
    if env_root and env_root.strip():
        p = Path(env_root).resolve()
        if p.exists():
            return p

    workspace_root = _get_workspace_root_for_pack()
    pack_subdir = workspace_root / "cursor-agent-team-pack"
    if pack_subdir.exists() and pack_subdir.is_dir():
        return pack_subdir

    return workspace_root
