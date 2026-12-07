# Universal AI-Native Starter Repository

A project-agnostic, stack-agnostic template repository implementing the **5-Layer Universal Harness**, **Locked TDD**, **AST Repo-Map**, **Circuit Breaker**, and **4 HITL Gates** for zero-defect AI-assisted software engineering.

## Quickstart
1. Fill in `docs/intent.md`.
2. Configure your language/framework commands in `harness/adapters/stack-adapter.yaml`.
3. Generate & Red-Team machine-readable specs in `specs/` (HITL Gate 1).
4. Define vertical slices in `tasks/tasks.yaml` (HITL Gate 2).
5. Run the harness orchestrator for any task:
   ```bash
   python harness/orchestrator/runner.py --task-id SLICE-001
   ```
6. Lock acceptance tests after `Test-Writer` finishes:
   ```bash
   python harness/checks/check_test_locks.py lock --task-id SLICE-001
   ```
7. Generate the automated traceability matrix:
   ```bash
   python harness/checks/generate_traceability.py
   ```
