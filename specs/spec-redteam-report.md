# Spec Red-Team Report (HITL Gate 1)

> Produced by `spec-redteamer` against `docs/intent.md`, `specs/api/talktoyourfuture.proto`, `specs/schemas/*.json`, and `specs/behaviors/*.feature`.

## Summary
- **Critical / High Findings:** 3
- **Medium Findings:** 3
- **Recommendation:** Resolve findings below in `specs/` before freezing contracts and moving to HITL Gate 2 (`tasks/tasks.yaml`).

---

## Findings

### [HIGH-01] Missing Per-User Ownership / IDOR Protection in Specs
- **Files:** `specs/api/talktoyourfuture.proto` (lines 110–115, 165–168, 206–209), `specs/behaviors/*.feature`
- **Issue:** `ResumeAssessment`, `GenerateFutures`, `GetBranchTimeline`, `StreamChat`, `SubmitDecision`, and `GetBranchHistory` accept `attempt_id` or `branch_id`, but no Gherkin scenario specifies ownership verification (`resource.user_id == caller.user_id`) or the expected gRPC error code (`PERMISSION_DENIED` / `NOT_FOUND`) when User A accesses User B's resources.
- **Fix:** Add explicit ownership rules and Gherkin scenarios for cross-user access rejection.

### [HIGH-02] `REQ-007` (Safety & Guardrails) Has Zero Behavioral Scenarios
- **Files:** `docs/intent.md` (line 20), `specs/behaviors/isolated-interactive-chat.feature`
- **Issue:** `REQ-007` requires safe handling of sensitive/crisis inputs (e.g., self-harm, medical/legal advice requests) and non-clinical disclaimers, yet `isolated-interactive-chat.feature` has no scenario testing guardrail behavior or crisis redirection.
- **Fix:** Add a safety/guardrail scenario to `specs/behaviors/isolated-interactive-chat.feature` and define a `safety_flag` / safe-response rule.

### [HIGH-03] Missing Validation Bounds & Prompt-Size Limits on Free-Text Inputs
- **Files:** `specs/api/talktoyourfuture.proto` (lines 101–103, 211–215)
- **Issue:** `InterpretCustomTopicRequest.free_text`, `SendChatMessageRequest.message`, and `SubmitDecisionRequest.user_choice` have no documented length bounds (`min`/`max`), allowing empty strings or 10MB payloads that can DoS the LLM/DB.
- **Fix:** Define explicit bounds (e.g., `message` 1..2000 chars, `free_text` 3..500 chars) and `INVALID_ARGUMENT` behavior.

### [MEDIUM-01] Unspecified Idempotency & Concurrency Behavior
- **Files:** `specs/api/talktoyourfuture.proto` (lines 147–152, 174–179, 211–215, 244–249)
- **Issue:** `idempotency_key` is declared on `SubmitAnswerRequest`, `GenerateFuturesRequest`, `SendChatMessageRequest`, and `SubmitDecisionRequest`, but the specs do not define what happens on duplicate keys (return cached result vs reject) or stale `question_id` / already-resolved `checkpoint_id` (`FAILED_PRECONDITION`).
- **Fix:** Document idempotency replay rules and stale-state errors in Gherkin scenarios.

### [MEDIUM-02] Adaptive Engine Pool Exhaustion Edge Case
- **Files:** `specs/schemas/assessment-model.schema.json` (lines 11–18), `specs/behaviors/adaptive-assessment.feature`
- **Issue:** If all remaining questions belong to already-used `exclusion_group`s before `min_questions` or `target_confidence` is met, the engine's fallback behavior is undefined (infinite loop or crash risk).
- **Fix:** Define deterministic fallback: when no un-excluded question remains, gracefully complete the attempt with the best available trait vector (or allow lowest-overlap fallback if below `min_questions`).

### [MEDIUM-03] Partial Stream Failure Semantics in `StreamChat`
- **Files:** `specs/api/talktoyourfuture.proto` (lines 207, 229–235), `specs/behaviors/isolated-interactive-chat.feature`
- **Issue:** If the upstream LLM disconnects mid-stream or the client cancels, it is unspecified whether partial `token_delta` chunks are persisted. Persisting half-sentences corrupts long-term branch memory.
- **Fix:** Specify atomic persistence: `ChatMessageRecord` is persisted ONLY upon complete generation (before emitting `completed_message`); partial failures emit `UNAVAILABLE` without saving corrupt assistant messages.
