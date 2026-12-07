import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
from check_test_locks import cmd_lock, cmd_verify  # noqa: E402


class TestCheckTestLocks(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cwd = os.getcwd()
        os.chdir(self.tmp.name)

        Path("tests/acceptance").mkdir(parents=True)
        Path("tests/unit").mkdir(parents=True)
        self.acc_file = Path("tests/acceptance/test_login.py")
        self.acc_file.write_text("def test_login():\n    assert True\n", encoding="utf-8")

        self.unit_file = Path("tests/unit/test_helper.py")
        self.unit_file.write_text("def test_helper():\n    assert True\n", encoding="utf-8")

        self.locks_file = Path("tasks/locks.json")
        self.task = {
            "id": "SLICE-001",
            "verification": {"locked_test_files": ["tests/acceptance/test_login.py"]},
        }

    def tearDown(self) -> None:
        os.chdir(self.orig_cwd)
        self.tmp.cleanup()

    def test_lock_and_verify_pass(self) -> None:
        self.assertEqual(cmd_lock(self.task, self.locks_file), 0)
        self.assertEqual(cmd_verify(self.task, self.locks_file), 0)

    def test_verify_fails_when_locked_test_is_tampered(self) -> None:
        self.assertEqual(cmd_lock(self.task, self.locks_file), 0)
        # Simulate coder agent tampering with locked acceptance test
        self.acc_file.write_text("def test_login():\n    assert False  # tampered\n", encoding="utf-8")
        self.assertEqual(cmd_verify(self.task, self.locks_file), 1)

    def test_verify_fails_when_locked_test_is_deleted(self) -> None:
        self.assertEqual(cmd_lock(self.task, self.locks_file), 0)
        self.acc_file.unlink()
        self.assertEqual(cmd_verify(self.task, self.locks_file), 1)

    def test_lock_rejects_unit_test_directory(self) -> None:
        bad_task = {
            "id": "SLICE-002",
            "verification": {"locked_test_files": ["tests/unit/test_helper.py"]},
        }
        self.assertEqual(cmd_lock(bad_task, self.locks_file), 1)


if __name__ == "__main__":
    unittest.main()
