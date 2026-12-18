# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"

D = PlagiarismDetector()


class TestBranchCoverage(unittest.TestCase):
    def test_both_empty_branch_true(self):
        self.assertEqual(D.calculate_similarity("", ""), 100.0)

    def test_both_empty_branch_false_one_empty_true(self):
        self.assertEqual(D.calculate_similarity("a", ""), 0.0)

    def test_one_empty_branch_false_goes_to_ratio(self):
        self.assertEqual(D.calculate_similarity("ab", "ab"), 100.0)

    def test_flag_branch_true(self):
        self.assertTrue(D.check_plagiarism("abc", {"u": "abc"})[0]["plagiarism_detected"])

    def test_flag_branch_false(self):
        self.assertFalse(D.check_plagiarism("abc", {"u": "xyz"})[0]["plagiarism_detected"])

    def test_loop_not_entered(self):
        self.assertEqual(D.check_plagiarism("abc", {}), [])

    def test_loop_entered_once(self):
        self.assertEqual(len(D.check_plagiarism("abc", {"u": "abc"})), 1)

    def test_loop_entered_many_times(self):
        self.assertEqual(len(D.check_plagiarism("abc", {1: "a", 2: "b", 3: "c", 4: "abc"})), 4)


if __name__ == "__main__":
    unittest.main()
