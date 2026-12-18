# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.verdict import judge

OK = {"compiled": True, "output": "a b", "runtime": 1.0, "exit_code": 0}


class TestVerdictStatementCoverage(unittest.TestCase):

    def test_stmt_compile_error(self):
        self.assertEqual(judge({**OK, "compiled": False}, "a b", 2.0), "Compile Error")

    def test_stmt_time_limit(self):
        self.assertEqual(judge({**OK, "runtime": 3.0}, "a b", 2.0), "Time Limit Exceeded")

    def test_stmt_runtime_error(self):
        self.assertEqual(judge({**OK, "exit_code": 139}, "a b", 2.0), "Runtime Error")

    def test_stmt_accepted(self):
        self.assertEqual(judge(OK, "a b", 2.0), "Accepted")

    def test_stmt_presentation_error_runs_normalise(self):
        self.assertEqual(judge({**OK, "output": "a  b"}, "a b", 2.0), "Presentation Error")

    def test_stmt_wrong_answer(self):
        self.assertEqual(judge({**OK, "output": "c"}, "a b", 2.0), "Wrong Answer")


if __name__ == "__main__":
    unittest.main()
