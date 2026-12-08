# ADR-003: Event-Driven Modular Monolith, Tactical DDD & Data Infrastructure

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
TalkToYourFuture requires loose coupling between vertical slices, asynchronous post-turn memory/embedding processing, and future horizontal scalability without premature distributed-systems operational overhead (e.g., separate RabbitMQ clusters or standalone vector databases in MVP).

## Decision
1. **Architecture Style (Event-Driven Modular Monolith):**
   - Combine **Vertical Slice Architecture** (`Features/<SliceName>/`) with **Tactical DDD** aggregates and value objects in `TalkToYourFuture.Core` where invariants matter (`UserAccount`, `AssessmentAttempt`, `FutureBranch`).
   - Slices communicate side effects via **Domain Events** (`IDomainEvent`) dispatched asynchronously through an in-process `Channel<T>` / Outbox worker (`IBackgroundEventBus`).
   - **Future Microservice Path:** Swapping `IBackgroundEventBus` to MassTransit + RabbitMQ requires zero domain logic changes.
2. **Real CQRS (EF Core Write + Dapper Read):**
   - **Command Side (Writes):** Uses **EF Core** with DDD aggregates, transactions, migrations, and global query filters for Soft Delete (`IsDeleted`).
   - **Query Side (Reads):** Uses **Dapper** over `IDbConnectionFactory` returning lean read DTOs directly without EF Change Tracker overhead. All Dapper queries MUST explicitly filter `is_deleted = FALSE` and enforce `user_id` / `branch_id` ownership.
3. **Caching & Rate Limiting (`HybridCache`):**
   - Use `.NET` `HybridCache` / `IDistributedCache` abstractions for idempotency keys, refresh-token revocation, and rate limiting. MVP runs in-memory / PostgreSQL-backed; Redis plugs in via configuration when scaling out.
3. **Vector Search (`pgvector` in PostgreSQL):**
   - Store semantic chat memory embeddings inside PostgreSQL using `pgvector` (`Pgvector.EntityFrameworkCore`).
   - **Critical Benefit:** Queries filter `WHERE branch_id = @branchId` inside ACID SQL transactions, mechanically guaranteeing zero cross-branch memory leakage with zero extra vector-DB infrastructure.

## Consequences
- **Positive:** Full Event-Driven decoupling, single database (`PostgreSQL` + `pgvector`) with ACID guarantees and strict branch isolation, and clean upgrade paths to Redis and RabbitMQ.
- **Negative:** Requires discipline (enforced by `NetArchTest`) to prevent slices from directly coupling to each other's internal tables instead of domain events/contracts.
