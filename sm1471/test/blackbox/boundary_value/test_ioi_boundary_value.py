# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores

P = {"A": 100}


def sub(points, team="red", problem="A"):
    return {"team": team, "problem": problem, "points": points}


class TestBoundaryValue(unittest.TestCase):
    def test_passed_zero(self):
        self.assertEqual(score_submission(0, 5, 100), (True, 0.0))

    def test_passed_minus_one(self):
        self.assertEqual(score_submission(-1, 5, 100), (False, "Invalid passed"))

    def test_passed_one(self):
        self.assertEqual(score_submission(1, 5, 100), (True, 20.0))

    def test_passed_total_minus_one(self):
        self.assertEqual(score_submission(4, 5, 100), (True, 80.0))

    def test_passed_equal_total(self):
        self.assertEqual(score_submission(5, 5, 100), (True, 100.0))

    def test_passed_total_plus_one(self):
        self.assertEqual(score_submission(6, 5, 100), (False, "Invalid passed"))

    def test_total_one(self):
        self.assertEqual(score_submission(1, 1, 100), (True, 100.0))

    def test_total_one_passed_zero(self):
        self.assertEqual(score_submission(0, 1, 100), (True, 0.0))

    def test_total_zero(self):
        self.assertEqual(score_submission(0, 0, 100), (False, "Invalid total"))

    def test_total_minus_one(self):
        self.assertEqual(score_submission(0, -1, 100), (False, "Invalid total"))

    def test_max_points_just_above_zero(self):
        self.assertEqual(score_submission(1, 1, 0.01), (True, 0.01))

    def test_max_points_zero(self):
        self.assertEqual(score_submission(1, 1, 0), (False, "Invalid max points"))

    def test_max_points_just_below_zero(self):
        self.assertEqual(score_submission(1, 1, -0.01), (False, "Invalid max points"))

    def test_max_points_one(self):
        self.assertEqual(score_submission(1, 2, 1), (True, 0.5))

    def test_rounding_boundary_up(self):
        self.assertEqual(score_submission(2, 3, 100), (True, 66.67))

    def test_rounding_boundary_down(self):
        self.assertEqual(score_submission(1, 6, 100), (True, 16.67))

    def test_large_total(self):
        self.assertEqual(score_submission(500000, 1000000, 100), (True, 50.0))

    def test_points_zero_is_valid(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(0)])[1][0]["total"], 0)

    def test_points_minus_one_is_invalid(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(-1)]), (False, "Invalid points"))

    def test_points_just_above_zero(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(0.01)])[1][0]["total"], 0.01)

    def test_points_equal_maximum(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(100)])[1][0]["total"], 100)

    def test_points_just_below_maximum(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(99.99)])[1][0]["total"], 99.99)

    def test_points_just_above_maximum(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(100.01)]), (False, "Invalid points"))

    def test_points_maximum_plus_one(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(101)]), (False, "Invalid points"))

    def test_maximum_just_above_zero_is_valid(self):
        self.assertEqual(calculate_ioi_scores({"A": 0.01}, []), (True, []))

    def test_maximum_zero_is_invalid(self):
        self.assertEqual(calculate_ioi_scores({"A": 0}, []), (False, "Invalid problems"))

    def test_maximum_just_below_zero_is_invalid(self):
        self.assertEqual(calculate_ioi_scores({"A": -0.01}, []), (False, "Invalid problems"))

    def test_one_problem_one_submission(self):
        self.assertEqual(len(calculate_ioi_scores(P, [sub(1)])[1]), 1)

    def test_two_equal_scores_for_same_problem(self):
        ok, r = calculate_ioi_scores(P, [sub(50), sub(50)])
        self.assertEqual(r[0]["per_problem"], {"A": 50})

    def test_second_score_one_higher(self):
        ok, r = calculate_ioi_scores(P, [sub(50), sub(51)])
        self.assertEqual(r[0]["per_problem"], {"A": 51})

    def test_second_score_one_lower(self):
        ok, r = calculate_ioi_scores(P, [sub(50), sub(49)])
        self.assertEqual(r[0]["per_problem"], {"A": 50})

    def test_tie_on_total_orders_by_name(self):
        ok, r = calculate_ioi_scores(P, [sub(10, "b"), sub(10, "a")])
        self.assertEqual([x["team"] for x in r], ["a", "b"])

    def test_one_point_higher_wins_the_tie(self):
        ok, r = calculate_ioi_scores(P, [sub(10, "a"), sub(11, "b")])
        self.assertEqual([x["team"] for x in r], ["b", "a"])

    def test_team_name_single_space_is_blank(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(1, " ")]), (False, "Invalid submission"))

    def test_team_name_one_letter(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(1, "x")])[1][0]["team"], "x")


if __name__ == "__main__":
    unittest.main()
