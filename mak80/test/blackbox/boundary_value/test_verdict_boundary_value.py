# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.verdict import judge

LIMIT = 2.0


def result(runtime=0.5, exit_code=0, output="1\n"):
    return {"compiled": True, "output": output,
            "runtime": runtime, "exit_code": exit_code}


class TestVerdictBoundaryValue(unittest.TestCase):

    def test_runtime_just_below_limit(self):
        self.assertEqual(judge(result(runtime=1.999), "1\n", LIMIT), "Accepted")

    def test_runtime_exactly_at_limit_is_allowed(self):
        self.assertEqual(judge(result(runtime=2.0), "1\n", LIMIT), "Accepted")

    def test_runtime_just_above_limit(self):
        self.assertEqual(judge(result(runtime=2.001), "1\n", LIMIT), "Time Limit Exceeded")

    def test_runtime_zero(self):
        self.assertEqual(judge(result(runtime=0.0), "1\n", LIMIT), "Accepted")

    def test_exit_code_zero_is_success(self):
        self.assertEqual(judge(result(exit_code=0), "1\n", LIMIT), "Accepted")

    def test_exit_code_one_is_runtime_error(self):
        self.assertEqual(judge(result(exit_code=1), "1\n", LIMIT), "Runtime Error")

    def test_exit_code_minus_one_is_runtime_error(self):
        self.assertEqual(judge(result(exit_code=-1), "1\n", LIMIT), "Runtime Error")

    def test_time_limit_zero_and_runtime_zero(self):
        self.assertEqual(judge(result(runtime=0.0), "1\n", 0.0), "Accepted")


if __name__ == "__main__":
    unittest.main()
