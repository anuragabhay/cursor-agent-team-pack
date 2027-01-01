"""
Tool: get_workspace_section
Returns only relevant sections of PROJECT_WORKSPACE.md instead of full file.
Use for token efficiency when agents need specific context.
"""

import re
from pathlib import Path
from typing import Dict, Any, Optional

# Add pack root and lib to path
_pack_root = Path(__file__).resolve().parent.parent.parent
import sys
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))

from workspace_config import load_config


# Section header patterns (match ## Header)
SECTION_MAP = {
    "dashboard": r"## 📊 Project Status Dashboard",
    "next_actions": r"## ▶️ Next Actions",
    "work_log": r"## 📝 Work Log \(Latest First\)",
    "plan": r"## 📋 Current Plan",
    "recent_steps": r"## 📝 Recent Steps",
    "approvals": r"## ✅ Approval Requests & Responses",
    "blockers": r"## ⚠️ Blockers & Issues",
}


def _extract_section(content: str, start_pattern: str, next_section_pattern: str = r"\n## ") -> Optional[str]:
    """Extract content between start_pattern and next ## header or EOF."""
    start = re.search(start_pattern, content)
    if not start:
        return None
    start_pos = start.end()
    rest = content[start_pos:]
    next_match = re.search(next_section_pattern, rest)
    end_pos = next_match.start() if next_match else len(rest)
    return rest[:end_pos].strip()


def _extract_work_log_entries(content: str, limit: int) -> str:
    """Extract up to `limit` work log entries (### [timestamp] [role] [task] [status])."""
    work_log_match = re.search(
        r"## 📝 Work Log \(Latest First\)\s*\n(.*?)(?=\n## |\Z)",
        content,
        re.DOTALL,
    )
    if not work_log_match:
        return ""
    section = work_log_match.group(1)
    # Split by ### [ to get individual entries; first part may be empty
    parts = re.split(r"\n(?=### \[)", section)
    parts = [p.strip() for p in parts if p.strip() and "### [" in p]
    limited = parts[:limit]
    return "\n\n".join(limited) if limited else ""


def get_workspace_section(
    section: str,
    work_log_entries: int = 5,
    repo: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Get specific sections of PROJECT_WORKSPACE.md.

    Args:
        section: One of "dashboard", "next_actions", "work_log", "plan",
                 "recent_steps", "approvals", "blockers", or "all".
        work_log_entries: Max work log entries when section is "work_log" or "all" (default 5).
        repo: Optional repo name for multi-repo workspace.

    Returns:
        Dict with "section", "content", and optionally "work_log_entries" count.
    """
    config = load_config(repo=repo)
    workspace_path = Path(config["workspace_path"])

    if not workspace_path.exists():
        return {
            "error": f"Workspace file not found: {workspace_path}",
            "section": section,
            "content": "",
        }

    with open(workspace_path, "r", encoding="utf-8") as f:
        content = f.read()

    section_lower = section.lower().strip()

    if section_lower == "all":
        result = {}
        for key, pattern in SECTION_MAP.items():
            if key == "work_log":
                result[key] = _extract_work_log_entries(content, work_log_entries)
            else:
                extracted = _extract_section(content, pattern)
                result[key] = extracted or ""
        return {
            "section": "all",
            "content": result,
            "work_log_entries": work_log_entries,
        }

    if section_lower not in SECTION_MAP:
        return {
            "error": f"Unknown section: {section}. Use: dashboard, next_actions, work_log, plan, recent_steps, approvals, blockers, all",
            "section": section,
            "content": "",
        }

    pattern = SECTION_MAP[section_lower]
    if section_lower == "work_log":
        extracted = _extract_work_log_entries(content, work_log_entries)
    else:
        extracted = _extract_section(content, pattern) or ""

    return {
        "section": section_lower,
        "content": extracted,
        "work_log_entries": work_log_entries if section_lower == "work_log" else None,
    }
