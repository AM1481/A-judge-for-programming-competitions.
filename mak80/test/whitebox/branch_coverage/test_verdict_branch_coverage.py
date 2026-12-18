# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.verdict import judge

OK = {"compiled": True, "output": "a b", "runtime": 1.0, "exit_code": 0}


class TestVerdictBranchCoverage(unittest.TestCase):

    def test_d1_true(self):
        self.assertEqual(judge({**OK, "compiled": False}, "a b", 2.0), "Compile Error")

    def test_d1_false_d2_true(self):
        self.assertEqual(judge({**OK, "runtime": 9}, "a b", 2.0), "Time Limit Exceeded")

    def test_d2_false_d3_true(self):
        self.assertEqual(judge({**OK, "exit_code": 1}, "a b", 2.0), "Runtime Error")

    def test_d3_false_d4_true(self):
        self.assertEqual(judge(OK, "a b", 2.0), "Accepted")

    def test_d4_false_d5_true(self):
        self.assertEqual(judge({**OK, "output": "a\nb"}, "a b", 2.0), "Presentation Error")

    def test_d5_false(self):
        self.assertEqual(judge({**OK, "output": "zzz"}, "a b", 2.0), "Wrong Answer")


if __name__ == "__main__":
    unittest.main()
