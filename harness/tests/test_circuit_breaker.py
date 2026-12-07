import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "orchestrator"))
from circuit_breaker import CircuitBreaker  # noqa: E402


class TestCircuitBreaker(unittest.TestCase):
    def test_trips_after_max_consecutive_failures(self) -> None:
        cb = CircuitBreaker(max_retries=3)
        tripped1, _ = cb.record_failure("SyntaxError line 1")
        tripped2, _ = cb.record_failure("TypeError line 2")
        tripped3, msg3 = cb.record_failure("AssertionError line 3")

        self.assertFalse(tripped1)
        self.assertFalse(tripped2)
        self.assertTrue(tripped3)
        self.assertIn("Circuit Breaker TRIPPED", msg3)

    def test_trips_early_on_repeated_identical_error(self) -> None:
        cb = CircuitBreaker(max_retries=5)
        tripped1, _ = cb.record_failure("Identical compiler error")
        tripped2, msg2 = cb.record_failure("Identical compiler error")

        self.assertFalse(tripped1)
        self.assertTrue(tripped2)
        self.assertIn("Identical error repeated twice", msg2)

    def test_success_resets_failure_counter(self) -> None:
        cb = CircuitBreaker(max_retries=2)
        tripped1, _ = cb.record_failure("Transient failure")
        self.assertFalse(tripped1)
        cb.record_success()
        tripped2, _ = cb.record_failure("New failure after reset")
        self.assertFalse(tripped2)

    def test_persists_and_loads_state_across_instances(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_file = Path(tmp) / "breaker.json"
            cb1 = CircuitBreaker.load(state_file, "SLICE-001", max_retries=3)
            tripped1, _ = cb1.record_failure("Same error")
            cb1.save(state_file, "SLICE-001")
            self.assertFalse(tripped1)

            cb2 = CircuitBreaker.load(state_file, "SLICE-001", max_retries=3)
            tripped2, msg2 = cb2.record_failure("Same error")
            self.assertTrue(tripped2)
            self.assertIn("Identical error repeated twice", msg2)


if __name__ == "__main__":
    unittest.main()
