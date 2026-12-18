# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.icpc import calculate_team_score, PENALTY_PER_WRONG


def sub(problem, minute, verdict):
    return {"problem": problem, "minute": minute, "verdict": verdict}


class TestSymbolicPaths(unittest.TestCase):

    def test_P1_not_list(self):
        self.assertFalse(calculate_team_score(None)[0])

    def test_P2_not_dict(self):
        self.assertFalse(calculate_team_score([1])[0])

    def test_P3_problem_not_str(self):
        self.assertFalse(calculate_team_score([sub(1, 0, "Accepted")])[0])

    def test_P4_problem_blank(self):
        self.assertFalse(calculate_team_score([sub("", 0, "Accepted")])[0])

    def test_P5_minute_bool(self):
        self.assertFalse(calculate_team_score([sub("A", False, "Accepted")])[0])

    def test_P6_minute_not_number(self):
        self.assertFalse(calculate_team_score([sub("A", None, "Accepted")])[0])

    def test_P7_minute_negative(self):
        self.assertFalse(calculate_team_score([sub("A", -1, "Accepted")])[0])

    def test_P8_verdict_not_str(self):
        self.assertFalse(calculate_team_score([sub("A", 0, 7)])[0])

    def test_P9_compile_error(self):
        r = calculate_team_score([sub("A", 0, "Compile Error")])[1]
        self.assertEqual((r["solved"], r["penalty"]), (0, 0))

    def test_P10_accepted_penalty_equals_m(self):
        for m in (0, 7, 123.5):
            r = calculate_team_score([sub("A", m, "Accepted")])[1]
            self.assertEqual((r["solved"], r["penalty"]), (1, m))

    def test_P11_other_verdict_wrong(self):
        r = calculate_team_score([sub("A", 0, "Wrong Answer")])[1]
        self.assertEqual((r["solved"], r["penalty"], r["details"]["A"]["wrong"]), (0, 0, 1))

    def test_two_wrong_then_accepted(self):
        r = calculate_team_score([sub("A", 3, "Wrong Answer"), sub("A", 8, "Accepted")])[1]
        self.assertEqual(r["penalty"], 8 + PENALTY_PER_WRONG)

    def test_accepted_then_wrong_ignored(self):
        r = calculate_team_score([sub("A", 3, "Accepted"), sub("A", 8, "Wrong Answer")])[1]
        self.assertEqual(r["penalty"], 3)

    def test_accepted_then_accepted_second_ignored(self):
        r = calculate_team_score([sub("A", 3, "Accepted"), sub("A", 8, "Accepted")])[1]
        self.assertEqual((r["solved"], r["penalty"]), (1, 3))

    def test_wrong_then_wrong_unsolved(self):
        r = calculate_team_score([sub("A", 3, "Wrong Answer"), sub("A", 8, "Wrong Answer")])[1]
        self.assertEqual((r["solved"], r["penalty"]), (0, 0))


if __name__ == "__main__":
    unittest.main()
