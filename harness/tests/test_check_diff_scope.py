import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
from check_diff_scope import check_scope, matches_any  # noqa: E402


class TestCheckDiffScope(unittest.TestCase):
    def setUp(self) -> None:
        self.allowed = ["src/auth/**", "tests/unit/**"]
        self.forbidden = ["harness/**", "tests/acceptance/**", "tasks/locks.json"]

    def test_pass_when_all_files_in_allowed_scope(self) -> None:
        changed = ["src/auth/service.py", "tests/unit/test_auth_unit.py"]
        ok, violations = check_scope(changed, self.allowed, self.forbidden)
        self.assertTrue(ok)
        self.assertEqual(violations, [])

    def test_fail_on_out_of_scope_file(self) -> None:
        changed = ["src/auth/service.py", "src/billing/invoice.py"]
        ok, violations = check_scope(changed, self.allowed, self.forbidden)
        self.assertFalse(ok)
        self.assertEqual(len(violations), 1)
        self.assertIn("OUT_OF_SCOPE", violations[0])
        self.assertIn("src/billing/invoice.py", violations[0])

    def test_fail_on_forbidden_file_even_if_wildcard_allowed(self) -> None:
        broad_allowed = ["**"]
        changed = ["harness/checks/check_diff_scope.py", "tests/acceptance/test_login.py", "tasks/locks.json"]
        ok, violations = check_scope(changed, broad_allowed, self.forbidden)
        self.assertFalse(ok)
        self.assertEqual(len(violations), 3)
        for v in violations:
            self.assertIn("FORBIDDEN", v)

    def test_matches_any_recursive_glob(self) -> None:
        self.assertTrue(matches_any("src/auth/deep/nested/file.py", ["src/auth/**"]))
        self.assertFalse(matches_any("src/other/file.py", ["src/auth/**"]))


if __name__ == "__main__":
    unittest.main()
