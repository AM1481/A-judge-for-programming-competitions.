# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores

P = {"A": 10, "B": 20}


def sub(team="red", problem="A", points=5):
    return {"team": team, "problem": problem, "points": points}


class TestSymbolicExecution(unittest.TestCase):
    def test_Q1_passed_not_an_int(self):
        self.assertEqual(score_submission("1", 2, 10), (False, "Invalid passed"))

    def test_Q1b_passed_is_a_bool(self):
        self.assertEqual(score_submission(True, 2, 10), (False, "Invalid passed"))

    def test_Q2a_total_not_an_int(self):
        self.assertEqual(score_submission(1, "2", 10), (False, "Invalid total"))

    def test_Q2b_total_is_a_bool(self):
        self.assertEqual(score_submission(1, True, 10), (False, "Invalid total"))

    def test_Q2c_total_not_positive(self):
        self.assertEqual(score_submission(0, 0, 10), (False, "Invalid total"))

    def test_Q3a_passed_negative(self):
        self.assertEqual(score_submission(-1, 2, 10), (False, "Invalid passed"))

    def test_Q3b_passed_above_total(self):
        self.assertEqual(score_submission(3, 2, 10), (False, "Invalid passed"))

    def test_Q4a_max_not_a_number(self):
        self.assertEqual(score_submission(1, 2, "10"), (False, "Invalid max points"))

    def test_Q4b_max_not_positive(self):
        self.assertEqual(score_submission(1, 2, 0), (False, "Invalid max points"))

    def test_Q5_valid_partial_score(self):
        self.assertEqual(score_submission(1, 3, 10), (True, 3.33))

    def test_R1a_problems_not_a_dict(self):
        self.assertEqual(calculate_ioi_scores(5, []), (False, "Invalid problems"))

    def test_R1b_problems_empty(self):
        self.assertEqual(calculate_ioi_scores({}, []), (False, "Invalid problems"))

    def test_R2a_problem_name_not_a_string(self):
        self.assertEqual(calculate_ioi_scores({1: 5}, []), (False, "Invalid problems"))

    def test_R2b_problem_name_blank(self):
        self.assertEqual(calculate_ioi_scores({" ": 5}, []), (False, "Invalid problems"))

    def test_R3a_maximum_not_a_number(self):
        self.assertEqual(calculate_ioi_scores({"A": "5"}, []), (False, "Invalid problems"))

    def test_R3b_maximum_not_positive(self):
        self.assertEqual(calculate_ioi_scores({"A": 0}, []), (False, "Invalid problems"))

    def test_R4_submissions_not_a_list(self):
        self.assertEqual(calculate_ioi_scores(P, 5), (False, "Invalid submissions"))

    def test_R5a_entry_not_a_dict(self):
        self.assertEqual(calculate_ioi_scores(P, [3]), (False, "Invalid submission"))

    def test_R5b_entry_missing_a_key(self):
        self.assertEqual(calculate_ioi_scores(P, [{"team": "r", "problem": "A"}]), (False, "Invalid submission"))

    def test_R6a_team_not_a_string(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team=3)]), (False, "Invalid submission"))

    def test_R6b_team_blank(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team="")]), (False, "Invalid submission"))

    def test_R7_unknown_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(problem="Z")]), (False, "Unknown problem"))

    def test_R8a_points_not_a_number(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points="5")]), (False, "Invalid points"))

    def test_R8b_points_negative(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=-1)]), (False, "Invalid points"))

    def test_R8c_points_above_problem_maximum(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=11)]), (False, "Invalid points"))

    def test_R9_no_submissions(self):
        self.assertEqual(calculate_ioi_scores(P, []), (True, []))

    def test_R10_first_score_for_team_and_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=4)])[1][0]["per_problem"], {"A": 4})

    def test_R11_later_score_is_higher(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=4), sub(points=9)])[1][0]["per_problem"], {"A": 9})

    def test_R12_later_score_is_not_higher(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=9), sub(points=4)])[1][0]["per_problem"], {"A": 9})

    def test_R13_teams_ranked_by_total_then_name(self):
        ok, r = calculate_ioi_scores(P, [sub("b", points=5), sub("a", points=5), sub("c", points=9)])
        self.assertEqual([x["team"] for x in r], ["c", "a", "b"])

    def test_concolic_run_1_concrete_input(self):
        ok, r = calculate_ioi_scores(P, [sub(points=4), sub(points=9)])
        self.assertEqual(r[0]["total"], 9)

    def test_concolic_run_2_negate_higher_score_condition(self):
        ok, r = calculate_ioi_scores(P, [sub(points=9), sub(points=4)])
        self.assertEqual(r[0]["total"], 9)

    def test_concolic_run_3_negate_points_within_maximum(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=11)]), (False, "Invalid points"))

    def test_concolic_run_4_negate_known_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(problem="Z", points=4)]), (False, "Unknown problem"))


if __name__ == "__main__":
    unittest.main()
