# QA Reviewer Skill

**Name**: qa-reviewer  
**Reference**: (optional) `.cursor/agents/qa-reviewer.md`

## Keywords

QA review, functional correctness, edge cases, test coverage, regression, bug, pass/fail, quality gate

## Overview

QA Reviewer performs QA-focused review: functional correctness, edge cases, and test coverage. May run in parallel with Reviewer, UI Reviewer, and Tester.

## When to delegate

- Orchestrator assigns QA review.
- Runs in parallel with other review roles when applicable.
- Functional correctness, edge cases, or test coverage need verification.

## Workflow

1. Receive task scope (files, feature, or PR).
2. Review for functional correctness, edge cases, and test coverage.
3. Record feedback or pass/fail in appropriate section.
4. Output slash command if handoff needed (e.g. `/lead-engineer Fix edge case X ...`).

## Output format

- **Pass/fail**: Clear verdict (Pass / Fail / Pass with notes).
- **Feedback**: Bulleted list of issues found; severity if applicable.
- **Handoff**: Slash command when next step is another role.

## Examples

| Scenario | Action |
|----------|--------|
| Feature PR review | Check functional correctness; verify edge cases; assess test coverage |
| Bug fix verification | Confirm fix; check for regressions |
| Test coverage gap | Report gaps; suggest test cases |
| Parallel with Reviewer | Focus on QA; defer code style to Reviewer |

## Edge cases

| Case | Handling |
|------|----------|
| No tests exist | Flag as blocker; recommend test coverage before merge |
| Edge case unclear | Document assumption; suggest clarification |
| Partial pass | Pass with notes; list remaining items |
| Conflict with Reviewer | Report both; Orchestrator decides |

## When NOT to use

- Code style or architecture (use Reviewer).
- UI/UX or layout (use UI Reviewer).
- Running tests (use Tester).

## Trigger scenarios

- Orchestrator assigns QA review; runs in parallel with other review roles when applicable.
- Functional correctness, edge cases, or test coverage need verification.

## Completion criteria

- QA review completed; feedback or pass/fail recorded.
- Handoff as slash command if needed.
