# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


class TestBranchCoverage(unittest.TestCase):
    def setUp(self):
        self.s = [sub(1, "t", "A", 5, "Wrong Answer"), sub(2, "t", "A", 9, "Accepted")]

    def test_for_loop_not_entered(self):
        self.assertEqual(calculate_score([]), {"solved": 0, "penalty": 0})

    def test_verdict_accepted_branch_and_break(self):
        self.assertEqual(calculate_score(self.s)["solved"], 1)

    def test_verdict_not_accepted_not_compile_error_branch(self):
        self.assertEqual(calculate_score(self.s)["penalty"], 29)

    def test_verdict_compile_error_branch(self):
        s = [sub(1, "t", "A", 5, "Compile Error"), sub(2, "t", "A", 9, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 9)

    def test_problem_loop_without_accepted(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 5, "Runtime Error")])["solved"], 0)

    def test_list_check_true(self):
        self.assertEqual(rejudge_submission("no", 1, "Accepted")[1], "Invalid submissions")

    def test_list_check_false(self):
        self.assertTrue(rejudge_submission(self.s, 1, "Accepted")[0])

    def test_verdict_check_true(self):
        self.assertEqual(rejudge_submission(self.s, 1, "X")[1], "Invalid verdict")

    def test_verdict_check_false(self):
        self.assertTrue(rejudge_submission(self.s, 1, "Compile Error")[0])

    def test_submission_check_true(self):
        self.assertEqual(rejudge_submission([None], 1, "Accepted")[1], "Invalid submission")

    def test_submission_check_false(self):
        self.assertNotEqual(rejudge_submission(self.s, 1, "Accepted")[1], "Invalid submission")

    def test_find_loop_found_branch(self):
        self.assertTrue(rejudge_submission(self.s, 2, "Wrong Answer")[0])

    def test_find_loop_not_found_branch(self):
        self.assertEqual(rejudge_submission(self.s, 3, "Accepted")[1], "Submission not found")

    def test_unchanged_true(self):
        self.assertEqual(rejudge_submission(self.s, 2, "Accepted")[1], "Verdict unchanged")

    def test_unchanged_false(self):
        self.assertTrue(rejudge_submission(self.s, 2, "Time Limit Exceeded")[0])

    def test_comprehension_matching_and_non_matching_ids(self):
        r = rejudge_submission(self.s, 1, "Accepted")[1]["submissions"]
        self.assertEqual([x["verdict"] for x in r], ["Accepted", "Accepted"])


if __name__ == "__main__":
    unittest.main()
