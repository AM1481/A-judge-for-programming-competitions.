# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.verdict import judge

OK = {"compiled": True, "output": "x", "runtime": 0.1, "exit_code": 0}


class TestVerdictConditionCoverage(unittest.TestCase):

    def test_c1_true(self):
        self.assertEqual(judge({**OK, "compiled": False}, "x", 1.0), "Compile Error")

    def test_c1_false_c2_false_c3_false_c4_true(self):
        self.assertEqual(judge(OK, "x", 1.0), "Accepted")

    def test_c2_true(self):
        self.assertEqual(judge({**OK, "runtime": 1.5}, "x", 1.0), "Time Limit Exceeded")

    def test_c3_true(self):
        self.assertEqual(judge({**OK, "exit_code": 3}, "x", 1.0), "Runtime Error")

    def test_c4_false_c5_true(self):
        self.assertEqual(judge({**OK, "output": " x "}, "x", 1.0), "Presentation Error")

    def test_c4_false_c5_false(self):
        self.assertEqual(judge({**OK, "output": "y"}, "x", 1.0), "Wrong Answer")


if __name__ == "__main__":
    unittest.main()
