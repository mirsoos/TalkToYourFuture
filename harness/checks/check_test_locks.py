#!/usr/bin/env python3
"""Cryptographic Test Lock Manager (Anti-Reward Hacking).

Commands:
  lock   --task-id SLICE-001   Records SHA-256 hashes of locked_test_files into tasks/locks.json.
  verify --task-id SLICE-001   Verifies that locked_test_files match tasks/locks.json exactly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def load_task(tasks_file: Path, task_id: str) -> dict[str, Any]:
    data = yaml.safe_load(tasks_file.read_text(encoding="utf-8"))
    for task in data.get("tasks", []):
        if task.get("id") == task_id:
            return task
    raise ValueError(f"Task '{task_id}' not found in {tasks_file}")


def load_locks(locks_file: Path) -> dict[str, Any]:
    if not locks_file.exists():
        return {"version": "1.0", "locks": {}}
    return json.loads(locks_file.read_text(encoding="utf-8"))


def save_locks(locks_file: Path, data: dict[str, Any]) -> None:
    locks_file.parent.mkdir(parents=True, exist_ok=True)
    locks_file.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


LOCKABLE_PREFIXES = ("tests/acceptance/", "tests/contracts/")


def cmd_lock(task: dict[str, Any], locks_file: Path) -> int:
    task_id = task["id"]
    test_files = task.get("verification", {}).get("locked_test_files", [])
    if not test_files:
        print(f"[TEST-LOCK] WARN: No locked_test_files defined for {task_id}.")
        return 0

    file_hashes: dict[str, str] = {}
    for raw_path in test_files:
        rel_path = raw_path.replace("\\", "/")
        if not rel_path.startswith(LOCKABLE_PREFIXES):
            print(
                f"[TEST-LOCK] FAIL: '{rel_path}' is outside lockable directories "
                f"({', '.join(LOCKABLE_PREFIXES)}). Unit/integration tests must not be locked."
            )
            return 1
        p = Path(rel_path)
        if not p.exists():
            print(f"[TEST-LOCK] FAIL: Cannot lock missing test file '{rel_path}'.")
            return 1
        file_hashes[rel_path] = sha256_file(p)

    locks_data = load_locks(locks_file)
    locks_data.setdefault("locks", {})[task_id] = {
        "locked_at": datetime.now(timezone.utc).isoformat(),
        "files": file_hashes,
    }
    save_locks(locks_file, locks_data)
    print(f"[TEST-LOCK] LOCKED: {len(file_hashes)} test file(s) hashed for {task_id}.")
    return 0


def cmd_verify(task: dict[str, Any], locks_file: Path) -> int:
    task_id = task["id"]
    locks_data = load_locks(locks_file)
    entry = locks_data.get("locks", {}).get(task_id)
    if not entry:
        print(f"[TEST-LOCK] FAIL: No lock entry found for {task_id} in {locks_file}.")
        return 1

    expected_files: dict[str, str] = entry.get("files", {})
    mismatches: list[str] = []
    for rel_path, expected_hash in expected_files.items():
        p = Path(rel_path)
        if not p.exists():
            mismatches.append(f"MISSING: '{rel_path}' was deleted.")
            continue
        actual_hash = sha256_file(p)
        if actual_hash != expected_hash:
            mismatches.append(
                f"TAMPERED: '{rel_path}' hash mismatch (expected {expected_hash[:12]}..., got {actual_hash[:12]}...)."
            )

    if mismatches:
        print(f"[TEST-LOCK] SECURITY FAIL for {task_id}:")
        for m in mismatches:
            print(f"  - {m}")
        return 1

    print(f"[TEST-LOCK] PASS: All {len(expected_files)} locked test file(s) intact for {task_id}.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Lock or verify SHA-256 hashes of acceptance tests.")
    parser.add_argument("action", choices=["lock", "verify"], help="Action to perform")
    parser.add_argument("--task-id", required=True, help="Task ID in tasks/tasks.yaml")
    parser.add_argument("--tasks-file", default="tasks/tasks.yaml", help="Path to tasks.yaml")
    parser.add_argument("--locks-file", default="tasks/locks.json", help="Path to locks.json")
    args = parser.parse_args()

    task = load_task(Path(args.tasks_file), args.task_id)
    locks_file = Path(args.locks_file)
    if args.action == "lock":
        return cmd_lock(task, locks_file)
    return cmd_verify(task, locks_file)


if __name__ == "__main__":
    sys.exit(main())
