# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"

D = PlagiarismDetector()


class TestSymbolicExecution(unittest.TestCase):
    def test_S1_both_normalise_to_empty(self):
        self.assertEqual(D.calculate_similarity("# a", "   "), 100.0)

    def test_S2_first_normalises_to_empty(self):
        self.assertEqual(D.calculate_similarity("# a", "x"), 0.0)

    def test_S3_second_normalises_to_empty(self):
        self.assertEqual(D.calculate_similarity("x", "# a"), 0.0)

    def test_S4_both_not_empty_ratio_taken(self):
        self.assertEqual(D.calculate_similarity("abcde", "abcdx"), 80.0)

    def test_C1_no_existing_codes(self):
        self.assertEqual(D.check_plagiarism("x", {}), [])

    def test_C2_one_code_at_or_above_threshold(self):
        self.assertTrue(D.check_plagiarism("abcde", {"u": "abcdx"})[0]["plagiarism_detected"])

    def test_C3_one_code_below_threshold(self):
        self.assertFalse(D.check_plagiarism("abcde", {"u": "abcxx"})[0]["plagiarism_detected"])

    def test_C4_two_codes_mixed(self):
        r = D.check_plagiarism("abcde", {"a": "abcde", "b": "zzzzz"})
        self.assertEqual([x["plagiarism_detected"] for x in r], [True, False])

    def test_concolic_run1_identical_strings(self):
        self.assertEqual(D.calculate_similarity("ab", "ab"), 100.0)

    def test_concolic_negate_second_empty(self):
        self.assertEqual(D.calculate_similarity("ab", ""), 0.0)

    def test_concolic_negate_first_empty(self):
        self.assertEqual(D.calculate_similarity("", "ab"), 0.0)

    def test_concolic_negate_both_empty_false(self):
        self.assertEqual(D.calculate_similarity("", ""), 100.0)

    def test_concolic_negate_similarity_at_least_80(self):
        self.assertFalse(D.check_plagiarism("abcde", {"u": "abcxx"})[0]["plagiarism_detected"])


if __name__ == "__main__":
    unittest.main()
