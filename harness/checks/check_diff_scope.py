#!/usr/bin/env python3
"""Mechanical Git Diff Scope Checker.

Verifies that every modified/added/deleted file in the current git diff
falls strictly within `allowed_files` and never touches `forbidden_files`
for a given task ID in `tasks/tasks.yaml`.
"""

from __future__ import annotations

import argparse
import fnmatch
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml


def load_task(tasks_file: Path, task_id: str) -> dict[str, Any]:
    """Load a specific task definition from tasks.yaml."""
    data = yaml.safe_load(tasks_file.read_text(encoding="utf-8"))
    for task in data.get("tasks", []):
        if task.get("id") == task_id:
            return task
    raise ValueError(f"Task '{task_id}' not found in {tasks_file}")


def get_changed_files(base_ref: str | None = None) -> list[str]:
    """Return list of changed file paths relative to repo root."""
    if base_ref:
        cmd = ["git", "diff", "--name-only", f"{base_ref}...HEAD"]
    else:
        # Check both staged and unstaged changes against HEAD
        cmd = ["git", "diff", "--name-only", "HEAD"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    files = [line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()]

    # Also include untracked files
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    )
    for line in untracked.stdout.splitlines():
        path = line.strip().replace("\\", "/")
        if path and path not in files:
            files.append(path)
    return files


def matches_any(path: str, patterns: list[str]) -> bool:
    """Check if path matches any glob pattern (supports ** directory wildcards)."""
    for pattern in patterns:
        norm_pat = pattern.replace("\\", "/")
        if fnmatch.fnmatch(path, norm_pat):
            return True
        if norm_pat.endswith("/**"):
            prefix = norm_pat[:-3]
            if path.startswith(prefix + "/") or path == prefix:
                return True
    return False


def check_scope(changed_files: list[str], allowed: list[str], forbidden: list[str]) -> tuple[bool, list[str]]:
    """Validate changed files against allowed and forbidden glob lists."""
    violations: list[str] = []
    for fpath in changed_files:
        if matches_any(fpath, forbidden):
            violations.append(f"FORBIDDEN: '{fpath}' matches forbidden_files policy.")
        elif not matches_any(fpath, allowed):
            violations.append(f"OUT_OF_SCOPE: '{fpath}' is not in allowed_files.")
    return len(violations) == 0, violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Check git diff against task allowed/forbidden files.")
    parser.add_argument("--task-id", required=True, help="Task ID in tasks/tasks.yaml")
    parser.add_argument("--tasks-file", default="tasks/tasks.yaml", help="Path to tasks.yaml")
    parser.add_argument("--base-ref", default=None, help="Optional git base ref (e.g. origin/main)")
    args = parser.parse_args()

    task = load_task(Path(args.tasks_file), args.task_id)
    scope = task.get("scope", {})
    allowed = scope.get("allowed_files", [])
    forbidden = scope.get("forbidden_files", [])

    changed = get_changed_files(args.base_ref)
    if not changed:
        print(f"[DIFF-SCOPE] PASS: No changed files for task {args.task_id}.")
        return 0

    ok, violations = check_scope(changed, allowed, forbidden)
    if ok:
        print(f"[DIFF-SCOPE] PASS: All {len(changed)} changed file(s) are within allowed scope.")
        return 0

    print(f"[DIFF-SCOPE] FAIL: {len(violations)} scope violation(s) detected:")
    for v in violations:
        print(f"  - {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
