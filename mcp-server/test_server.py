#!/usr/bin/env python3
"""
Test script to verify MCP server can start without errors.
Runnable as: python test_server.py (script) or pytest test_server.py -v (pytest)
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_mcp_sdk_imports():
    """Test MCP SDK can be imported."""
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent


def test_tool_imports():
    """Test all tools can be imported."""
    from tools.task_checker import check_my_pending_tasks
    from tools.workspace_status import get_workspace_status
    from tools.workspace_section import get_workspace_section
    from tools.task_complete import mark_task_complete
    from tools.role_tasks import get_my_role_tasks
    from tools.delegation_log import record_delegation
    from tools.greenfield_gate import get_greenfield_next_step


def test_server_initialization():
    """Test server can be initialized."""
    from mcp.server import Server
    server = Server("agent-automation")
    assert server is not None


def test_tool_execution():
    """Test tool execution (check_my_pending_tasks)."""
    from tools.task_checker import check_my_pending_tasks
    result = check_my_pending_tasks("Lead Engineer")
    assert isinstance(result, dict)
    assert "task_count" in result


def test_record_delegation(tmp_path, monkeypatch):
    """Test record_delegation appends log line under pack state/."""
    import json
    from tools import delegation_log

    monkeypatch.setattr(delegation_log, "_pack_root", lambda: tmp_path)

    result = delegation_log.record_delegation(
        subagent_type="lead-engineer",
        prompt_summary="Test delegation log entry",
        workspace_root="/tmp/test-ws",
    )
    assert result.get("ok") is True
    assert result.get("logged") is True

    log_path = tmp_path / "state" / "delegation_log.jsonl"
    assert log_path.exists()
    last_line = log_path.read_text(encoding="utf-8").strip().splitlines()[-1]
    data = json.loads(last_line)
    assert data["subagent_type"] == "lead-engineer"
    assert "Test delegation" in data["prompt_summary"]


if __name__ == "__main__":
    try:
        print("Testing MCP SDK import...")
        from mcp.server import Server
        from mcp.server.stdio import stdio_server
        from mcp.types import Tool, TextContent
        print("✓ MCP SDK imports OK")

        print("Testing tool imports...")
        from tools.task_checker import check_my_pending_tasks
        from tools.workspace_status import get_workspace_status
        from tools.workspace_section import get_workspace_section
        from tools.task_complete import mark_task_complete
        from tools.role_tasks import get_my_role_tasks
        print("✓ Tool imports OK")

        print("Testing server initialization...")
        server = Server("agent-automation")
        print("✓ Server initialization OK")

        print("Testing tool execution...")
        result = check_my_pending_tasks("Lead Engineer")
        print(f"✓ Tool execution OK (found {result.get('task_count', 0)} tasks)")

        print("\n✅ All tests passed! MCP server is ready.")
        sys.exit(0)

    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("\nPlease install dependencies:")
        print("  cd cursor-agent-team-pack/mcp-server")
        print("  source venv/bin/activate")
        print("  pip install -r requirements.txt")
        sys.exit(1)

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

