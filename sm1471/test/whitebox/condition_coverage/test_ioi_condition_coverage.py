# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores, _is_number

P = {"A": 10}


def sub(team="red", problem="A", points=5):
    return {"team": team, "problem": problem, "points": points}


class TestConditionCoverage(unittest.TestCase):
    def test_c_is_number_int_true(self):
        self.assertTrue(_is_number(3))

    def test_c_is_number_float_true(self):
        self.assertTrue(_is_number(3.5))

    def test_c_is_number_str_false(self):
        self.assertFalse(_is_number("3"))

    def test_c_is_number_not_bool_false(self):
        self.assertFalse(_is_number(True))

    def test_c_passed_is_int_true(self):
        self.assertTrue(score_submission(1, 2, 10)[0])

    def test_c_passed_is_int_false(self):
        self.assertEqual(score_submission("1", 2, 10), (False, "Invalid passed"))

    def test_c_passed_is_bool_true(self):
        self.assertEqual(score_submission(False, 2, 10), (False, "Invalid passed"))

    def test_c_total_is_int_false(self):
        self.assertEqual(score_submission(1, 2.0, 10), (False, "Invalid total"))

    def test_c_total_is_bool_true(self):
        self.assertEqual(score_submission(0, True, 10), (False, "Invalid total"))

    def test_c_total_le_zero_true(self):
        self.assertEqual(score_submission(0, 0, 10), (False, "Invalid total"))

    def test_c_total_le_zero_false(self):
        self.assertTrue(score_submission(0, 1, 10)[0])

    def test_c_passed_lt_zero_true(self):
        self.assertEqual(score_submission(-1, 3, 10), (False, "Invalid passed"))

    def test_c_passed_lt_zero_false_gt_total_true(self):
        self.assertEqual(score_submission(4, 3, 10), (False, "Invalid passed"))

    def test_c_passed_lt_zero_false_gt_total_false(self):
        self.assertTrue(score_submission(3, 3, 10)[0])

    def test_c_max_is_number_false(self):
        self.assertEqual(score_submission(1, 2, None), (False, "Invalid max points"))

    def test_c_max_le_zero_true(self):
        self.assertEqual(score_submission(1, 2, 0), (False, "Invalid max points"))

    def test_c_max_le_zero_false(self):
        self.assertTrue(score_submission(1, 2, 3)[0])

    def test_c_problems_is_dict_false(self):
        self.assertEqual(calculate_ioi_scores("x", []), (False, "Invalid problems"))

    def test_c_problems_is_dict_true_empty_true(self):
        self.assertEqual(calculate_ioi_scores({}, []), (False, "Invalid problems"))

    def test_c_problems_is_dict_true_empty_false(self):
        self.assertTrue(calculate_ioi_scores(P, [])[0])

    def test_c_name_is_str_false(self):
        self.assertEqual(calculate_ioi_scores({1: 5}, []), (False, "Invalid problems"))

    def test_c_name_is_str_true_blank_true(self):
        self.assertEqual(calculate_ioi_scores({"\t": 5}, []), (False, "Invalid problems"))

    def test_c_name_is_str_true_blank_false(self):
        self.assertTrue(calculate_ioi_scores({"Q": 5}, [])[0])

    def test_c_maximum_is_number_false(self):
        self.assertEqual(calculate_ioi_scores({"A": None}, []), (False, "Invalid problems"))

    def test_c_maximum_le_zero_true(self):
        self.assertEqual(calculate_ioi_scores({"A": -1}, []), (False, "Invalid problems"))

    def test_c_maximum_le_zero_false(self):
        self.assertTrue(calculate_ioi_scores({"A": 1}, [])[0])

    def test_c_submissions_is_list_false(self):
        self.assertEqual(calculate_ioi_scores(P, {}), (False, "Invalid submissions"))

    def test_c_submission_is_dict_false(self):
        self.assertEqual(calculate_ioi_scores(P, [None]), (False, "Invalid submission"))

    def test_c_submission_all_keys_false(self):
        self.assertEqual(calculate_ioi_scores(P, [{"team": "r", "problem": "A"}]), (False, "Invalid submission"))

    def test_c_submission_dict_true_keys_true(self):
        self.assertTrue(calculate_ioi_scores(P, [sub()])[0])

    def test_c_team_is_str_false(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team=None)]), (False, "Invalid submission"))

    def test_c_team_is_str_true_blank_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team="  ")]), (False, "Invalid submission"))

    def test_c_team_is_str_true_blank_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub(team="z")])[0])

    def test_c_problem_in_problems_false(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(problem="W")]), (False, "Unknown problem"))

    def test_c_problem_in_problems_true(self):
        self.assertTrue(calculate_ioi_scores(P, [sub(problem="A")])[0])

    def test_c_points_is_number_false(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=None)]), (False, "Invalid points"))

    def test_c_points_negative_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=-0.5)]), (False, "Invalid points"))

    def test_c_points_above_max_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=10.5)]), (False, "Invalid points"))

    def test_c_points_all_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub(points=10)])[0])

    def test_c_problem_not_in_per_problem_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=1)])[1][0]["per_problem"], {"A": 1})

    def test_c_problem_not_in_per_problem_false_points_greater_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=1), sub(points=2)])[1][0]["per_problem"], {"A": 2})

    def test_c_problem_not_in_per_problem_false_points_greater_false(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=2), sub(points=1)])[1][0]["per_problem"], {"A": 2})

    def test_c_equal_points_not_greater(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=2), sub(points=2)])[1][0]["per_problem"], {"A": 2})


if __name__ == "__main__":
    unittest.main()
