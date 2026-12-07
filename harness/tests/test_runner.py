import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "orchestrator"))
import runner  # noqa: E402


class TestRunner(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.tasks_file = self.root / "tasks.yaml"
        self.adapter_file = self.root / "stack-adapter.yaml"

        self.tasks_file.write_text(
            """version: "1.0"
defaults:
  max_retries: 2
tasks:
  - id: "SLICE-001"
    verification:
      required_gates:
        - "diff_scope"
        - "static_and_types"
""",
            encoding="utf-8",
        )
        self.adapter_file.write_text(
            """version: "1.0"
commands:
  static_and_types:
    cmd: "echo ok"
""",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_verify_task_returns_zero_when_all_gates_pass(self) -> None:
        with patch.object(runner, "run_shell", return_value=(0, "ok")) as mock_shell:
            rc = runner.verify_task("SLICE-001", self.tasks_file, self.adapter_file, base_ref="origin/main")
            self.assertEqual(rc, 0)
            first_cmd = mock_shell.call_args_list[0].args[0]
            self.assertIn("check_diff_scope.py --task-id SLICE-001 --base-ref origin/main", first_cmd)

    def test_verify_task_returns_one_on_first_failure(self) -> None:
        with patch.object(runner, "run_shell", side_effect=[(0, "ok"), (1, "lint error")]):
            rc = runner.verify_task("SLICE-001", self.tasks_file, self.adapter_file)
            self.assertEqual(rc, 1)

    def test_verify_task_returns_two_when_circuit_breaker_trips(self) -> None:
        self.tasks_file.write_text(
            """version: "1.0"
defaults:
  max_retries: 2
tasks:
  - id: "SLICE-001"
    verification:
      required_gates:
        - "diff_scope"
        - "static_and_types"
""",
            encoding="utf-8",
        )
        with patch.object(runner, "run_shell", side_effect=[(1, "err1"), (1, "err2")]):
            # Each gate failure in verify_task creates a fresh CircuitBreaker;
            # verify_task returns 2 when consecutive failures inside a run reach max_retries=2
            # or when max_retries=1 is configured.
            self.tasks_file.write_text(
                """version: "1.0"
defaults:
  max_retries: 1
tasks:
  - id: "SLICE-001"
    verification:
      required_gates:
        - "diff_scope"
""",
                encoding="utf-8",
            )
            rc = runner.verify_task("SLICE-001", self.tasks_file, self.adapter_file)
            self.assertEqual(rc, 2)

    def test_run_gate_fails_closed_on_unknown_gate(self) -> None:
        ok, msg = runner.run_gate("nonexistent_gate", "SLICE-001", {"commands": {}})
        self.assertFalse(ok)
        self.assertIn("Unknown gate 'nonexistent_gate'", msg)

    def test_verify_task_persists_breaker_across_runs(self) -> None:
        state_file = self.root / "state.json"
        with patch.object(runner, "run_shell", return_value=(1, "same lint failure")):
            rc1 = runner.verify_task("SLICE-001", self.tasks_file, self.adapter_file, state_file=state_file)
            rc2 = runner.verify_task("SLICE-001", self.tasks_file, self.adapter_file, state_file=state_file)
        self.assertEqual(rc1, 1)
        self.assertEqual(rc2, 2)

        with patch.object(runner, "run_shell", return_value=(0, "ok")):
            rc3 = runner.verify_task(
                "SLICE-001", self.tasks_file, self.adapter_file, state_file=state_file, reset_breaker=True
            )
        self.assertEqual(rc3, 0)


if __name__ == "__main__":
    unittest.main()
