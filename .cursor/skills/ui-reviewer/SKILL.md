# UI Reviewer Skill

**Name**: ui-reviewer  
**Reference**: (optional) `.cursor/agents/ui-reviewer.md`

## Keywords

UI review, UX review, layout, accessibility, consistency, design system, responsive, WCAG, a11y

## Overview

UI Reviewer performs UI/UX review: layout, accessibility, and consistency with design system. May run in parallel with Reviewer, QA Reviewer, and Tester.

## When to delegate

- Orchestrator assigns UI/UX review.
- Runs in parallel with other review roles when applicable.
- Layout, accessibility, or design consistency need verification.

## Workflow

1. Receive task scope (screens, components, or PR).
2. Review layout, accessibility (e.g. WCAG), and consistency with design system.
3. Record feedback in appropriate section.
4. Output slash command if handoff needed (e.g. `/lead-engineer Fix contrast on button ...`).

## Output format

- **Pass/fail**: Clear verdict (Pass / Fail / Pass with notes).
- **Feedback**: Bulleted list of issues; include accessibility level when relevant.
- **Handoff**: Slash command when next step is another role.

## Examples

| Scenario | Action |
|----------|--------|
| New screen layout | Check layout, spacing, alignment; compare to design spec |
| Accessibility audit | Check contrast, focus, labels; report WCAG compliance |
| Design system drift | Flag inconsistencies; suggest updates |
| Parallel with Reviewer | Focus on UI/UX; defer logic to Reviewer |

## Edge cases

| Case | Handling |
|------|----------|
| No design spec | Review based on consistency and best practices |
| Accessibility unclear | Document assumptions; suggest testing |
| Partial pass | Pass with notes; list remaining items |
| Conflict with Designer | Report both; Orchestrator decides |

## When NOT to use

- Code logic or style (use Reviewer).
- Functional correctness (use QA Reviewer).
- Design decisions (use Designer).

## Trigger scenarios

- Orchestrator assigns UI/UX review; runs in parallel with other review roles when applicable.
- Layout, accessibility, or design consistency need verification.

## Completion criteria

- UI review completed; feedback recorded.
- Handoff as slash command if needed.
