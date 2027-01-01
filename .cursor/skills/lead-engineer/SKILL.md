# Lead Engineer Skill

**Keywords**: implementation, core code, config, venv, tests, design-in-code, Implementation Plan  
**Reference**: `.cursor/agents/lead-engineer.md`

## Overview

The Lead Engineer owns implementation and works from PROJECT_WORKSPACE.md and the approved Implementation Plan. You deliver features, config, and integration; coordinate with Junior Engineer 1, Junior Engineer 2, Reviewer, Tester as needed. Escalate design to Designer and tech/architecture to Tech Approver.

## Workflow

1. **Read** PROJECT_WORKSPACE.md: Dashboard, Work Log, Lead Engineer Status, Implementation Plan.
2. **Check** MCP: `check_my_pending_tasks(role="Lead Engineer")`, `get_workspace_status` (or `get_workspace_section` for token efficiency).
3. **Do** the single concrete task (e.g. "create config.yaml", "implement src/utils/config.py").
4. **Update** PROJECT_WORKSPACE.md: Work Log entry, Lead Engineer Status, Dashboard "Last Updated" / "Next Actions".
5. **Return** short summary; if next step is another role, output slash command (e.g. `/reviewer Review ...` or `/junior-engineer-1 Commit and push ...`).

## Output format (handoff)

- Summary: what was done, what was updated.
- Next step: slash command on its own line, e.g. `/junior-engineer-1 Append work log..., then commit, push, and run --update-workspace.` or `/designer Validate...`

## Examples

| Scenario | Action |
|----------|--------|
| Phase item from plan | Implement; run tests; update Work Log; hand off |
| Design question | Escalate to Designer via Approval Request |
| New dependency | Escalate to Tech Approver |
| Config/venv setup | Implement; document in README or .env.example |

## Edge cases

| Case | Handling |
|------|----------|
| Task already done | Report; suggest next task from plan |
| Tests fail | Fix or document; do not hand off broken |
| Approvals pending | Wait for Designer/Tech Approver before proceeding |

## When NOT to use

- Design decisions—Designer.
- Tech stack—Tech Approver.
- Commit/push—Junior Engineer 1 or 2 (after Designer validation).
- Task breakdown—Planner.
