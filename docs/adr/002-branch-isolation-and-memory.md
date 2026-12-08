# ADR-002: Long-Term Branch Memory & Strict Cross-Branch Isolation

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
Users may return to a specific Future Branch conversation months later expecting continuity, while simultaneously exploring sibling Future Branches that MUST NEVER share or leak conversation state with each other.

## Decision
1. **Versioned Timeline Anchor & Decision Checkpoints:** When `K` future branches are generated, each branch persists a structured `TimelineJson` (`Year 1..X` milestones). During interactive chat, the AI may pose a **Decision Checkpoint** at a specific `Year`; once the user decides, a `BranchDecisionEvent` is persisted and only the remaining future years (`Year >= decisionYear`) for that `BranchId` are re-projected (`TimelineVersion` incremented), keeping earlier years immutable.
2. **Two-Tier Branch Memory:**
   - All chat turns are persisted in `ChatMessages` keyed by `(UserId, BranchId, SequenceNumber)`.
   - Periodically (every `N` turns), a `BranchMemorySummary` record is updated for that `BranchId` to retain long-term commitments and facts without exceeding LLM context limits.
3. **Mechanical Branch Isolation:**
   - The `IBranchContextAssembler` accepts ONLY a single `BranchId` and queries `FutureBranches`, `BranchDecisionEvents`, `BranchMemorySummaries`, and `ChatMessages` strictly filtered by `BranchId`.
   - Sibling branches are never queried or passed to the AI prompt builder.

## Consequences
- **Positive:** Returning 6 months later preserves both the original `Year 1..X` timeline and prior chat commitments, with zero cross-branch contamination.
- **Negative:** Slight extra storage and periodic summarization call per active branch.
