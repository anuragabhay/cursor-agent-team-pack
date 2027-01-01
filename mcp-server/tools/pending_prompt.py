"""
Tool: get_pending_orchestrator_prompt
Reads the pending orchestrator run-cycle prompt written by the stop hook when a subagent chat stops.
Returns the prompt and clears the file. Path: {pack_root}/state/orchestrator_pending_prompt.txt.
"""

from pathlib import Path
from typing import Dict, Any

# Add pack root and lib to path (pack layout: .../cursor-agent-team-pack/mcp-server/tools, lib at pack root)
import sys
_pack_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_pack_root / "lib"))
sys.path.insert(0, str(_pack_root))

from pack_root import get_pack_root


def get_pending_orchestrator_prompt(config_path: str = None) -> Dict[str, Any]:
    """
    Read and clear the pending orchestrator prompt file (written by stop hook when subagent stops).

    Returns:
        {"prompt": "<content>"} if file existed and had content, else {"prompt": ""}.
    """
    pack_root = get_pack_root()
    pending_file = pack_root / "state" / "orchestrator_pending_prompt.txt"
    if not pending_file.exists():
        return {"prompt": ""}
    try:
        prompt = pending_file.read_text(encoding="utf-8").strip()
        pending_file.unlink()
    except OSError:
        return {"prompt": ""}
    return {"prompt": prompt}
