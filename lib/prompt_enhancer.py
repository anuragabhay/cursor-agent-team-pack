"""
Prompt enhancer for orchestration followup messages.
Uses pack_root for config paths. Pass-through implementation by default.
"""


def enhance(followup: str, context: dict) -> str:
    """
    Enhance a followup message with optional context.

    Args:
        followup: The raw followup text (e.g. delegation command or run-cycle prompt).
        context: Dict with workspace_root, role, stage, etc.

    Returns:
        Enhanced followup string. Default: pass-through.
    """
    return followup
