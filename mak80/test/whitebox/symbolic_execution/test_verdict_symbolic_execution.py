# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.verdict import judge


def res(c, o, r, x):
    return {"compiled": c, "output": o, "runtime": r, "exit_code": x}


class TestVerdictSymbolicExecution(unittest.TestCase):

    def test_path1_not_c(self):
        self.assertEqual(judge(res(False, "a", 0, 0), "a", 1), "Compile Error")

    def test_path2_c_and_r_gt_L(self):
        self.assertEqual(judge(res(True, "a", 2, 0), "a", 1), "Time Limit Exceeded")

    def test_path3_c_r_le_L_x_ne_0(self):
        self.assertEqual(judge(res(True, "a", 1, 1), "a", 1), "Runtime Error")

    def test_path4_o_eq_e(self):
        self.assertEqual(judge(res(True, "a", 0, 0), "a", 1), "Accepted")

    def test_path5_normalised_equal(self):
        self.assertEqual(judge(res(True, "a  b", 0, 0), "a b", 1), "Presentation Error")

    def test_path6_normalised_different(self):
        self.assertEqual(judge(res(True, "a", 0, 0), "b", 1), "Wrong Answer")

    def test_concolic_run(self):
        inputs = [
            (res(True, "a", 0, 0), "a", 1),
            (res(True, "a", 0, 0), "b", 1),
            (res(True, "a b", 0, 0), "a  b", 1),
            (res(True, "a", 0, 3), "a", 1),
            (res(True, "a", 9, 0), "a", 1),
            (res(False, "a", 0, 0), "a", 1),
        ]
        expected = ["Accepted", "Wrong Answer", "Presentation Error",
                    "Runtime Error", "Time Limit Exceeded", "Compile Error"]
        self.assertEqual([judge(*i) for i in inputs], expected)


if __name__ == "__main__":
    unittest.main()
