# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"

D = PlagiarismDetector()


class TestConditionCoverage(unittest.TestCase):
    def test_first_empty_second_not_empty(self):
        self.assertEqual(D.calculate_similarity("", "a"), 0.0)

    def test_first_not_empty_second_empty(self):
        self.assertEqual(D.calculate_similarity("a", ""), 0.0)

    def test_first_empty_second_empty(self):
        self.assertEqual(D.calculate_similarity("", ""), 100.0)

    def test_neither_empty(self):
        self.assertEqual(D.calculate_similarity("a", "a"), 100.0)

    def test_empty_after_normalising_whitespace(self):
        self.assertEqual(D.calculate_similarity("  ", "a"), 0.0)

    def test_empty_after_normalising_comment(self):
        self.assertEqual(D.calculate_similarity("a", "# x"), 0.0)

    def test_similarity_below_threshold(self):
        self.assertFalse(D.check_plagiarism("abcde", {"u": "abxxx"})[0]["plagiarism_detected"])

    def test_similarity_equal_threshold(self):
        self.assertTrue(D.check_plagiarism("abcde", {"u": "abcdx"})[0]["plagiarism_detected"])

    def test_similarity_above_threshold(self):
        self.assertTrue(D.check_plagiarism("abcde", {"u": "abcde"})[0]["plagiarism_detected"])


if __name__ == "__main__":
    unittest.main()
