"""
Trim workspace file sections to configured limits (max_recent_steps, max_plan_items, max_next_actions).
Reads workspace_config.yaml for limits and section headers, loads the workspace file, trims content, writes back.
Parser/MCP can work with the trimmed file.
"""

import re
import yaml
from pathlib import Path
from typing import Optional


def _find_config_path() -> Optional[Path]:
    """Locate workspace_config.yaml (pack root or lib parent)."""
    this_file = Path(__file__).resolve()
    lib_parent = this_file.parent
    pack_root = lib_parent.parent
    for base in (lib_parent, pack_root, pack_root.parent):
        cfg = base / "workspace_config.yaml"
        if cfg.exists():
            return cfg
    return None


def _load_config() -> dict:
    """Load workspace_config.yaml; return dict with workspace, workspace_file, sections."""
    cfg_path = _find_config_path()
    if not cfg_path:
        return {}
    with open(cfg_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


def _resolve_workspace_path(config: dict, workspace_root: Optional[Path] = None) -> Optional[Path]:
    """Resolve path to workspace markdown file."""
    root = workspace_root
    if not root and config.get("workspace_root"):
        root = Path(config["workspace_root"]).resolve()
    if not root:
        # Default: parent of pack root (lib is cursor-agent-team-pack/lib)
        pack_root = Path(__file__).resolve().parent.parent
        root = pack_root.parent
    workspace_file = config.get("workspace_file", "PROJECT_WORKSPACE.md")
    path = root / workspace_file.strip("/")
    return path if path.exists() else None


def _extract_section(content: str, header: str) -> tuple[str, str, str]:
    """Return (before_section, section_content, after_section)."""
    pattern = re.escape(header) + r"\s*\n(.*?)(?=\n## |\Z)"
    match = re.search(pattern, content, re.DOTALL)
    if not match:
        return content, "", ""
    start = match.start()
    end = match.end()
    section_content = match.group(1)
    before = content[: start + len(header) + 1]
    after = content[end:]
    return before, section_content.strip(), after


def _trim_lines_to_last_n(text: str, n: int, line_sep: str = "\n") -> str:
    """Keep last n non-empty logical lines (or items). Splits by double newline or single line."""
    if n <= 0:
        return ""
    parts = [p.strip() for p in text.split(line_sep) if p.strip()]
    if len(parts) <= n:
        return text.strip()
    kept = parts[-n:]
    return line_sep.join(kept)


def _trim_section_content(content: str, limit: int) -> str:
    """Trim section to last `limit` items. Items are blocks separated by blank lines or bullets."""
    if limit <= 0:
        return ""
    # Treat lines starting with - or * or numbered as items; else treat paragraph blocks
    lines = content.split("\n")
    items: list[str] = []
    current: list[str] = []
    for line in lines:
        if line.strip() == "":
            if current:
                items.append("\n".join(current))
                current = []
        elif re.match(r"^[\s]*[-*]\s", line) or re.match(r"^[\s]*\d+[.)]\s", line):
            if current:
                items.append("\n".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        items.append("\n".join(current))
    if len(items) <= limit:
        return content.strip()
    kept = items[-limit:]
    return "\n\n".join(kept)


def trim_workspace(
    workspace_path: Optional[Path] = None,
    workspace_root: Optional[Path] = None,
    dry_run: bool = False,
) -> bool:
    """
    Load workspace config and workspace file; trim Recent Steps, Current Plan, Next Actions to limits; write back.
    Returns True if file was updated (or would be in dry_run).
    """
    config = _load_config()
    if not config:
        return False
    path = workspace_path or _resolve_workspace_path(config, workspace_root)
    if not path or not path.exists():
        return False

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    sections = config.get("sections") or {}
    workspace_limits = config.get("workspace") or {}
    max_recent = int(workspace_limits.get("max_recent_steps", 5))
    max_plan = int(workspace_limits.get("max_plan_items", 10))
    max_next = int(workspace_limits.get("max_next_actions", 3))

    modified = False
    for section_key, header in sections.items():
        if not header or not isinstance(header, str):
            continue
        before, section_content, after = _extract_section(content, header)
        if section_content == "" and after == "" and before == content:
            continue
        if section_key == "recent_steps":
            trimmed = _trim_section_content(section_content, max_recent)
        elif section_key == "current_plan":
            trimmed = _trim_section_content(section_content, max_plan)
        elif section_key == "next_actions":
            trimmed = _trim_section_content(section_content, max_next)
        else:
            continue
        if trimmed != section_content.strip():
            modified = True
            content = before + "\n" + trimmed + "\n" + after

    if modified and not dry_run:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    return modified


if __name__ == "__main__":
    import sys

    dry_run = "--dry-run" in sys.argv
    ok = trim_workspace(dry_run=dry_run)
    sys.exit(0 if ok or not _load_config() else 1)
