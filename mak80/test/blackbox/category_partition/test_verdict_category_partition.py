# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: judge() in verdict.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.verdict import judge

LIMIT = 2.0


def result(compiled=True, output="42\n", runtime=0.5, exit_code=0):
    return {"compiled": compiled, "output": output,
            "runtime": runtime, "exit_code": exit_code}


class TestVerdictCategoryPartition(unittest.TestCase):

    def test_not_compiled_gives_compile_error(self):
        self.assertEqual(judge(result(compiled=False), "42\n", LIMIT), "Compile Error")

    def test_over_time_limit_gives_time_limit_exceeded(self):
        self.assertEqual(judge(result(runtime=5.0), "42\n", LIMIT), "Time Limit Exceeded")

    def test_non_zero_exit_gives_runtime_error(self):
        self.assertEqual(judge(result(exit_code=1), "42\n", LIMIT), "Runtime Error")

    def test_identical_output_gives_accepted(self):
        self.assertEqual(judge(result(output="42\n"), "42\n", LIMIT), "Accepted")

    def test_whitespace_difference_gives_presentation_error(self):
        self.assertEqual(judge(result(output="4  2\n"), "4 2\n", LIMIT), "Presentation Error")

    def test_different_output_gives_wrong_answer(self):
        self.assertEqual(judge(result(output="7\n"), "42\n", LIMIT), "Wrong Answer")

    def test_empty_output_vs_expected_gives_wrong_answer(self):
        self.assertEqual(judge(result(output=""), "42\n", LIMIT), "Wrong Answer")

    def test_empty_output_and_empty_expected_is_accepted(self):
        self.assertEqual(judge(result(output=""), "", LIMIT), "Accepted")


if __name__ == "__main__":
    unittest.main()
