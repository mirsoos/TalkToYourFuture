# Production Operations Runbook: [Project Name]

> **Linked Release Gate:** HITL Gate 4 (Production-Readiness)

## 1. Service Level Indicators (SLIs) & Objectives (SLOs)
| Metric | Target (SLO) | Auto-Rollback Threshold |
| :--- | :--- | :--- |
| Error Rate (5xx) | `< 0.1%` | `>= 1.0%` for 2 minutes |
| Latency (p99) | `< 200ms` | `>= 500ms` for 3 minutes |
| Saturation (CPU/Mem) | `< 75%` | `>= 90%` for 5 minutes |

## 2. Feature Flags & Kill Switches
- List all active feature flags and how to disable each in `< 30s`.

## 3. Canary & Auto-Rollback Procedure
1. Canary starts at `5%` traffic.
2. Automated SLI check runs every `60s`.
3. On threshold breach, `release-canary.yml` / deployment controller reverts traffic to `0%` and restores previous stable tag.

## 4. Database Rollback Safety (`Expand-and-Contract`)
- Confirm all migrations in this release are backward-compatible with `N-1` application code.

## 5. Escalation & Incident Response
- Primary On-Call / Human Owner: `@human-owner`
- Audit Logs & Telemetry: OpenTelemetry / JSONL trace location
