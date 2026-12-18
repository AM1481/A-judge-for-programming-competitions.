# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


class TestCalculateScore(unittest.TestCase):
    def test_empty_list(self):
        self.assertEqual(calculate_score([]), {"solved": 0, "penalty": 0})

    def test_one_accepted(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 30, "Accepted")]), {"solved": 1, "penalty": 30})

    def test_one_wrong_only(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 30, "Wrong Answer")]), {"solved": 0, "penalty": 0})

    def test_wrong_then_accepted_adds_penalty(self):
        s = [sub(1, "t", "A", 10, "Wrong Answer"), sub(2, "t", "A", 30, "Accepted")]
        self.assertEqual(calculate_score(s), {"solved": 1, "penalty": 50})

    def test_compile_error_not_counted(self):
        s = [sub(1, "t", "A", 10, "Compile Error"), sub(2, "t", "A", 30, "Accepted")]
        self.assertEqual(calculate_score(s), {"solved": 1, "penalty": 30})

    def test_time_limit_counts_as_wrong(self):
        s = [sub(1, "t", "A", 10, "Time Limit Exceeded"), sub(2, "t", "A", 30, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 50)

    def test_runtime_error_counts_as_wrong(self):
        s = [sub(1, "t", "A", 10, "Runtime Error"), sub(2, "t", "A", 30, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 50)

    def test_presentation_error_counts_as_wrong(self):
        s = [sub(1, "t", "A", 10, "Presentation Error"), sub(2, "t", "A", 30, "Accepted")]
        self.assertEqual(calculate_score(s)["penalty"], 50)

    def test_two_problems_solved(self):
        s = [sub(1, "t", "A", 10, "Accepted"), sub(2, "t", "B", 20, "Accepted")]
        self.assertEqual(calculate_score(s), {"solved": 2, "penalty": 30})

    def test_wrong_on_unsolved_problem_has_no_penalty(self):
        s = [sub(1, "t", "A", 10, "Wrong Answer"), sub(2, "t", "B", 20, "Accepted")]
        self.assertEqual(calculate_score(s), {"solved": 1, "penalty": 20})

    def test_submissions_after_accepted_ignored(self):
        s = [sub(1, "t", "A", 10, "Accepted"), sub(2, "t", "A", 20, "Wrong Answer"), sub(3, "t", "A", 30, "Accepted")]
        self.assertEqual(calculate_score(s), {"solved": 1, "penalty": 10})

    def test_unsorted_input_is_sorted_by_minute(self):
        s = [sub(2, "t", "A", 30, "Accepted"), sub(1, "t", "A", 10, "Wrong Answer")]
        self.assertEqual(calculate_score(s)["penalty"], 50)


class TestRejudgeSubmission(unittest.TestCase):
    def setUp(self):
        self.subs = [
            sub(1, "red", "A", 10, "Wrong Answer"),
            sub(2, "red", "A", 30, "Accepted"),
            sub(3, "blue", "A", 20, "Accepted"),
        ]

    def test_wrong_to_accepted_changes_score(self):
        ok, r = rejudge_submission(self.subs, 1, "Accepted")
        self.assertTrue(ok)
        self.assertEqual(r["before"], {"solved": 1, "penalty": 50})
        self.assertEqual(r["after"], {"solved": 1, "penalty": 10})

    def test_accepted_to_wrong_loses_problem(self):
        ok, r = rejudge_submission(self.subs, 3, "Wrong Answer")
        self.assertEqual(r["before"], {"solved": 1, "penalty": 20})
        self.assertEqual(r["after"], {"solved": 0, "penalty": 0})

    def test_result_names_the_team(self):
        self.assertEqual(rejudge_submission(self.subs, 3, "Wrong Answer")[1]["team"], "blue")

    def test_updated_list_has_new_verdict(self):
        r = rejudge_submission(self.subs, 1, "Accepted")[1]
        self.assertEqual(r["submissions"][0]["verdict"], "Accepted")

    def test_other_submissions_unchanged_in_updated_list(self):
        r = rejudge_submission(self.subs, 1, "Accepted")[1]
        self.assertEqual(r["submissions"][1:], self.subs[1:])

    def test_original_list_not_changed(self):
        rejudge_submission(self.subs, 1, "Accepted")
        self.assertEqual(self.subs[0]["verdict"], "Wrong Answer")

    def test_other_team_score_not_used(self):
        r = rejudge_submission(self.subs, 1, "Accepted")[1]
        self.assertEqual(r["after"]["solved"], 1)

    def test_rejudging_later_accepted_keeps_score(self):
        s = [sub(1, "t", "A", 10, "Accepted"), sub(2, "t", "A", 20, "Accepted")]
        r = rejudge_submission(s, 2, "Wrong Answer")[1]
        self.assertEqual(r["before"], r["after"])

    def test_accepted_to_compile_error(self):
        r = rejudge_submission([sub(1, "t", "A", 10, "Accepted")], 1, "Compile Error")[1]
        self.assertEqual(r["after"], {"solved": 0, "penalty": 0})

    def test_compile_error_to_accepted(self):
        r = rejudge_submission([sub(1, "t", "A", 10, "Compile Error")], 1, "Accepted")[1]
        self.assertEqual(r["after"], {"solved": 1, "penalty": 10})

    def test_not_a_list(self):
        self.assertEqual(rejudge_submission("x", 1, "Accepted"), (False, "Invalid submissions"))

    def test_none_list(self):
        self.assertEqual(rejudge_submission(None, 1, "Accepted"), (False, "Invalid submissions"))

    def test_invalid_verdict_text(self):
        self.assertEqual(rejudge_submission(self.subs, 1, "Great"), (False, "Invalid verdict"))

    def test_verdict_not_a_string(self):
        self.assertEqual(rejudge_submission(self.subs, 1, 5), (False, "Invalid verdict"))

    def test_verdict_none(self):
        self.assertEqual(rejudge_submission(self.subs, 1, None), (False, "Invalid verdict"))

    def test_submission_is_not_a_dict(self):
        self.assertEqual(rejudge_submission(["x"], 1, "Accepted"), (False, "Invalid submission"))

    def test_submission_missing_key(self):
        bad = {"id": 1, "team": "t", "problem": "A", "minute": 1}
        self.assertEqual(rejudge_submission([bad], 1, "Accepted"), (False, "Invalid submission"))

    def test_unknown_submission_id(self):
        self.assertEqual(rejudge_submission(self.subs, 99, "Accepted"), (False, "Submission not found"))

    def test_empty_list_is_not_found(self):
        self.assertEqual(rejudge_submission([], 1, "Accepted"), (False, "Submission not found"))

    def test_same_verdict_unchanged(self):
        self.assertEqual(rejudge_submission(self.subs, 2, "Accepted"), (False, "Verdict unchanged"))


if __name__ == "__main__":
    unittest.main()
