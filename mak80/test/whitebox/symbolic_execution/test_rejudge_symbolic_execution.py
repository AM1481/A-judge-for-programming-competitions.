# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


class TestSymbolicExecution(unittest.TestCase):
    def test_R1_not_a_list(self):
        self.assertEqual(rejudge_submission(5, 1, "Accepted"), (False, "Invalid submissions"))

    def test_R2_verdict_not_a_string(self):
        self.assertEqual(rejudge_submission([], 1, 5), (False, "Invalid verdict"))

    def test_R3_verdict_not_in_list(self):
        self.assertEqual(rejudge_submission([], 1, "Nope"), (False, "Invalid verdict"))

    def test_R4_a_submission_is_not_a_dict(self):
        self.assertEqual(rejudge_submission([3], 1, "Accepted"), (False, "Invalid submission"))

    def test_R5_a_submission_misses_a_key(self):
        self.assertEqual(rejudge_submission([{"id": 1}], 1, "Accepted"), (False, "Invalid submission"))

    def test_R6_id_not_present(self):
        self.assertEqual(rejudge_submission([sub(1, "t", "A", 1, "Wrong Answer")], 2, "Accepted"), (False, "Submission not found"))

    def test_R7_verdict_same(self):
        self.assertEqual(rejudge_submission([sub(1, "t", "A", 1, "Wrong Answer")], 1, "Wrong Answer"), (False, "Verdict unchanged"))

    def test_R8_success(self):
        ok, r = rejudge_submission([sub(1, "t", "A", 1, "Wrong Answer")], 1, "Accepted")
        self.assertTrue(ok)
        self.assertEqual((r["before"], r["after"]), ({"solved": 0, "penalty": 0}, {"solved": 1, "penalty": 1}))

    def test_S1_score_no_submissions(self):
        self.assertEqual(calculate_score([]), {"solved": 0, "penalty": 0})

    def test_S2_score_problem_solved_first_try(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 3, "Accepted")]), {"solved": 1, "penalty": 3})

    def test_S3_score_problem_solved_after_wrong(self):
        s = [sub(1, "t", "A", 2, "Wrong Answer"), sub(2, "t", "A", 3, "Accepted")]
        self.assertEqual(calculate_score(s), {"solved": 1, "penalty": 23})

    def test_S4_score_problem_never_solved(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 2, "Wrong Answer")]), {"solved": 0, "penalty": 0})

    def test_concolic_run1_success_path(self):
        self.assertTrue(rejudge_submission([sub(1, "t", "A", 2, "Wrong Answer")], 1, "Accepted")[0])

    def test_concolic_negate_verdict_changed(self):
        self.assertFalse(rejudge_submission([sub(1, "t", "A", 2, "Wrong Answer")], 1, "Wrong Answer")[0])

    def test_concolic_negate_id_found(self):
        self.assertFalse(rejudge_submission([sub(1, "t", "A", 2, "Wrong Answer")], 5, "Accepted")[0])

    def test_concolic_negate_all_keys_present(self):
        self.assertFalse(rejudge_submission([{"id": 1, "team": "t"}], 1, "Accepted")[0])

    def test_concolic_negate_verdict_valid(self):
        self.assertFalse(rejudge_submission([sub(1, "t", "A", 2, "Wrong Answer")], 1, "Bad")[0])

    def test_concolic_negate_is_list(self):
        self.assertFalse(rejudge_submission("x", 1, "Accepted")[0])


if __name__ == "__main__":
    unittest.main()
