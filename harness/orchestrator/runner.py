#!/usr/bin/env python3
"""Deterministic Harness Orchestrator (Layer 1).

Executes the verification pipeline for a task from tasks/tasks.yaml using the
stack-agnostic commands in harness/adapters/stack-adapter.yaml, enforcing
diff scope, cryptographic test locks, and the Circuit Breaker.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

# Allow importing sibling module when invoked directly
sys.path.insert(0, str(Path(__file__).resolve().parent))
from circuit_breaker import CircuitBreaker  # noqa: E402


def load_yaml(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def find_task(tasks_data: dict[str, Any], task_id: str) -> dict[str, Any]:
    for task in tasks_data.get("tasks", []):
        if task.get("id") == task_id:
            return task
    raise ValueError(f"Task '{task_id}' not found.")


def run_shell(cmd: str) -> tuple[int, str]:
    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    combined = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, combined.strip()


def run_gate(
    gate_name: str,
    task_id: str,
    adapter: dict[str, Any],
    base_ref: str | None = None,
) -> tuple[bool, str]:
    """Dispatch a deterministic Layer 4 gate by name."""
    if gate_name == "diff_scope":
        cmd = f"{sys.executable} harness/checks/check_diff_scope.py --task-id {task_id}"
        if base_ref:
            cmd += f" --base-ref {base_ref}"
        rc, out = run_shell(cmd)
        return rc == 0, out

    if gate_name == "test_lock_integrity":
        rc, out = run_shell(f"{sys.executable} harness/checks/check_test_locks.py verify --task-id {task_id}")
        return rc == 0, out

    commands = adapter.get("commands", {})
    if gate_name not in commands:
        return False, f"[ORCHESTRATOR] Unknown gate '{gate_name}' in stack-adapter.yaml."

    cmd = commands[gate_name].get("cmd", "")
    rc, out = run_shell(cmd)
    return rc == 0, out


def verify_task(
    task_id: str,
    tasks_file: Path,
    adapter_file: Path,
    base_ref: str | None = None,
    state_file: Path | None = None,
    reset_breaker: bool = False,
) -> int:
    tasks_data = load_yaml(tasks_file)
    adapter = load_yaml(adapter_file)
    task = find_task(tasks_data, task_id)

    defaults = tasks_data.get("defaults", {})
    max_retries = int(defaults.get("max_retries", 3))
    if state_file is not None and not reset_breaker:
        breaker = CircuitBreaker.load(state_file, task_id, max_retries=max_retries)
    else:
        breaker = CircuitBreaker(max_retries=max_retries)
        if state_file is not None and reset_breaker:
            breaker.save(state_file, task_id)

    gates = task.get("verification", {}).get("required_gates", [])
    print(f"[ORCHESTRATOR] Running {len(gates)} deterministic gates for {task_id}...")

    for gate in gates:
        ok, output = run_gate(gate, task_id, adapter, base_ref=base_ref)
        print(f"--- Gate: {gate} -> {'PASS' if ok else 'FAIL'} ---")
        if output:
            print(output)
        if not ok:
            tripped, msg = breaker.record_failure(output)
            if state_file is not None:
                breaker.save(state_file, task_id)
            print(f"[ORCHESTRATOR] {msg}")
            if tripped:
                return 2  # Escalate to HITL
            return 1  # Retryable failure

    breaker.record_success()
    if state_file is not None:
        breaker.save(state_file, task_id)
    print(f"[ORCHESTRATOR] ALL GATES PASSED for {task_id}. Ready for Reviewer / HITL Gate 3.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic verification gates for a task.")
    parser.add_argument("--task-id", required=True, help="Task ID in tasks/tasks.yaml")
    parser.add_argument("--tasks-file", default="tasks/tasks.yaml")
    parser.add_argument("--adapter-file", default="harness/adapters/stack-adapter.yaml")
    parser.add_argument("--base-ref", default=None, help="Optional git base ref for diff scope check")
    parser.add_argument(
        "--state-file",
        default=".harness-state/circuit_breaker.json",
        help="Path to persist circuit breaker state across runs (empty string disables)",
    )
    parser.add_argument(
        "--reset-breaker",
        action="store_true",
        help="Reset persisted circuit breaker state before running gates",
    )
    args = parser.parse_args()
    state_path = Path(args.state_file) if args.state_file else None
    return verify_task(
        args.task_id,
        Path(args.tasks_file),
        Path(args.adapter_file),
        base_ref=args.base_ref,
        state_file=state_path,
        reset_breaker=args.reset_breaker,
    )


if __name__ == "__main__":
    sys.exit(main())
