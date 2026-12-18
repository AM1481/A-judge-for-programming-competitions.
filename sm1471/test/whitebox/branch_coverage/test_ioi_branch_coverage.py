# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores, _is_number

P = {"A": 10, "B": 20}


def sub(team="red", problem="A", points=5):
    return {"team": team, "problem": problem, "points": points}


class TestBranchCoverage(unittest.TestCase):
    def test_is_number_true(self):
        self.assertTrue(_is_number(1.5))

    def test_is_number_false(self):
        self.assertFalse(_is_number("1"))

    def test_is_number_bool(self):
        self.assertFalse(_is_number(True))

    def test_s1_passed_not_int_true(self):
        self.assertEqual(score_submission(1.0, 2, 10), (False, "Invalid passed"))

    def test_s1_passed_bool_true(self):
        self.assertEqual(score_submission(True, 2, 10), (False, "Invalid passed"))

    def test_s1_false(self):
        self.assertTrue(score_submission(1, 2, 10)[0])

    def test_s2_total_not_int_true(self):
        self.assertEqual(score_submission(1, "2", 10), (False, "Invalid total"))

    def test_s2_total_bool_true(self):
        self.assertEqual(score_submission(1, True, 10), (False, "Invalid total"))

    def test_s2_total_not_positive_true(self):
        self.assertEqual(score_submission(0, 0, 10), (False, "Invalid total"))

    def test_s2_false(self):
        self.assertTrue(score_submission(0, 1, 10)[0])

    def test_s3_passed_negative_true(self):
        self.assertEqual(score_submission(-1, 2, 10), (False, "Invalid passed"))

    def test_s3_passed_above_total_true(self):
        self.assertEqual(score_submission(3, 2, 10), (False, "Invalid passed"))

    def test_s3_false(self):
        self.assertTrue(score_submission(2, 2, 10)[0])

    def test_s4_max_not_number_true(self):
        self.assertEqual(score_submission(1, 2, "10"), (False, "Invalid max points"))

    def test_s4_max_not_positive_true(self):
        self.assertEqual(score_submission(1, 2, -1), (False, "Invalid max points"))

    def test_s4_false(self):
        self.assertTrue(score_submission(1, 2, 0.5)[0])

    def test_i1_problems_not_dict_true(self):
        self.assertEqual(calculate_ioi_scores([("A", 1)], []), (False, "Invalid problems"))

    def test_i1_problems_empty_true(self):
        self.assertEqual(calculate_ioi_scores({}, []), (False, "Invalid problems"))

    def test_i1_false(self):
        self.assertTrue(calculate_ioi_scores(P, [])[0])

    def test_i2_name_not_str_true(self):
        self.assertEqual(calculate_ioi_scores({5: 1}, []), (False, "Invalid problems"))

    def test_i2_name_blank_true(self):
        self.assertEqual(calculate_ioi_scores({"  ": 1}, []), (False, "Invalid problems"))

    def test_i2_false(self):
        self.assertTrue(calculate_ioi_scores({"X": 1}, [])[0])

    def test_i3_maximum_not_number_true(self):
        self.assertEqual(calculate_ioi_scores({"A": "1"}, []), (False, "Invalid problems"))

    def test_i3_maximum_not_positive_true(self):
        self.assertEqual(calculate_ioi_scores({"A": 0}, []), (False, "Invalid problems"))

    def test_i3_false(self):
        self.assertTrue(calculate_ioi_scores({"A": 0.1}, [])[0])

    def test_i4_submissions_not_list_true(self):
        self.assertEqual(calculate_ioi_scores(P, ()), (False, "Invalid submissions"))

    def test_i4_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub()])[0])

    def test_i5_not_dict_true(self):
        self.assertEqual(calculate_ioi_scores(P, ["x"]), (False, "Invalid submission"))

    def test_i5_missing_key_true(self):
        self.assertEqual(calculate_ioi_scores(P, [{"team": "r"}]), (False, "Invalid submission"))

    def test_i5_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub()])[0])

    def test_i6_team_not_str_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team=1)]), (False, "Invalid submission"))

    def test_i6_team_blank_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team=" ")]), (False, "Invalid submission"))

    def test_i6_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub(team="x")])[0])

    def test_i7_unknown_problem_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(problem="Z")]), (False, "Unknown problem"))

    def test_i7_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub(problem="B")])[0])

    def test_i8_points_not_number_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points="1")]), (False, "Invalid points"))

    def test_i8_points_negative_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=-1)]), (False, "Invalid points"))

    def test_i8_points_above_maximum_true(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=11)]), (False, "Invalid points"))

    def test_i8_false(self):
        self.assertTrue(calculate_ioi_scores(P, [sub(points=10)])[0])

    def test_i9_new_team_new_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [sub()])[1][0]["total"], 5)

    def test_i9_existing_problem_higher_score(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=2), sub(points=9)])[1][0]["total"], 9)

    def test_i9_existing_problem_lower_score(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=9), sub(points=2)])[1][0]["total"], 9)

    def test_i9_existing_team_new_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(), sub(problem="B", points=7)])[1][0]["total"], 12)

    def test_i10_loop_zero_teams(self):
        self.assertEqual(calculate_ioi_scores(P, []), (True, []))

    def test_i10_loop_many_teams(self):
        ok, r = calculate_ioi_scores(P, [sub("a"), sub("b"), sub("c")])
        self.assertEqual(len(r), 3)


if __name__ == "__main__":
    unittest.main()
