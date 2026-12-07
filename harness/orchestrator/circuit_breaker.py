#!/usr/bin/env python3
"""Circuit Breaker for Task Execution.

Prevents infinite LLM retry loops by halting execution after N consecutive
failures or repeated identical error signatures, escalating to HITL.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class CircuitBreaker:
    max_retries: int = 3
    consecutive_failures: int = 0
    last_error_hashes: list[str] = field(default_factory=list)

    @classmethod
    def load(cls, state_file: Path, task_id: str, max_retries: int = 3) -> CircuitBreaker:
        """Load persisted breaker state for a task, or return a fresh instance."""
        if not state_file.exists():
            return cls(max_retries=max_retries)
        try:
            raw: dict[str, Any] = json.loads(state_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return cls(max_retries=max_retries)
        entry = raw.get(task_id, {})
        return cls(
            max_retries=max_retries,
            consecutive_failures=int(entry.get("consecutive_failures", 0)),
            last_error_hashes=list(entry.get("last_error_hashes", [])),
        )

    def save(self, state_file: Path, task_id: str) -> None:
        """Persist breaker state for a task to disk."""
        data: dict[str, Any] = {}
        if state_file.exists():
            try:
                data = json.loads(state_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                data = {}
        data[task_id] = {
            "consecutive_failures": self.consecutive_failures,
            "last_error_hashes": self.last_error_hashes,
        }
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def record_success(self) -> None:
        """Reset failure counters on a clean pass."""
        self.consecutive_failures = 0
        self.last_error_hashes.clear()

    def record_failure(self, error_output: str) -> tuple[bool, str]:
        """Record a failure and return (should_trip, reason)."""
        self.consecutive_failures += 1
        err_hash = hashlib.sha256(error_output.strip().encode("utf-8")).hexdigest()[:16]
        self.last_error_hashes.append(err_hash)

        if self.consecutive_failures >= self.max_retries:
            return True, (
                f"Circuit Breaker TRIPPED: {self.consecutive_failures} consecutive failures "
                f"(limit={self.max_retries}). Escalating to Human-in-the-Loop."
            )

        if len(self.last_error_hashes) >= 2 and self.last_error_hashes[-1] == self.last_error_hashes[-2]:
            return True, (
                f"Circuit Breaker TRIPPED: Identical error repeated twice (hash={err_hash}). "
                "Agent is stuck; escalating to Human-in-the-Loop."
            )

        return False, f"Failure {self.consecutive_failures}/{self.max_retries} recorded (hash={err_hash})."
