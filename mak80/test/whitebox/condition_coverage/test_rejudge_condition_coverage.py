# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


class TestConditionCoverage(unittest.TestCase):
    def setUp(self):
        self.good = [sub(1, "t", "A", 5, "Wrong Answer")]

    def test_verdict_not_a_string_true(self):
        self.assertEqual(rejudge_submission(self.good, 1, 7)[1], "Invalid verdict")

    def test_verdict_string_but_not_in_list_true(self):
        self.assertEqual(rejudge_submission(self.good, 1, "Nope")[1], "Invalid verdict")

    def test_verdict_string_and_in_list_false(self):
        self.assertTrue(rejudge_submission(self.good, 1, "Accepted")[0])

    def test_submission_not_dict_true(self):
        self.assertEqual(rejudge_submission([[1, 2]], 1, "Accepted")[1], "Invalid submission")

    def test_submission_dict_missing_key_true(self):
        self.assertEqual(rejudge_submission([{"id": 1}], 1, "Accepted")[1], "Invalid submission")

    def test_submission_dict_all_keys_false(self):
        self.assertTrue(rejudge_submission(self.good, 1, "Accepted")[0])

    def test_submission_id_matches(self):
        self.assertTrue(rejudge_submission(self.good, 1, "Accepted")[0])

    def test_submission_id_does_not_match(self):
        self.assertFalse(rejudge_submission(self.good, 2, "Accepted")[0])

    def test_target_none_true(self):
        self.assertEqual(rejudge_submission([], 1, "Accepted")[1], "Submission not found")

    def test_target_found_false(self):
        self.assertNotEqual(rejudge_submission(self.good, 1, "Accepted")[1], "Submission not found")

    def test_verdict_equals_new_true(self):
        self.assertEqual(rejudge_submission(self.good, 1, "Wrong Answer")[1], "Verdict unchanged")

    def test_verdict_equals_new_false(self):
        self.assertTrue(rejudge_submission(self.good, 1, "Accepted")[0])

    def test_team_filter_same_team(self):
        s = [sub(1, "red", "A", 5, "Wrong Answer"), sub(2, "red", "A", 8, "Accepted")]
        self.assertEqual(rejudge_submission(s, 1, "Accepted")[1]["before"]["penalty"], 28)

    def test_team_filter_other_team_excluded(self):
        s = [sub(1, "red", "A", 5, "Wrong Answer"), sub(2, "blue", "A", 8, "Accepted")]
        self.assertEqual(rejudge_submission(s, 1, "Accepted")[1]["before"], {"solved": 0, "penalty": 0})

    def test_score_accepted_true_and_false(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 5, "Wrong Answer"), sub(2, "t", "A", 6, "Accepted")])["solved"], 1)

    def test_score_compile_error_true_and_false(self):
        s = [sub(1, "t", "A", 5, "Compile Error"), sub(2, "t", "A", 6, "Wrong Answer")]
        self.assertEqual(calculate_score(s), {"solved": 0, "penalty": 0})


if __name__ == "__main__":
    unittest.main()
