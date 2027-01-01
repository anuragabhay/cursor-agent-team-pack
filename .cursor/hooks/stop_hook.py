#!/usr/bin/env python3
"""
Cursor stop hook. followup_message is injected into the SAME chat that stopped.
- Subagent chat stopped: return {} so nothing is injected; control returns to Orchestrator automatically.
- Orchestrator chat stopped: return followup to continue the loop (delegation slash command or run-cycle
  prompt), unless Orchestrator wrote ORCHESTRATION_COMPLETE or we hit User Intervention / loop limit.

Loop limit: When loop_count >= max_cycles_per_request, the loop stops. Configure in workspace_config.yaml
under workspace.max_cycles_per_request (default: 15).
"""
import json
import re
import sys
from pathlib import Path


def _workspace_root(payload: dict) -> Path:
    """Resolve workspace root: from payload workspace_roots if provided, else from hook script location."""
    roots = payload.get("workspace_roots") or payload.get("workspace_root")
    if roots:
        if isinstance(roots, list) and roots:
            return Path(roots[0])
        if isinstance(roots, str):
            return Path(roots)
    # Hook lives at .cursor/hooks/stop_hook.py -> parent.parent.parent = pack root when pack is workspace
    return Path(__file__).resolve().parent.parent.parent


def _max_cycles_per_request(pack_root: Path) -> int:
    """Load max_cycles_per_request from workspace_config.yaml. Default 15 when config missing or key absent."""
    for base in (pack_root, pack_root.parent):
        cfg = base / "workspace_config.yaml"
        if cfg.exists():
            try:
                import yaml
                with open(cfg, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                val = (data.get("workspace") or {}).get("max_cycles_per_request")
                if val is not None:
                    return int(val)
            except (OSError, yaml.YAMLError, ValueError, TypeError):
                pass
    return 15  # default when config present but key missing; 5 was legacy hardcode, 15 is new default


def _pack_root(payload: dict) -> Path:
    """Resolve pack root: TEAM_PACK_ROOT env, or workspace_root/cursor-agent-team-pack if exists, else workspace_root."""
    import os
    env_root = os.environ.get("TEAM_PACK_ROOT")
    if env_root and env_root.strip():
        p = Path(env_root).resolve()
        if p.exists():
            return p
    root = _workspace_root(payload)
    pack_subdir = root / "cursor-agent-team-pack"
    if pack_subdir.exists() and pack_subdir.is_dir():
        return pack_subdir
    return root


def _dashboard_section(content: str) -> str:
    """Extract Dashboard section text (from ## 📊 Project Status Dashboard to next ## or end)."""
    start = content.find("## 📊 Project Status Dashboard")
    if start == -1:
        return ""
    start = content.find("\n", start) + 1
    end = content.find("\n## ", start)
    if end == -1:
        end = len(content)
    return content[start:end]


def _user_intervention_required(dashboard: str) -> bool:
    """True if Dashboard says User Intervention Required: Yes."""
    return "User Intervention Required" in dashboard and "Yes" in dashboard.split("User Intervention Required")[-1].split("\n")[0]


def _next_actions_has_continue(dashboard: str) -> bool:
    """True if Next Actions suggests another cycle: contains CONTINUE or 'next cycle'."""
    d = dashboard.upper()
    return "CONTINUE" in d or "NEXT CYCLE" in d


def _has_pending_approvals(dashboard: str) -> bool:
    """True if Pending Approvals is present and not 0."""
    match = re.search(r"Pending Approvals[:\s]+\*?\*?(\d+)", dashboard, re.IGNORECASE)
    if not match:
        return False
    return int(match.group(1)) > 0


_DELEGATION_PATTERN = re.compile(
    r"/(?:lead-engineer|junior-engineer-1|junior-engineer-2|designer|tech-approver|planner|researcher|cost-analyst|reviewer|tester)(?:\s|$)",
    re.IGNORECASE,
)

_DELEGATION_EXTRACT_PATTERN = re.compile(
    r"/(?:lead-engineer|junior-engineer-1|junior-engineer-2|designer|tech-approver|planner|researcher|cost-analyst|reviewer|tester)\s*:?\s*[^\n]+",
    re.IGNORECASE,
)


def _normalize_delegation_command(raw: str) -> str:
    """Remove ' with:', colon after role, and surrounding quotes so runner gets /role task."""
    s = raw.strip()
    role_end = re.search(
        r"/(?:lead-engineer|junior-engineer-1|junior-engineer-2|designer|tech-approver|planner|researcher|cost-analyst|reviewer|tester)\s*:?\s*",
        s,
        re.I,
    )
    if role_end:
        prefix = role_end.group(0).replace(":", " ").replace("  ", " ")
        rest = s[role_end.end() :].strip()
        # "with: \"task\"" or "with: task" -> "task"
        rest = re.sub(r"^with\s*:\s*", "", rest, flags=re.I)
        if rest.startswith('"') and rest.endswith('"'):
            rest = rest[1:-1]
        s = prefix + rest
    return s


def _extract_delegation_command(transcript_content: str) -> str | None:
    """
    Extract the slash command line from the last assistant message.
    Returns e.g. "/lead-engineer Add README ..." or "/junior-engineer-1 Commit and push ..."
    or None if no delegation line found.
    """
    recent = transcript_content[-4000:] if len(transcript_content) > 4000 else transcript_content
    matches = _DELEGATION_EXTRACT_PATTERN.findall(recent)
    if matches:
        return _normalize_delegation_command(matches[-1])
    return None


def _last_response_contains_delegation(transcript_content: str) -> bool:
    """True if the last response contains a delegation."""
    return _extract_delegation_command(transcript_content) is not None


def _orchestrator_marked_complete(transcript_content: str) -> bool:
    """True if Orchestrator wrote ORCHESTRATION_COMPLETE (or similar) in recent output."""
    recent = transcript_content[-3000:] if len(transcript_content) > 3000 else transcript_content
    return "orchestration_complete" in recent.lower() or "orchestration complete" in recent.lower()


def _delegated_task_already_done_in_transcript(transcript_content: str) -> bool:
    """True if recent transcript shows the delegated role already finished (avoids re-injecting same delegation).
    Use only markers that indicate the subagent completed, not generic cycle activity (work log, Updated)."""
    recent = transcript_content[-5000:] if len(transcript_content) > 5000 else transcript_content
    r = recent.lower()
    markers = (
        "phase 6 for this scope is done",
        "phase 6 ... is already complete",
        "no further item",
        "no further work",
        "hand off to junior engineer",   # Designer validation done
        "hand off to junior engineer for commit",
        "pushed to origin",
        "pushed to master",
    )
    return any(m in r for m in markers)


def _transcript_shows_recent_completion(transcript_content: str) -> bool:
    """True if recent transcript shows a subagent just finished a task (Done, tests passed, COMPLETED, work log added).
    Used to continue the loop when Next Actions don't say 'next cycle' but the last turn was a completion."""
    recent = transcript_content[-4000:] if len(transcript_content) > 4000 else transcript_content
    r = recent.lower()
    markers = (
        "\ndone.",
        "done.",
        "one cycle done",
        " passed ",
        "passed in ",
        " tests pass",
        "all 7 pass",
        "test_pipeline",
        "pipeline unit tests",
        "status completed",
        "status: completed",
        "lead engineer entry added",
        "work log: lead engineer",
        "implementation: added",
        "phase 2: added",
    )
    return any(m in r for m in markers)


_SUBAGENT_MARKERS = (
    "You are the **Junior Engineer 1**",
    "You are the **Junior Engineer 2**",
    "You are the **Lead Engineer**",
    "You are the **Reviewer**",
    "You are the **Tester**",
    "You are the **Designer**",
    "You are the **Tech Approver**",
    "You are the **Planner**",
    "You are the **Researcher**",
    "You are the **Cost Analyst**",
    "name: junior-engineer-1",
    "name: junior-engineer-2",
    "name: lead-engineer",
    "name: designer",
    "name: tech-approver",
    "name: planner",
    "name: researcher",
    "name: cost-analyst",
    "name: reviewer",
    "name: tester",
)


def _is_subagent_chat(transcript_head: str) -> bool:
    """True if the transcript appears to be from a workspace subagent (Junior Engineer, Lead Engineer, etc.)."""
    return any(marker in transcript_head for marker in _SUBAGENT_MARKERS)


def _parse_role_from_delegation_line(line: str) -> str:
    """Extract role slug from a delegation line (e.g. '/junior-engineer-1 task' -> 'junior-engineer-1')."""
    s = (line or "").strip()
    if not s.startswith("/"):
        return ""
    rest = s[1:].lstrip()
    if not rest:
        return ""
    role = rest.split(maxsplit=1)[0].strip().lower()
    return role


def _enhance_followup(followup: str, pack_root: Path, role: str = "", stage: str = "dev") -> str:
    """Run prompt_enhancer.enhance; on any exception return raw followup."""
    context = {"workspace_root": pack_root, "role": role or None, "stage": stage or None}
    try:
        import importlib.util
        enhancer_path = pack_root / "lib" / "prompt_enhancer.py"
        if not enhancer_path.exists():
            return followup
        spec = importlib.util.spec_from_file_location("prompt_enhancer", enhancer_path)
        if spec is None or spec.loader is None:
            return followup
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.enhance(followup, context)
    except Exception:
        return followup


def _greenfield_followup_prefix(pack_root: Path, workspace_root: Path, transcript: str) -> str:
    """Prepend greenfield gate line from same logic as MCP get_greenfield_next_step."""
    try:
        import importlib.util

        p = pack_root / "lib" / "greenfield_hook.py"
        if not p.is_file():
            return ""
        spec = importlib.util.spec_from_file_location("_greenfield_hook_runtime", p)
        if spec is None or spec.loader is None:
            return ""
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.gate_prefix_for_followup(pack_root, workspace_root, transcript)
    except Exception:
        return ""


def _orchestrator_run_cycle_prompt(pack_root: Path) -> str:
    """Read the canonical orchestrator run-cycle prompt from pack prompts/."""
    path = pack_root / "prompts" / "orchestrator_run_cycle.md"
    if path.exists():
        try:
            return path.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            pass
    return (
        "Run one cycle: get_workspace_status, read PROJECT_WORKSPACE.md (Dashboard, Next Actions, Role Status). "
        "Determine which role the next action is for from Next Actions; call check_my_pending_tasks(role=\"<that role>\") — e.g. Lead Engineer, Junior Engineer 1, Junior Engineer 2, Reviewer, Tester, Designer, Tech Approver, Planner, Cost Analyst. "
        "Then decide next step, delegate if needed, update PROJECT_WORKSPACE.md."
    )


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        print(json.dumps({}))
        return

    transcript_path = payload.get("transcript_path")
    loop_count = int(payload.get("loop_count", 0))

    # 1) No transcript_path or file missing -> no follow-up
    if not transcript_path:
        print(json.dumps({}))
        return
    path = Path(transcript_path)
    if not path.exists():
        print(json.dumps({}))
        return

    # 2) Orchestrator detection: "parent Orchestrator" or "orchestrator.mdc" must appear in the first 3000 chars
    try:
        transcript_content = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        print(json.dumps({}))
        return
    head = transcript_content[:3000]
    root = _workspace_root(payload)
    pack_root = _pack_root(payload)

    # 2a) Prefer Orchestrator: if transcript has Orchestrator markers, treat as Orchestrator (it may also contain subagent content from a prior /junior-engineer-1, /junior-engineer-2, or /lead-engineer run).
    is_orchestrator = "parent Orchestrator" in head or "orchestrator.mdc" in head
    if not is_orchestrator:
        # 2b) Subagent-only chat → write run-cycle prompt so Orchestrator can continue; return {} so we don't inject into subagent.
        if _is_subagent_chat(head):
            prompt = _orchestrator_run_cycle_prompt(pack_root)
            pending_path = pack_root / "state" / "orchestrator_pending_prompt.txt"
            pending_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                pending_path.write_text(prompt, encoding="utf-8")
            except OSError:
                pass
            print(json.dumps({}))
            return
        print(json.dumps({}))
        return

    # 3) Orchestrator marked complete → stop loop
    if _orchestrator_marked_complete(transcript_content):
        print(json.dumps({}))
        return

    # 4) CONTINUE logic (only for Orchestrator)
    workspace_md = root / "PROJECT_WORKSPACE.md"
    if not workspace_md.exists():
        print(json.dumps({}))
        return
    try:
        content = workspace_md.read_text(encoding="utf-8", errors="replace")
    except OSError:
        print(json.dumps({}))
        return

    dashboard = _dashboard_section(content)
    if _user_intervention_required(dashboard):
        print(json.dumps({}))
        return
    max_cycles = _max_cycles_per_request(pack_root)
    if loop_count >= max_cycles:
        print(json.dumps({}))
        return
    # Continue when: Next Actions says continue, or pending approvals, or Orchestrator just delegated, or a subagent just completed a task.
    has_continue = _next_actions_has_continue(dashboard) or _has_pending_approvals(dashboard)
    has_delegation = _last_response_contains_delegation(transcript_content)
    just_completed = _transcript_shows_recent_completion(transcript_content)
    if not has_continue and not has_delegation and not just_completed:
        print(json.dumps({}))
        return

    gf_pre = _greenfield_followup_prefix(pack_root, root, transcript_content)

    if has_delegation:
        delegation_cmd = _extract_delegation_command(transcript_content)
        if delegation_cmd and not _delegated_task_already_done_in_transcript(transcript_content):
            role = _parse_role_from_delegation_line(delegation_cmd)
            followup_message = _enhance_followup(delegation_cmd, pack_root, role=role, stage="dev")
            if gf_pre:
                followup_message = gf_pre + followup_message
            print(json.dumps({"followup_message": followup_message}))
            return
        # Transcript already shows task done (Done, COMPLETED, work log, etc.) — run a cycle instead of re-injecting same delegation.

    followup = _orchestrator_run_cycle_prompt(pack_root)
    followup_message = _enhance_followup(followup, pack_root, role="", stage="")
    if gf_pre:
        followup_message = gf_pre + followup_message
    print(json.dumps({"followup_message": followup_message}))


if __name__ == "__main__":
    main()
