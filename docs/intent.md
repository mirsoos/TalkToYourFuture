# Project Intent & Non-Functional Requirements: TalkToYourFuture

## 1. Problem Statement & Vision
People facing major life crossroads (e.g., career pivot at 30, choosing an academic major at 15, immigrating, starting a family) struggle to foresee the multi-year consequences of their choices and personality traits.

**TalkToYourFuture** combines:
1. **Authenticated onboarding** (Email & Sign in with Apple, no guest access) with mandatory profile completion,
2. A **deterministic, per-assessment adaptive personality/decision engine** (non-redundant, answer-dependent question selection with resumable state),
3. **Tier-gated future simulation** generating `K` distinct, parallel `X`-year future branches with **persisted year-by-year timelines**, and
4. **Strictly isolated, real-time gRPC streaming AI chat** where the user converses with a specific Future Self that remembers prior conversations (even months later), poses interactive **Decision Checkpoints**, and never contradicts its timeline or leaks across sibling branches.

## 2. Core Functional Scope (In-Scope)
- [ ] `REQ-001`: **Authentication & Mandatory Profile Completion** — No guest mode. Users register/login via **Email/Password** or **Sign in with Apple** (JWT/refresh tokens) and MUST complete their baseline profile (age, life context, background) before accessing assessments or simulations. Users may delete their account (`Soft Delete` only; zero physical hard deletes).
- [ ] `REQ-002`: **Topic Selection & Custom Crossroads** — Users pick from curated life-crossroad paths (Academic Major, Career, Immigration, Optimistic vs. Pessimistic outlook, etc.) or enter a custom free-text situation interpreted by the system.
- [ ] `REQ-003`: **Per-Assessment Adaptive Engine, Resumability & Summary Confirmation Loop** — Users select an assessment type (seeded initially with Academic Major, Career Path, Immigration, and Optimism/Pessimism models); each assessment defines its own trait model, question pool (`exclusion_group`, `depth_level`, `required_tags`, `trait_impacts`, `unlock_tags`), and stopping rules in configuration/DB. In-progress attempts are persisted; returning prompts **Resume** or **Discard & Start Fresh**. Upon finishing questions, the system presents a human-readable summary ("Did I understand you correctly?"): if **Confirmed**, proceed to simulation; if **Rejected**, the system records the rejection, optionally captures a short self-description note from the user, and asks `X` extra adaptive follow-up questions—preserving all initial scores, rejection status, user note, and extra answers for the AI simulator.
- [ ] `REQ-004`: **Tier-Gated Simulation Configuration, Rate Limits & Token Quotas** — **Free** users get fixed defaults (`3` years horizon, `2` parallel futures) and strict daily/monthly rate limits & token quotas. **Pro** users can customize horizon (`1..10` years) and parallel futures (`2..5` branches) with higher quotas. Users can soft-delete simulations or branches.
- [ ] `REQ-005`: **Structured Multi-Branch Future Generation** — Using profile, trait vector, topic, and config, the AI generates `K` distinct future branches with structured year-by-year milestones (`Year 1..X`), persisted in PostgreSQL as the branch's World-State Anchor.
- [ ] `REQ-006`: **Real-Time gRPC Streaming, Interactive & Isolated Future-Self Chat** — Users chat over **gRPC server-streaming** with a chosen `FutureBranch`. Every turn is persisted (`ChatMessage`) with rolling branch summaries (`BranchMemory`) for long-term recall, and **zero cross-branch leakage** (`BranchId`-scoped context assembly). During chat, the AI can proactively pose interactive **Decision Checkpoints** ("X happened at Year Y — what do you do?"); `FutureBranch` tracks whether a `Pending` checkpoint awaits user input (at most one active per branch). The user may answer with a suggested option or free text; the choice is persisted (`BranchDecisionEvent`) and directly re-projects the remaining future milestones (`Year >= Y`) of that branch only.
- [ ] `REQ-007`: **Safety & Simulation Guardrails** — Clear non-clinical/non-financial disclaimer; safe handling of sensitive or crisis inputs without harmful advice.

## 3. Explicit Non-Goals (Out-of-Scope for MVP)
- Guest / anonymous usage without registration.
- Real payment gateway / Stripe billing integration (subscription tiers are modeled in domain/DB and toggled via plan management/seed endpoints).
- Social sharing, public profiles, or multi-user chat rooms.
- Voice/video calls or native mobile apps (web-first via React + Vite + ASP.NET Core gRPC/gRPC-Web).
- Clinical psychological diagnosis or regulated financial/legal advice.

## 4. Non-Functional Requirements (NFRs / SLAs)
- **Tech Stack:** Backend `.NET 10` (ASP.NET Core gRPC + gRPC-Web, Vertical Slice Architecture, EF Core + PostgreSQL); Frontend `React + Vite (TypeScript)` with Tailwind CSS & Framer Motion; AI abstraction via `Microsoft.Extensions.AI`.
- **Transport & Streaming:** Primary API contract is **Protobuf / gRPC** with real-time server-streaming for Future-Self chat responses.
- **Determinism & Testability:** Adaptive question engine and entitlement rules are 100% deterministic; AI calls sit behind `IFutureSimulator` / `IFutureChatAgent` interfaces with deterministic fake providers for CI.
- **Branch Isolation:** Mechanically enforced at repository/context-assembler level and verified by locked acceptance tests.
- **Security & Privacy:** Zero PII or secrets in logs; strict per-user authorization on profiles, assessments, branches, and chats; **Soft Delete only** (`IsDeleted`, `DeletedAtUtc`, EF Core global query filters) across all user/simulation/branch entities.
- **Database Evolution:** Mandatory EF Core migrations with `Expand-and-Contract` discipline.
