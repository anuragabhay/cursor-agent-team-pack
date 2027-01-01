"""
Tool: get_greenfield_next_step
File-based gates for greenfield initiatives: research doc, plan file, plan cites research.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Optional

_pack_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))

from workspace_config import (  # noqa: E402
    _load_workspace_config_yaml,
    get_workspace_root,
)

MIN_RESEARCH_BYTES = 81


def _resolve_workspace_root(workspace_root_override: Optional[str]) -> Path:
    if workspace_root_override and workspace_root_override.strip():
        p = Path(workspace_root_override).expanduser().resolve()
        if p.exists():
            return p
    return get_workspace_root()


def _research_candidates(workspace_root: Path, slug: str) -> list[Path]:
    return [
        workspace_root / "docs" / f"{slug}-research.md",
        workspace_root / "docs" / "research" / f"{slug}.md",
    ]


def _resolve_research_path(workspace_root: Path, slug: str) -> tuple[bool, Optional[Path]]:
    """
    First candidate that exists with size > MIN_RESEARCH_BYTES wins (satisfied).
    If a file exists but is too small, continue to next candidate.
    """
    for cand in _research_candidates(workspace_root, slug):
        if cand.is_file():
            try:
                if cand.stat().st_size > MIN_RESEARCH_BYTES:
                    return True, cand
            except OSError:
                continue
    return False, None


def _resolve_plan_path(workspace_root: Path, slug: str) -> Optional[Path]:
    """
    First path in priority order that exists on disk.
    Uses the same rules as get_workspace_file_path_for_repo but with explicit workspace_root
    (so workspace_root_override tests and MCP calls stay consistent).
    """
    _, data = _load_workspace_config_yaml()
    data = data or {}
    workspace_file = (data.get("workspace_file") or "PROJECT_WORKSPACE.md").strip("/")
    repos = data.get("repos") or {}

    candidates: list[Path] = []
    seen: set[str] = set()

    def add(p: Path) -> None:
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            candidates.append(p.resolve())

    add(workspace_root / slug / "PROJECT_WORKSPACE.md")
    if slug in repos:
        wf = (repos[slug] or {}).get("workspace_file", "PROJECT_WORKSPACE.md").strip("/")
        add(workspace_root / slug / wf)
    add(workspace_root / workspace_file)

    for c in candidates:
        if c.is_file():
            return c
    return None


def _read_plan_text(plan_path: Optional[Path]) -> str:
    if not plan_path or not plan_path.is_file():
        return ""
    try:
        return plan_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _plan_cites_research(
    plan_text: str,
    research_path: Optional[Path],
    slug: str,
) -> bool:
    """Heuristic: see CONFIG.md."""
    if "Research skipped by user request" in plan_text:
        return True
    if research_path is not None and research_path.name in plan_text:
        return True
    return False


def _build_result(
    *,
    project_slug: str,
    mode: str,
    phase: str,
    required_subagent_type: Optional[str],
    reason: str,
    gates: dict[str, Any],
    delegation_hint: str,
    message: Optional[str] = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "project_slug": project_slug,
        "mode": mode,
        "phase": phase,
        "required_subagent_type": required_subagent_type,
        "reason": reason,
        "gates": gates,
        "delegation_hint": delegation_hint,
    }
    if message is not None:
        out["message"] = message
    return out


def get_greenfield_next_step(
    project_slug: str,
    mode: str = "greenfield",
    workspace_root_override: Optional[str] = None,
) -> dict[str, Any]:
    """
    Determine greenfield pipeline gate: research doc, plan, plan cites research.

    Args:
        project_slug: Kebab-case project folder name (e.g. calendar-app).
        mode: 'greenfield' (default) or 'extension' (case-insensitive).
        workspace_root_override: If set and path exists, use as workspace root (tests).

    Returns:
        Dict with phase, required_subagent_type, gates, delegation_hint, etc.
    """
    slug = (project_slug or "").strip()
    mode_norm = (mode or "greenfield").strip().lower()

    if mode_norm == "extension":
        return _build_result(
            project_slug=slug or project_slug,
            mode="extension",
            phase=None,
            required_subagent_type=None,
            reason="Extension mode: greenfield file gates do not apply.",
            gates={},
            delegation_hint="Follow PROJECT_WORKSPACE.md Next Actions and the existing Implementation Plan.",
            message="Greenfield gates do not apply; follow PROJECT_WORKSPACE.md Next Actions and existing plan.",
        )

    workspace_root = _resolve_workspace_root(workspace_root_override)

    research_ok, research_path = _resolve_research_path(workspace_root, slug)
    plan_path = _resolve_plan_path(workspace_root, slug)
    plan_text = _read_plan_text(plan_path)
    plan_cites = (
        _plan_cites_research(plan_text, research_path, slug) if plan_path else False
    )

    gates: dict[str, Any] = {
        "research_doc_exists": research_ok,
        "research_path": str(research_path) if research_path else None,
        "plan_path": str(plan_path) if plan_path else None,
        "plan_cites_research": plan_cites,
    }

    if not research_ok:
        return _build_result(
            project_slug=slug,
            mode="greenfield",
            phase="research",
            required_subagent_type="researcher",
            reason="Research artifact missing or empty (required: docs/<slug>-research.md or docs/research/<slug>.md, >80 bytes).",
            gates=gates,
            delegation_hint=(
                f"Delegate Researcher to produce a traceable research doc at "
                f"docs/{slug}-research.md or docs/research/{slug}.md (2–3 options, tradeoffs, recommendation)."
            ),
        )

    if not plan_path or not plan_cites:
        return _build_result(
            project_slug=slug,
            mode="greenfield",
            phase="plan",
            required_subagent_type="planner",
            reason=(
                "Implementation plan missing or does not cite the research artifact "
                '(expected citation, "Research skipped by user request", or docs/ + project slug).'
            ),
            gates=gates,
            delegation_hint=(
                f"Delegate Planner to create or update PROJECT_WORKSPACE.md (or {slug}/PROJECT_WORKSPACE.md) "
                f"with an Implementation Plan that cites the research path and summarizes the chosen approach."
            ),
        )

    return _build_result(
        project_slug=slug,
        mode="greenfield",
        phase="implement_ready",
        required_subagent_type="lead-engineer",
        reason="Research and plan gates passed; delegate implementation per plan.",
        gates=gates,
        delegation_hint=(
            "Delegate Lead Engineer to execute the approved Implementation Plan and PROJECT_WORKSPACE.md Next Actions."
        ),
    )
