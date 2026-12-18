# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.icpc import calculate_team_score, rank_teams


def sub(problem, minute, verdict):
    return {"problem": problem, "minute": minute, "verdict": verdict}


class TestBranchCoverage(unittest.TestCase):
    def test_list_check_true_and_false(self):
        self.assertFalse(calculate_team_score("x")[0])
        self.assertTrue(calculate_team_score([])[0])

    def test_dict_check_true(self):
        self.assertFalse(calculate_team_score([5])[0])

    def test_problem_check_true_and_false(self):
        self.assertFalse(calculate_team_score([sub("", 1, "Accepted")])[0])
        self.assertTrue(calculate_team_score([sub("A", 1, "Accepted")])[0])

    def test_minute_check_true(self):
        self.assertFalse(calculate_team_score([sub("A", -1, "Accepted")])[0])

    def test_verdict_check_true(self):
        self.assertFalse(calculate_team_score([sub("A", 1, None)])[0])

    def test_skip_branch_ignored_verdict(self):
        self.assertEqual(calculate_team_score([sub("A", 1, "Compile Error")])[1]["solved"], 0)

    def test_skip_branch_already_solved(self):
        self.assertEqual(calculate_team_score([sub("A", 1, "Accepted"), sub("A", 2, "Wrong Answer")])[1]["penalty"], 1)

    def test_accepted_and_wrong_branches(self):
        r = calculate_team_score([sub("A", 1, "Wrong Answer"), sub("A", 2, "Accepted")])[1]
        self.assertEqual(r["penalty"], 22)

    def test_unsolved_branch_in_totals(self):
        self.assertEqual(calculate_team_score([sub("A", 1, "Wrong Answer")])[1]["penalty"], 0)

    def test_rank_branches(self):
        self.assertFalse(rank_teams({"a": "bad"})[0])
        ok, t = rank_teams({"a": [sub("A", 1, "Accepted")], "b": [sub("A", 1, "Accepted")], "c": [sub("A", 9, "Accepted")]})
        self.assertEqual([row["rank"] for row in t], [1, 1, 3])


if __name__ == "__main__":
    unittest.main()
