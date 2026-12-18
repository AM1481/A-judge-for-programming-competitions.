# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.icpc import calculate_team_score, rank_teams


def sub(problem, minute, verdict):
    return {"problem": problem, "minute": minute, "verdict": verdict}


class TestConditionCoverage(unittest.TestCase):
    def test_problem_not_string_true(self):
        self.assertFalse(calculate_team_score([sub(5, 1, "Accepted")])[0])

    def test_problem_string_but_blank_true(self):
        self.assertFalse(calculate_team_score([sub("  ", 1, "Accepted")])[0])

    def test_problem_both_false(self):
        self.assertTrue(calculate_team_score([sub("A", 1, "Accepted")])[0])

    def test_minute_bool_true(self):
        self.assertFalse(calculate_team_score([sub("A", True, "Accepted")])[0])

    def test_minute_not_number_true(self):
        self.assertFalse(calculate_team_score([sub("A", "1", "Accepted")])[0])

    def test_minute_negative_true(self):
        self.assertFalse(calculate_team_score([sub("A", -1, "Accepted")])[0])

    def test_minute_all_false_int_and_float(self):
        self.assertTrue(calculate_team_score([sub("A", 1, "Accepted")])[0])
        self.assertTrue(calculate_team_score([sub("A", 1.5, "Accepted")])[0])

    def test_solved_true(self):
        r = calculate_team_score([sub("A", 1, "Accepted"), sub("A", 2, "Wrong Answer")])[1]
        self.assertEqual(r["details"]["A"]["wrong"], 0)

    def test_ignored_true(self):
        r = calculate_team_score([sub("A", 1, "Compile Error")])[1]
        self.assertEqual(r["details"]["A"]["wrong"], 0)

    def test_solved_false_ignored_false(self):
        r = calculate_team_score([sub("A", 1, "Wrong Answer")])[1]
        self.assertEqual(r["details"]["A"]["wrong"], 1)

    def test_rank_first_row(self):
        self.assertEqual(rank_teams({"a": [sub("A", 1, "Accepted")]})[1][0]["rank"], 1)

    def test_rank_i_positive_same_score(self):
        t = rank_teams({"a": [sub("A", 1, "Accepted")], "b": [sub("A", 1, "Accepted")]})[1]
        self.assertEqual(t[1]["rank"], 1)

    def test_rank_i_positive_different_score(self):
        t = rank_teams({"a": [sub("A", 1, "Accepted")], "b": []})[1]
        self.assertEqual(t[1]["rank"], 2)

    def test_rank_same_solved_different_penalty(self):
        t = rank_teams({"a": [sub("A", 1, "Accepted")], "b": [sub("A", 2, "Accepted")]})[1]
        self.assertEqual(t[1]["rank"], 2)


if __name__ == "__main__":
    unittest.main()
