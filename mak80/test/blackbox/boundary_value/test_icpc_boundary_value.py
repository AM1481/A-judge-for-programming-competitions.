# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.icpc import calculate_team_score, rank_teams, PENALTY_PER_WRONG


def sub(problem, minute, verdict):
    return {"problem": problem, "minute": minute, "verdict": verdict}


class TestBoundaries(unittest.TestCase):
    def test_minute_just_below_zero_is_rejected(self):
        self.assertFalse(calculate_team_score([sub("A", -1, "Accepted")])[0])
        self.assertFalse(calculate_team_score([sub("A", -0.001, "Accepted")])[0])

    def test_minute_zero_is_accepted(self):
        ok, r = calculate_team_score([sub("A", 0, "Accepted")])
        self.assertTrue(ok)
        self.assertEqual(r["penalty"], 0)

    def test_minute_just_above_zero(self):
        ok, r = calculate_team_score([sub("A", 1, "Accepted")])
        self.assertEqual(r["penalty"], 1)

    def test_large_minute(self):
        ok, r = calculate_team_score([sub("A", 100000, "Accepted")])
        self.assertEqual(r["penalty"], 100000)

    def test_wrong_attempts_0_1_2(self):
        for wrong in (0, 1, 2):
            with self.subTest(wrong=wrong):
                subs = [sub("A", i + 1, "Wrong Answer") for i in range(wrong)] + [sub("A", 10, "Accepted")]
                ok, r = calculate_team_score(subs)
                self.assertEqual(r["penalty"], 10 + wrong * PENALTY_PER_WRONG)

    def test_one_submission_lists(self):
        self.assertEqual(calculate_team_score([sub("A", 5, "Accepted")])[1]["solved"], 1)
        self.assertEqual(calculate_team_score([sub("A", 5, "Wrong Answer")])[1]["solved"], 0)

    def test_blank_problem_name_boundary(self):
        self.assertFalse(calculate_team_score([sub(" ", 5, "Accepted")])[0])
        self.assertTrue(calculate_team_score([sub("a", 5, "Accepted")])[0])

    def test_penalty_differs_by_one_minute(self):
        ok, t = rank_teams({"x": [sub("A", 11, "Accepted")], "y": [sub("A", 10, "Accepted")]})
        self.assertEqual([row["team"] for row in t], ["y", "x"])
        self.assertEqual([row["rank"] for row in t], [1, 2])

    def test_penalty_equal_boundary(self):
        ok, t = rank_teams({"x": [sub("A", 10, "Accepted")], "y": [sub("A", 10, "Accepted")]})
        self.assertEqual(t[0]["rank"], t[1]["rank"])


if __name__ == "__main__":
    unittest.main()
