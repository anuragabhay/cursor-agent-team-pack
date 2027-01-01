"""
Stop-hook helper: resolve project slug and format greenfield gate prefix for follow-up injection.
Uses the same file gates as MCP get_greenfield_next_step.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Optional


def _load_workspace_config_data(workspace_root: Path) -> dict:
    """Load workspace_config.yaml from workspace_root or parent (monorepo)."""
    try:
        import yaml
    except ImportError:
        return {}
    for base in (workspace_root, workspace_root.parent):
        cfg = base / "workspace_config.yaml"
        if cfg.exists():
            try:
                with open(cfg, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f) or {}
            except (OSError, yaml.YAMLError):
                pass
    return {}


def resolve_project_slug(workspace_root: Path, transcript: str) -> Optional[str]:
    """
    Resolve greenfield project slug (repo folder name under workspace_root).
    Order: env GREENFIELD_PROJECT_SLUG, .cursor/orchestration_context.json,
    transcript token project-slug:foo, repos key matching transcript words, single repos key.
    """
    env_slug = (os.environ.get("GREENFIELD_PROJECT_SLUG") or "").strip().lower()
    if env_slug:
        return env_slug

    ctx_path = workspace_root / ".cursor" / "orchestration_context.json"
    if ctx_path.is_file():
        try:
            data = json.loads(ctx_path.read_text(encoding="utf-8"))
            s = (data.get("project_slug") or data.get("slug") or "").strip().lower()
            if s:
                return s
        except (OSError, json.JSONDecodeError, TypeError):
            pass

    recent = transcript[-8000:] if len(transcript) > 8000 else transcript
    if m := re.search(r"project-slug:\s*([\w-]+)", recent, re.IGNORECASE):
        return m.group(1).strip().lower()

    data = _load_workspace_config_data(workspace_root)
    repos = data.get("repos") or {}
    if isinstance(repos, dict) and repos:
        tl = recent.lower()
        best = None
        best_len = 0
        for key in repos:
            k = str(key).strip().lower()
            if not k:
                continue
            if k in tl or k.replace("-", " ") in tl:
                if len(k) > best_len:
                    best = k
                    best_len = len(k)
        if best:
            return best
        if len(repos) == 1:
            return next(iter(repos.keys())).strip().lower()

    # Last resort: explicit kebab slug in transcript (e.g. calendar-app)
    recent_l = recent.lower()
    for m in re.finditer(r"\b([a-z][a-z0-9]*(?:-[a-z0-9]+)+-app)\b", recent_l):
        return m.group(1)

    return None


def gate_prefix_for_followup(pack_root: Path, workspace_root: Path, transcript: str) -> str:
    """
    Returns text to prepend to orchestrator followup_message with mandatory next subagent from gates.
    Empty string if slug unknown or import fails.
    """
    slug = resolve_project_slug(workspace_root, transcript)
    if not slug:
        return ""

    mcp_dir = pack_root / "mcp-server"
    if not mcp_dir.is_dir():
        return ""

    # Import greenfield_gate from mcp-server (adds pack lib to path inside that module)
    import sys

    if str(mcp_dir) not in sys.path:
        sys.path.insert(0, str(mcp_dir))
    try:
        from tools.greenfield_gate import get_greenfield_next_step
    except ImportError:
        return ""

    try:
        out = get_greenfield_next_step(
            project_slug=slug,
            mode="greenfield",
            workspace_root_override=str(workspace_root),
        )
    except Exception:
        return ""

    if out.get("mode") == "extension":
        return ""

    req = out.get("required_subagent_type")
    if not req:
        return ""

    return (
        "[HOOK_GREENFIELD_GATE] "
        f"project_slug={slug} phase={out.get('phase')} "
        f"NEXT_TASK_ONLY subagent={req}. "
        f"{out.get('reason', '')} "
        "Call MCP get_greenfield_next_step to verify. "
        "Orchestrator must NOT choose stack or design patterns in prompts—Researcher and Planner own those. "
        f"Hint: {out.get('delegation_hint', '')}\n\n"
    )
