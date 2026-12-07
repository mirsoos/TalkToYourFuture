# Architecture Blueprint: [Project Name]

> **Status:** Draft | Frozen (HITL Gate 2)  
> **Architecture-as-Code Config:** `tests/architecture/...`

## 1. Bounded Contexts & Module Boundaries
| Module | Responsibility | Allowed Dependencies | Forbidden Dependencies |
| :--- | :--- | :--- | :--- |
| `domain` | Core business rules & invariants | Standard library only | `infra`, `api`, `db` |
| `application` | Use-cases & orchestration | `domain` | `api` |
| `infrastructure` | DB, external APIs, queues | `domain`, `application` | `api` |
| `api` | HTTP/gRPC/CLI transport | `application` | `domain` internals |

## 2. Data Ownership & Persistence
- Database engine & isolation level
- Mandatory `Expand-and-Contract` migration policy

## 3. Interface Freeze Contracts
- Internal module interfaces and event schemas frozen before `SLICE-001`.

## 4. Architecture-as-Code Rules
- Describe the automated dependency rules enforced in `tests/architecture/`.
