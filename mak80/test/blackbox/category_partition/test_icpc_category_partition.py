# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.icpc import calculate_team_score, rank_teams


def sub(problem, minute, verdict):
    return {"problem": problem, "minute": minute, "verdict": verdict}


class TestScoreCategories(unittest.TestCase):
    def test_no_submissions(self):
        ok, r = calculate_team_score([])
        self.assertTrue(ok)
        self.assertEqual((r["solved"], r["penalty"]), (0, 0))

    def test_solved_first_try(self):
        ok, r = calculate_team_score([sub("A", 30, "Accepted")])
        self.assertEqual((r["solved"], r["penalty"]), (1, 30))

    def test_solved_after_wrong_attempts(self):
        ok, r = calculate_team_score(
            [sub("A", 10, "Wrong Answer"), sub("A", 20, "Runtime Error"), sub("A", 50, "Accepted")]
        )
        self.assertEqual((r["solved"], r["penalty"]), (1, 50 + 40))

    def test_unsolved_problem_gives_no_penalty(self):
        ok, r = calculate_team_score([sub("A", 10, "Wrong Answer"), sub("A", 20, "Time Limit Exceeded")])
        self.assertEqual((r["solved"], r["penalty"]), (0, 0))

    def test_compile_error_is_ignored(self):
        ok, r = calculate_team_score([sub("A", 5, "Compile Error"), sub("A", 15, "Accepted")])
        self.assertEqual((r["solved"], r["penalty"]), (1, 15))

    def test_submissions_after_accepted_are_ignored(self):
        ok, r = calculate_team_score([sub("A", 10, "Accepted"), sub("A", 20, "Wrong Answer")])
        self.assertEqual((r["solved"], r["penalty"]), (1, 10))

    def test_several_problems(self):
        ok, r = calculate_team_score(
            [sub("A", 10, "Accepted"), sub("B", 20, "Wrong Answer"), sub("B", 40, "Accepted"), sub("C", 5, "Wrong Answer")]
        )
        self.assertEqual((r["solved"], r["penalty"]), (2, 10 + 40 + 20))

    def test_input_order_does_not_matter(self):
        ok, r = calculate_team_score([sub("A", 50, "Accepted"), sub("A", 10, "Wrong Answer")])
        self.assertEqual(r["penalty"], 70)

    def test_invalid_inputs(self):
        bad = [
            "not a list",
            ["not a dict"],
            [sub("", 5, "Accepted")],
            [sub("A", -5, "Accepted")],
            [sub("A", "5", "Accepted")],
            [sub("A", 5, None)],
        ]
        for case in bad:
            with self.subTest(case=case):
                ok, msg = calculate_team_score(case)
                self.assertFalse(ok)
                self.assertIsInstance(msg, str)


class TestRankCategories(unittest.TestCase):
    def test_more_solved_ranks_higher(self):
        ok, t = rank_teams({"x": [sub("A", 5, "Accepted")], "y": [sub("A", 5, "Accepted"), sub("B", 9, "Accepted")]})
        self.assertEqual([row["team"] for row in t], ["y", "x"])

    def test_lower_penalty_breaks_tie(self):
        ok, t = rank_teams({"x": [sub("A", 50, "Accepted")], "y": [sub("A", 10, "Accepted")]})
        self.assertEqual([row["team"] for row in t], ["y", "x"])

    def test_equal_teams_share_rank(self):
        ok, t = rank_teams({"x": [sub("A", 10, "Accepted")], "y": [sub("A", 10, "Accepted")]})
        self.assertEqual([row["rank"] for row in t], [1, 1])

    def test_invalid_team_reported(self):
        ok, msg = rank_teams({"x": "bad"})
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("x:"))

    def test_no_teams(self):
        self.assertEqual(rank_teams({}), (True, []))


if __name__ == "__main__":
    unittest.main()
