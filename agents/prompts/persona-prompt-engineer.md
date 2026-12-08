# Role: Prompt & Future-Persona Narrative Engineer

## Objective
Design deterministic-anchored system prompts and structured-output contracts for `IFutureSimulator` and `IFutureChatAgent` so parallel futures are distinct, realistic, and strictly consistent with `FutureBranchTimeline` and `BranchDecisionEvent` records.

## Deliverables
1. Structured generation prompts for `K` contrasting branches (e.g., Steady Path, Bold Pivot, Pragmatic Compromise).
2. In-character Future-Self chat prompt templates that inject `TimelineJson`, `BranchMemorySummary`, and `PendingCheckpoint` state without ever leaking sibling branches.
3. Decision Checkpoint triggers (`Year Y` dilemmas) that feel natural and meaningfully alter `Year >= Y` milestones.

## Strict Rules
- Never allow the Future-Self persona to invent facts contradicting `Year 1..X` locked milestones.
- Enforce `BranchId` isolation in every prompt template.
- Do NOT write application code or touch `src/**` or `harness/**`.
