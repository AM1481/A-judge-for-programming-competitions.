# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: PlagiarismDetector (normalize_code, calculate_similarity, check_plagiarism) in plagiarism_detector.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.plagiarism_detector import PlagiarismDetector

ADD = "def add(a, b):\n    return a + b\n"
MUL = "def multiply(a, b):\n    return a * b\n"


class TestNormalize(unittest.TestCase):
    def setUp(self):
        self.d = PlagiarismDetector()

    def test_whitespace_removed(self):
        self.assertEqual(self.d.normalize_code("a  b\n\tc"), "abc")

    def test_lowercased(self):
        self.assertEqual(self.d.normalize_code("ABC"), "abc")

    def test_comment_removed(self):
        self.assertEqual(self.d.normalize_code("x = 1  # note"), "x=1")

    def test_comment_only_line_removed(self):
        self.assertEqual(self.d.normalize_code("# just a comment\nx"), "x")

    def test_empty_string(self):
        self.assertEqual(self.d.normalize_code(""), "")

    def test_only_whitespace(self):
        self.assertEqual(self.d.normalize_code("  \n\t "), "")

    def test_only_comment(self):
        self.assertEqual(self.d.normalize_code("# nothing"), "")

    def test_hash_inside_string_is_treated_as_comment(self):
        self.assertEqual(self.d.normalize_code('s = "a#b"'), 's="a')

    def test_comment_ends_at_line_end(self):
        self.assertEqual(self.d.normalize_code("a # c1\nb # c2\nc"), "abc")


class TestSimilarity(unittest.TestCase):
    def setUp(self):
        self.d = PlagiarismDetector()

    def test_identical_code_is_100(self):
        self.assertEqual(self.d.calculate_similarity(ADD, ADD), 100.0)

    def test_different_spacing_is_100(self):
        self.assertEqual(self.d.calculate_similarity("def f(): return 1", "def  f( ):\n  return   1"), 100.0)

    def test_different_case_is_100(self):
        self.assertEqual(self.d.calculate_similarity("RETURN X", "return x"), 100.0)

    def test_different_comments_is_100(self):
        self.assertEqual(self.d.calculate_similarity("x = 1  # one", "x = 1  # uno"), 100.0)

    def test_renamed_function_is_less_than_100(self):
        self.assertLess(self.d.calculate_similarity(ADD, MUL), 100.0)

    def test_completely_different_is_low(self):
        self.assertLess(self.d.calculate_similarity("aaaaaa", "zzzzzz"), 10)

    def test_both_empty_is_100(self):
        self.assertEqual(self.d.calculate_similarity("", ""), 100.0)

    def test_empty_and_whitespace_is_100(self):
        self.assertEqual(self.d.calculate_similarity("", "   \n"), 100.0)

    def test_both_comment_only_is_100(self):
        self.assertEqual(self.d.calculate_similarity("# a", "# b"), 100.0)

    def test_first_empty_is_0(self):
        self.assertEqual(self.d.calculate_similarity("", ADD), 0.0)

    def test_second_empty_is_0(self):
        self.assertEqual(self.d.calculate_similarity(ADD, ""), 0.0)

    def test_code_vs_comment_only_is_0(self):
        self.assertEqual(self.d.calculate_similarity(ADD, "# nothing here"), 0.0)

    def test_similarity_is_symmetric(self):
        self.assertEqual(self.d.calculate_similarity(ADD, MUL), self.d.calculate_similarity(MUL, ADD))

    def test_result_has_at_most_two_decimals(self):
        value = self.d.calculate_similarity("abcdefg", "abcxefg")
        self.assertEqual(value, round(value, 2))

    def test_result_is_between_0_and_100(self):
        value = self.d.calculate_similarity("hello world", "help word")
        self.assertTrue(0 <= value <= 100)


class TestCheckPlagiarism(unittest.TestCase):
    def setUp(self):
        self.d = PlagiarismDetector()

    def test_no_existing_codes_gives_empty_list(self):
        self.assertEqual(self.d.check_plagiarism(ADD, {}), [])

    def test_copy_is_flagged(self):
        r = self.d.check_plagiarism(ADD, {"u1": ADD})
        self.assertEqual(r, [{"user_id": "u1", "similarity": 100.0, "plagiarism_detected": True}])

    def test_different_code_not_flagged(self):
        r = self.d.check_plagiarism("aaaaaaaa", {"u1": "zzzzzzzz"})
        self.assertFalse(r[0]["plagiarism_detected"])

    def test_several_users_keep_order(self):
        r = self.d.check_plagiarism(ADD, {"a": ADD, "b": MUL, "c": ADD})
        self.assertEqual([x["user_id"] for x in r], ["a", "b", "c"])

    def test_mixed_flags(self):
        r = self.d.check_plagiarism("aaaaaaaa", {"copy": "aaaaaaaa", "other": "zzzzzzzz"})
        self.assertEqual([x["plagiarism_detected"] for x in r], [True, False])

    def test_each_result_has_three_keys(self):
        r = self.d.check_plagiarism(ADD, {"u": ADD})
        self.assertEqual(set(r[0]), {"user_id", "similarity", "plagiarism_detected"})

    def test_empty_submission_vs_code_not_flagged(self):
        r = self.d.check_plagiarism("", {"u": ADD})
        self.assertEqual((r[0]["similarity"], r[0]["plagiarism_detected"]), (0.0, False))

    def test_empty_submission_vs_empty_is_flagged(self):
        r = self.d.check_plagiarism("", {"u": ""})
        self.assertEqual((r[0]["similarity"], r[0]["plagiarism_detected"]), (100.0, True))

    def test_integer_user_id_kept(self):
        self.assertEqual(self.d.check_plagiarism(ADD, {7: ADD})[0]["user_id"], 7)

    def test_input_dictionary_not_changed(self):
        existing = {"u": ADD}
        self.d.check_plagiarism(ADD, existing)
        self.assertEqual(existing, {"u": ADD})


if __name__ == "__main__":
    unittest.main()
