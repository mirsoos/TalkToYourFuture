# TalkToYourFuture

> **Explore parallel futures shaped by your personality, decisions, and long-term conversations with your Future Self.**

TalkToYourFuture is an **AI-native, Spec-Driven, Event-Driven Modular Monolith** designed to help people at major life crossroads (career pivots, academic major selection, immigration, personal milestones) explore structured multi-year possibilities—without losing timeline consistency or leaking state across parallel futures.

---

## Core Capabilities

- **Authenticated Onboarding (`REQ-001`):** Email/Password and **Sign in with Apple** (JWT + refresh tokens) with mandatory profile completion and strict **Soft Delete** across all user and simulation entities.
- **Per-Assessment Adaptive Engine & Confirmation Loop (`REQ-002`, `REQ-003`):**
  - Each assessment defines its own psychometric trait model, `exclusion_group` anti-redundancy keys, `depth_level`, and `unlock_tags`/`required_tags` routing in configuration/DB.
  - Resumable attempts (prompting **Resume** vs. **Discard & Start Fresh**).
  - **Summary Confirmation Loop:** After finishing questions, the user reviews the system's interpretation and can either confirm or reject it with a short correction note + `X` extra follow-up questions—preserving all context for the AI simulator.
- **Tier-Gated Parallel Future Simulation (`REQ-004`, `REQ-005`):**
  - **Free:** Fixed 3-year horizon, 2 parallel branches, enforced rate limits & token quotas.
  - **Pro:** Customizable 1–10 year horizon, 2–5 parallel branches, higher quotas.
  - Persists structured year-by-year milestones (`Year 1..X`) as the branch's World-State Anchor.
- **Real-Time gRPC Streaming, Isolated & Interactive Future Chat (`REQ-006`, `REQ-007`):**
  - **gRPC Server-Streaming** (with `gRPC-Web` for browser clients).
  - **Strict Cross-Branch Isolation:** Queries and `pgvector` semantic memory are mechanically scoped by `BranchId`—sibling branches never leak into each other.
  - **Two-Tier Long-Term Memory:** Persisted `ChatMessages` + rolling `BranchMemorySummary` + `pgvector` embeddings so conversations stay coherent months later.
  - **Interactive Decision Checkpoints:** The AI can pose a `Year Y` dilemma (`Pending` state tracked on `FutureBranch`); the user's choice is persisted as a `BranchDecisionEvent` and re-projects only `Year >= Y` milestones on that branch.

---

## Architecture & Tech Stack

| Layer | Choice | Details |
| :--- | :--- | :--- |
| **Backend** | `.NET 10` (ASP.NET Core gRPC + gRPC-Web) | Event-Driven Modular Monolith, Vertical Slice Architecture + Tactical DDD |
| **CQRS** | EF Core (Write) + Dapper (Read) | EF Core for aggregates/migrations/global soft-delete filters; Dapper for lean SQL reads |
| **Database & Vectors** | PostgreSQL + `pgvector` | ACID relational state + `BranchId`-scoped vector memory in one database |
| **AI Abstraction** | `Microsoft.Extensions.AI` | Supports server API keys (OpenAI/Gemini), local models (Ollama), and deterministic CI fakes |
| **Frontend** | React + Vite (TypeScript) | Tailwind CSS, Framer Motion, typed `gRPC-Web` client generated from `.proto` |
| **Caching / Events** | `HybridCache` + `Channel<T>` / Outbox | Ready to plug in Redis and MassTransit/RabbitMQ without domain changes |

See [docs/intent.md](docs/intent.md) and Architecture Decision Records in [docs/adr/](docs/adr/).

---

## Spec-Driven & Locked TDD Engineering Workflow

This repository uses a **5-Layer Deterministic Harness** (`harness/`) to keep AI-assisted development verifiable and disciplined:

1. **Intent & Specs (`docs/intent.md`, `specs/`):** Protobuf contracts (`specs/api/talktoyourfuture.proto`), JSON Schemas (`specs/schemas/`), and Gherkin behaviors (`specs/behaviors/`), adversarially reviewed by `spec-redteamer` ([specs/spec-redteam-report.md](specs/spec-redteam-report.md)).
2. **Vertical Slices (`tasks/tasks.yaml`):** Ordered implementation slices (`SLICE-001` .. `SLICE-005`) tracked in [docs/traceability-matrix.md](docs/traceability-matrix.md).
3. **Locked TDD (`harness/checks/check_test_locks.py`):** Acceptance & contract tests are written first (`RED`) and cryptographically locked (`SHA-256` in `tasks/locks.json`) before implementation begins.
4. **Deterministic Gates (`harness/orchestrator/runner.py`):** Enforces diff scope, test lock integrity, `.NET` build/format checks, `NetArchTest` architecture boundaries, locked acceptance tests, and NuGet vulnerability checks—guarded by a persistent `CircuitBreaker`.

```bash
# Run deterministic verification gates for a slice
python harness/orchestrator/runner.py --task-id SLICE-001

# Verify harness self-tests
python -m pytest harness/tests -v
```
