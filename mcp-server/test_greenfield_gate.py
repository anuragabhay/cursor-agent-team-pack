"""Tests for get_greenfield_next_step (tmp_path workspaces)."""

import sys
from pathlib import Path

# mcp-server on path for `tools.*`
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tools.greenfield_gate import get_greenfield_next_step  # noqa: E402


def _big_research_text() -> str:
    return "# Research\n\n" + ("x" * 81)


def test_extension_mode_skips_gates():
    r = get_greenfield_next_step("my-app", mode="EXTENSION")
    assert r["mode"] == "extension"
    assert r["phase"] is None
    assert r["required_subagent_type"] is None
    assert r["gates"] == {}
    assert "Greenfield gates do not apply" in r["message"]


def test_empty_workspace_is_researcher(tmp_path):
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["phase"] == "research"
    assert r["required_subagent_type"] == "researcher"
    assert r["gates"]["research_doc_exists"] is False
    assert r["gates"]["plan_path"] is None


def test_research_without_plan_is_planner(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "calendar-app-research.md").write_text(_big_research_text(), encoding="utf-8")
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["phase"] == "plan"
    assert r["required_subagent_type"] == "planner"
    assert r["gates"]["research_doc_exists"] is True
    assert r["gates"]["plan_path"] is None


def test_research_alternate_path_docs_research(tmp_path):
    (tmp_path / "docs" / "research").mkdir(parents=True)
    (tmp_path / "docs" / "research" / "calendar-app.md").write_text(_big_research_text(), encoding="utf-8")
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["gates"]["research_doc_exists"] is True
    assert r["phase"] == "plan"


def test_implement_ready_when_plan_cites_basename(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "calendar-app-research.md").write_text(_big_research_text(), encoding="utf-8")
    (tmp_path / "PROJECT_WORKSPACE.md").write_text(
        "Plan cites calendar-app-research.md and phases.\n",
        encoding="utf-8",
    )
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["phase"] == "implement_ready"
    assert r["required_subagent_type"] == "lead-engineer"
    assert r["gates"]["plan_cites_research"] is True


def test_implement_ready_when_research_skipped_string_in_plan(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "calendar-app-research.md").write_text(_big_research_text(), encoding="utf-8")
    (tmp_path / "PROJECT_WORKSPACE.md").write_text(
        "Research skipped by user request. Implementation Plan …\n",
        encoding="utf-8",
    )
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["phase"] == "implement_ready"
    assert r["gates"]["plan_cites_research"] is True


def test_plan_without_research_basename_stays_at_plan_gate(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "calendar-app-research.md").write_text(_big_research_text(), encoding="utf-8")
    (tmp_path / "PROJECT_WORKSPACE.md").write_text(
        "See docs/research for calendar-app stack choice.\n",
        encoding="utf-8",
    )
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["phase"] == "plan"
    assert r["required_subagent_type"] == "planner"
    assert r["gates"]["plan_cites_research"] is False


def test_slug_subfolder_plan_first(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "calendar-app-research.md").write_text(_big_research_text(), encoding="utf-8")
    (tmp_path / "calendar-app").mkdir()
    (tmp_path / "calendar-app" / "PROJECT_WORKSPACE.md").write_text(
        "Cites calendar-app-research.md\n",
        encoding="utf-8",
    )
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["gates"]["plan_path"].endswith("calendar-app/PROJECT_WORKSPACE.md")
    assert r["phase"] == "implement_ready"


def test_tiny_first_candidate_falls_through_to_second(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "calendar-app-research.md").write_text("tiny", encoding="utf-8")
    (tmp_path / "docs" / "research").mkdir(parents=True)
    (tmp_path / "docs" / "research" / "calendar-app.md").write_text(_big_research_text(), encoding="utf-8")
    r = get_greenfield_next_step(
        "calendar-app",
        workspace_root_override=str(tmp_path),
    )
    assert r["gates"]["research_doc_exists"] is True
    assert "research" in r["gates"]["research_path"]


def test_get_workflow_config_includes_greenfield_pipeline():
    from tools.workflow_config import get_workflow_config

    out = get_workflow_config()
    assert "greenfield_pipeline" in out
    assert isinstance(out["greenfield_pipeline"], list)
    ids = [p.get("id") for p in out["greenfield_pipeline"]]
    assert "research" in ids
    assert "ship" in ids
