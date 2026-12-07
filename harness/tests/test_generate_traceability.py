import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
from generate_traceability import generate_markdown  # noqa: E402


class TestGenerateTraceability(unittest.TestCase):
    def test_generates_matrix_with_lock_and_commit_status(self) -> None:
        tasks_data = {
            "tasks": [
                {
                    "id": "SLICE-001",
                    "title": "User login",
                    "risk_level": "HIGH",
                    "spec_refs": ["specs/behaviors/login.feature"],
                    "verification": {"locked_test_files": ["tests/acceptance/test_login.py"]},
                    "state": {"status": "MERGED", "assigned_commit": "abc1234"},
                },
                {
                    "id": "SLICE-002",
                    "title": "Create order",
                    "risk_level": "MEDIUM",
                    "spec_refs": ["specs/api/orders.yaml"],
                    "verification": {"locked_test_files": []},
                    "state": {"status": "READY", "assigned_commit": None},
                },
            ]
        }
        locks_data = {"locks": {"SLICE-001": {"files": {"tests/acceptance/test_login.py": "deadbeef"}}}}

        md = generate_markdown(tasks_data, locks_data)
        self.assertIn("| `SLICE-001` | User login | `HIGH` |", md)
        self.assertIn("| `LOCKED` | `MERGED` | `abc1234` |", md)
        self.assertIn("| `SLICE-002` | Create order | `MEDIUM` |", md)
        self.assertIn("| `UNLOCKED` | `READY` | `-` |", md)


if __name__ == "__main__":
    unittest.main()
