# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"

D = PlagiarismDetector()


class TestBoundaryValue(unittest.TestCase):
    def test_similarity_exactly_80_is_flagged(self):
        r = D.check_plagiarism("abcde", {"u": "abcdx"})
        self.assertEqual((r[0]["similarity"], r[0]["plagiarism_detected"]), (80.0, True))

    def test_similarity_just_below_80_not_flagged(self):
        a = "a" * 39 + "b" * 10
        b = "a" * 39 + "c" * 10
        r = D.check_plagiarism(a, {"u": b})
        self.assertEqual(r[0]["similarity"], 79.59)
        self.assertFalse(r[0]["plagiarism_detected"])

    def test_similarity_just_above_80_flagged(self):
        a = "a" * 41 + "b" * 9
        b = "a" * 41 + "c" * 9
        r = D.check_plagiarism(a, {"u": b})
        self.assertEqual(r[0]["similarity"], 82.0)
        self.assertTrue(r[0]["plagiarism_detected"])

    def test_similarity_60_not_flagged(self):
        r = D.check_plagiarism("abcde", {"u": "abcxx"})
        self.assertEqual((r[0]["similarity"], r[0]["plagiarism_detected"]), (60.0, False))

    def test_similarity_100_flagged(self):
        self.assertTrue(D.check_plagiarism("abc", {"u": "abc"})[0]["plagiarism_detected"])

    def test_similarity_0_not_flagged(self):
        r = D.check_plagiarism("abc", {"u": "xyz"})
        self.assertEqual((r[0]["similarity"], r[0]["plagiarism_detected"]), (0.0, False))

    def test_single_equal_characters(self):
        self.assertEqual(D.calculate_similarity("a", "a"), 100.0)

    def test_single_different_characters(self):
        self.assertEqual(D.calculate_similarity("a", "b"), 0.0)

    def test_one_char_vs_empty(self):
        self.assertEqual(D.calculate_similarity("a", ""), 0.0)

    def test_empty_vs_empty(self):
        self.assertEqual(D.calculate_similarity("", ""), 100.0)

    def test_one_space_equals_empty(self):
        self.assertEqual(D.calculate_similarity(" ", ""), 100.0)

    def test_one_extra_character_at_end(self):
        self.assertLess(D.calculate_similarity("abcd", "abcde"), 100.0)

    def test_hash_only_equals_empty(self):
        self.assertEqual(D.calculate_similarity("#", ""), 100.0)

    def test_code_before_hash_kept(self):
        self.assertEqual(D.normalize_code("a#"), "a")

    def test_code_after_newline_kept(self):
        self.assertEqual(D.normalize_code("#\na"), "a")

    def test_very_long_identical_code(self):
        code = "x = 1\n" * 2000
        self.assertEqual(D.calculate_similarity(code, code), 100.0)

    def test_one_existing_code_one_result(self):
        self.assertEqual(len(D.check_plagiarism("a", {"u": "a"})), 1)

    def test_two_existing_codes_two_results(self):
        self.assertEqual(len(D.check_plagiarism("a", {"u": "a", "v": "b"})), 2)


if __name__ == "__main__":
    unittest.main()
