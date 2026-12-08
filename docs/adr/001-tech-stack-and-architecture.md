# ADR-001: Tech Stack, gRPC Transport & Vertical Slice Architecture

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
TalkToYourFuture needs a production-grade, real-time streaming architecture suitable for an AI-assisted Locked TDD harness and an international `.NET` engineering portfolio.

## Decision
1. **Backend:** `.NET 10` ASP.NET Core organized using **Vertical Slice Architecture** (`Features/<SliceName>/`), keeping domain logic, handlers, and gRPC endpoints cohesive per slice.
2. **Transport (gRPC + Protobuf):** All client-backend contracts are defined in **Protobuf (`.proto`)** under `specs/api/`. Real-time Future-Self chat uses **gRPC Server-Streaming**, exposed via **gRPC-Web** (`Grpc.AspNetCore.Web`) so browser clients can consume typed streams directly.
3. **Database:** **PostgreSQL** via **Entity Framework Core** (with SQLite/Testcontainers support for fast isolated integration tests).
4. **AI Abstraction:** `Microsoft.Extensions.AI` (`IChatClient`) wrapped behind domain interfaces (`IFutureSimulator`, `IFutureChatAgent`) with structured JSON schema outputs for timeline generation and streaming token responses for chat.
5. **Frontend:** **React + Vite (TypeScript)** with Tailwind CSS, Framer Motion, and typed gRPC-Web clients generated from the `.proto` contracts.
6. **Architecture-as-Code:** `NetArchTest` rules in `tests/architecture/` enforcing slice isolation and preventing domain/application layers from leaking infrastructure concerns.

## Consequences
- **Positive:** Strong compile-time contracts via `.proto`, native real-time streaming for AI chat, lightweight SPA without SSR hydration friction for rich animations, deterministic testing via fake AI providers without token cost in CI, and high alignment with `SLICE-xxx` task boundaries.
- **Negative:** Requires gRPC-Web middleware on ASP.NET Core and Protobuf codegen in both `.NET` and `TypeScript`.
