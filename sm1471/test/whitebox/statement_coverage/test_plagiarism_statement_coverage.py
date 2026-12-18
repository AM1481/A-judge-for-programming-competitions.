# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"

D = PlagiarismDetector()


class TestStatementCoverage(unittest.TestCase):
    def test_normalize_statements(self):
        self.assertEqual(D.normalize_code("A b # c"), "ab")

    def test_both_empty_statement(self):
        self.assertEqual(D.calculate_similarity("", ""), 100.0)

    def test_one_empty_statement(self):
        self.assertEqual(D.calculate_similarity("", "a"), 0.0)

    def test_ratio_and_round_statements(self):
        self.assertEqual(D.calculate_similarity("abcde", "abcdx"), 80.0)

    def test_check_loop_statements(self):
        r = D.check_plagiarism("abcde", {"u": "abcdx"})
        self.assertEqual(r, [{"user_id": "u", "similarity": 80.0, "plagiarism_detected": True}])

    def test_check_empty_loop_statement(self):
        self.assertEqual(D.check_plagiarism("a", {}), [])


if __name__ == "__main__":
    unittest.main()
