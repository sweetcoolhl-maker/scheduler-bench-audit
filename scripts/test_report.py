import tempfile
from pathlib import Path
import unittest
from report import sign_test, validate, rows, samples


class ReportTests(unittest.TestCase):
    def test_matches_instrumentation(self):
        validate(rows("coverage.csv"), rows("shapes.csv"))

    def test_detects_missing_shape(self):
        with self.assertRaises(ValueError):
            validate(rows("coverage.csv"), rows("shapes.csv")[1:])

    def test_detects_bad_estimate(self):
        data = rows("shapes.csv")
        data[0]["avoidable_slots_or_checks"] = "-1"
        with self.assertRaises(ValueError):
            validate(rows("coverage.csv"), data)

    def test_rejects_incomplete_samples(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample"
            p.write_text("BenchmarkX 1 5 ns/op 0 B/op 0 allocs/op\n"*9)
            with self.assertRaises(ValueError):
                samples(p)

    def test_sign_test(self):
        self.assertEqual(sign_test([2]*10, [1]*8+[3]*2), (8, 10, 0.109375))
        self.assertEqual(sign_test([1], [1]), (0, 0, 1))
        self.assertEqual(sign_test([1]*5, [2]*5), (0, 5, 0.0625))
        with self.assertRaises(ValueError):
            sign_test([1], [])

    def test_rejects_wrong_workload_and_zero_measurements(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample"
            for name, count, duration in [
                ("BenchmarkOther", 1, 5),
                ("BenchmarkHyperNodeGradientFnPerformance", 0, 5),
                ("BenchmarkHyperNodeGradientFnPerformance", 1, 0),
            ]:
                with self.subTest(name=name, count=count, duration=duration):
                    p.write_text(f"{name} {count} {duration} ns/op 0 B/op 0 allocs/op\n"*10)
                    with self.assertRaises(ValueError):
                        samples(p, "gradient")
