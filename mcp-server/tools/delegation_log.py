"""
Tool: record_delegation — append one JSON line to state/delegation_log.jsonl for audit trail.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

_PROMPT_MAX = 500


def _pack_root() -> Path:
    """Pack root: cursor-agent-team-pack (parent of mcp-server)."""
    return Path(__file__).resolve().parent.parent.parent


def record_delegation(
    subagent_type: str,
    prompt_summary: str,
    workspace_root: Optional[str] = None,
) -> dict[str, Any]:
    """
    Append a delegation record as one JSON line to state/delegation_log.jsonl.

    Args:
        subagent_type: Subagent role key (e.g. lead-engineer).
        prompt_summary: Short summary of the delegation prompt (max ~500 chars).
        workspace_root: Optional workspace root for context in the log line.

    Returns:
        {"ok": true, "logged": true} on success, or {"ok": false, "error": ...}.
    """
    if not (subagent_type or "").strip():
        return {"ok": False, "logged": False, "error": "subagent_type is required"}
    summary = (prompt_summary or "").strip()
    if len(summary) > _PROMPT_MAX:
        summary = summary[: _PROMPT_MAX - 3] + "..."

    pack = _pack_root()
    state_dir = pack / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    log_path = state_dir / "delegation_log.jsonl"

    line = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "subagent_type": subagent_type.strip(),
        "prompt_summary": summary,
    }
    if workspace_root and str(workspace_root).strip():
        line["workspace_root"] = str(workspace_root).strip()

    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    except OSError as e:
        return {"ok": False, "logged": False, "error": str(e)}

    return {"ok": True, "logged": True}
