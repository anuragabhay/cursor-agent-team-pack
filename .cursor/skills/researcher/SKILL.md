# Researcher Skill

**Name**: researcher  
**Reference**: `.cursor/agents/researcher.md`

## When to delegate

- Compare implementation approaches, libraries, APIs, or architectures with a clear recommendation.
- Greenfield / new product: produce a traceable research artifact before stack and phases are locked (Orchestrator delegates Researcher first; see orchestrator rule).

## Completion criteria

- **Written research artifact**: Path to the doc (e.g. `docs/<project-slug>-research.md` or `docs/research/<slug>.md`) containing 2–3 options, tradeoffs, and a single recommended approach with rationale.
- **Summary in response**: Short recap pointing to the artifact sections.
- **Hand off to Planner** with a ready-to-paste `/planner` prompt that names the artifact path and asks the Implementation Plan to cite it (path + summary of chosen approach).

## Trigger scenarios

- Orchestrator or user needs options analysis before Planner finalizes phases/stack.
- Lead Engineer or Designer needs a structured comparison before choosing a library or pattern.
