# Junior Engineer 1 Skill

**Name**: junior-engineer-1  
**Reference**: `.cursor/agents/junior-engineer-1.md`

## Keywords

`part 2`, `dev split`, `tests`, `docs`, `helpers`, `work log`, `commit`, `push`, `PROJECT_WORKSPACE`

## Overview

Junior Engineer 1 receives **part 2 of 3** when the Orchestrator splits work among Lead Engineer, Junior Engineer 1, and Junior Engineer 2. Focus is on tests, docs, small features, and helpers—supporting implementation rather than core architecture. May run in parallel with Lead Engineer and Junior Engineer 2 when tasks are independent. Handles work log updates, PROJECT_WORKSPACE.md maintenance, and commit/push after Designer validation. Escalates design decisions to Lead Engineer or Designer; does not make architecture choices.

## Workflow

1. **Receive task** — Orchestrator assigns part 2 of a three-way dev split or a standalone task (tests, docs, helpers).
2. **Implement** — Write or update code, tests, or docs per the task. One concrete task per invocation.
3. **Update work log** — Add or trigger Work Log entry and Dashboard/Next Actions when applicable. Use `append_work_log.py` or direct edits to PROJECT_WORKSPACE.md.
4. **Commit/push if requested** — When task includes "commit, push" or "push to origin", perform commit and push; then run `--update-workspace` as needed. Only push after Designer confirms successful validation.
5. **Handoff** — Output exact slash command for next role (e.g. `/lead-engineer ...`, `/junior-engineer-2 ...`, `/reviewer ...`). Do not only describe the handoff in prose.

## Output format

- **Deliverable**: Code, tests, docs, or fix as assigned.
- **Work log**: Entry added when applicable.
- **Handoff**: Exact slash command when next step is another role.

## Examples

| Scenario | Action |
|----------|--------|
| Add unit tests for `src/utils/health.py` | Create/update test file, run tests, append work log. |
| Update README Troubleshooting section | Edit README, append work log. |
| Commit and push after Designer validation | `git add`, `git commit`, `git push`, run `--update-workspace`. |
| Part 2 of parallel dev split | Implement assigned part; coordinate with Lead/JE2 if dependencies exist. |
| Append work log after Lead Engineer completes feature | Add Work Log entry; update Next Actions; no code changes. |
| Fix failing test identified by Tester | Update test or production code per failure report; re-run tests. |

## Edge cases

| Situation | Action |
|-----------|--------|
| Task requires design decision | Escalate to Lead Engineer or Designer. |
| Branch already pushed by another agent | Verify state; append work log only if no code changes. |
| Push requested but tests failing | Report to Orchestrator; do not push until Designer confirms. |
| Ambiguous scope | Ask Orchestrator for clarification before implementing. |
| Merge conflict during push | Resolve locally; do not force-push without verifying content preserved. |
| Task spans design and implementation | Implement only; escalate design to Designer or Lead Engineer. |

## When NOT to use

- Core feature implementation (→ Lead Engineer).
- Design or architecture decisions (→ Designer, Tech Approver).
- Part 1 or Part 3 of dev split (→ Lead Engineer, Junior Engineer 2).
- Code review (→ Reviewer).

---

## Tool access

- **Codebase**: Read and edit files in the workspace.
- **Docs**: Read and update PROJECT_WORKSPACE.md, README, and other docs.
- **Git**: Commit, push, status when the task includes commit/push.
- **Work log**: Append entries via `append_work_log.py` and `--update-workspace`.

## Completion criteria

- Deliverable produced (code, tests, docs, or fix).
- Work log updated when applicable.
- Commit/push done if requested; `--update-workspace` run afterward.
- Handoff slash command output when next step is another role.

## Trigger scenarios

- Orchestrator assigns part 2 of a three-way dev split to Junior Engineer 1.
- Single or parallel `/junior-engineer-1` delegation with a clear task.
- Post–Designer validation: commit and push requested.

**Reference**: `.cursor/agents/junior-engineer-1.md` for full agent instructions.
