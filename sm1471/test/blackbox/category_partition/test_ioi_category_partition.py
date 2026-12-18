# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores

P = {"A": 100, "B": 50}


def sub(team, problem, points):
    return {"team": team, "problem": problem, "points": points}


class TestScoreSubmission(unittest.TestCase):
    def test_all_tests_passed(self):
        self.assertEqual(score_submission(10, 10, 100), (True, 100.0))

    def test_no_tests_passed(self):
        self.assertEqual(score_submission(0, 10, 100), (True, 0.0))

    def test_half_passed(self):
        self.assertEqual(score_submission(5, 10, 100), (True, 50.0))

    def test_three_of_four(self):
        self.assertEqual(score_submission(3, 4, 100), (True, 75.0))

    def test_result_rounded_to_two_places(self):
        self.assertEqual(score_submission(1, 3, 100), (True, 33.33))

    def test_float_max_points(self):
        self.assertEqual(score_submission(1, 2, 7.5), (True, 3.75))

    def test_passed_is_a_string(self):
        self.assertEqual(score_submission("3", 4, 100), (False, "Invalid passed"))

    def test_passed_is_a_float(self):
        self.assertEqual(score_submission(2.5, 4, 100), (False, "Invalid passed"))

    def test_passed_is_none(self):
        self.assertEqual(score_submission(None, 4, 100), (False, "Invalid passed"))

    def test_passed_is_a_bool(self):
        self.assertEqual(score_submission(True, 4, 100), (False, "Invalid passed"))

    def test_passed_negative(self):
        self.assertEqual(score_submission(-1, 4, 100), (False, "Invalid passed"))

    def test_passed_more_than_total(self):
        self.assertEqual(score_submission(5, 4, 100), (False, "Invalid passed"))

    def test_total_is_a_string(self):
        self.assertEqual(score_submission(1, "4", 100), (False, "Invalid total"))

    def test_total_is_a_float(self):
        self.assertEqual(score_submission(1, 4.0, 100), (False, "Invalid total"))

    def test_total_is_a_bool(self):
        self.assertEqual(score_submission(1, True, 100), (False, "Invalid total"))

    def test_total_zero(self):
        self.assertEqual(score_submission(0, 0, 100), (False, "Invalid total"))

    def test_total_negative(self):
        self.assertEqual(score_submission(0, -3, 100), (False, "Invalid total"))

    def test_max_points_is_a_string(self):
        self.assertEqual(score_submission(1, 4, "100"), (False, "Invalid max points"))

    def test_max_points_is_a_bool(self):
        self.assertEqual(score_submission(1, 4, True), (False, "Invalid max points"))

    def test_max_points_zero(self):
        self.assertEqual(score_submission(1, 4, 0), (False, "Invalid max points"))

    def test_max_points_negative(self):
        self.assertEqual(score_submission(1, 4, -10), (False, "Invalid max points"))


class TestCalculateIoiScores(unittest.TestCase):
    def test_empty_submissions(self):
        self.assertEqual(calculate_ioi_scores(P, []), (True, []))

    def test_single_submission(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 40)])
        self.assertEqual(r, [{"team": "red", "total": 40, "per_problem": {"A": 40}}])

    def test_best_score_is_used(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 40), sub("red", "A", 70), sub("red", "A", 20)])
        self.assertEqual(r[0]["per_problem"], {"A": 70})

    def test_scores_added_across_problems(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 70), sub("red", "B", 50)])
        self.assertEqual(r[0]["total"], 120)

    def test_two_teams_ranked_by_total(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 10), sub("blue", "A", 90)])
        self.assertEqual([x["team"] for x in r], ["blue", "red"])

    def test_tie_broken_by_team_name(self):
        ok, r = calculate_ioi_scores(P, [sub("zeta", "A", 50), sub("alpha", "A", 50)])
        self.assertEqual([x["team"] for x in r], ["alpha", "zeta"])

    def test_zero_points_team_still_listed(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 0)])
        self.assertEqual(r[0]["total"], 0)

    def test_full_marks(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 100), sub("red", "B", 50)])
        self.assertEqual(r[0]["total"], 150)

    def test_float_points(self):
        ok, r = calculate_ioi_scores(P, [sub("red", "A", 33.33), sub("red", "B", 16.67)])
        self.assertEqual(r[0]["total"], 50.0)

    def test_problems_not_a_dict(self):
        self.assertEqual(calculate_ioi_scores(["A"], []), (False, "Invalid problems"))

    def test_problems_empty(self):
        self.assertEqual(calculate_ioi_scores({}, []), (False, "Invalid problems"))

    def test_problem_name_blank(self):
        self.assertEqual(calculate_ioi_scores({" ": 10}, []), (False, "Invalid problems"))

    def test_problem_name_not_a_string(self):
        self.assertEqual(calculate_ioi_scores({1: 10}, []), (False, "Invalid problems"))

    def test_problem_maximum_not_a_number(self):
        self.assertEqual(calculate_ioi_scores({"A": "10"}, []), (False, "Invalid problems"))

    def test_problem_maximum_zero(self):
        self.assertEqual(calculate_ioi_scores({"A": 0}, []), (False, "Invalid problems"))

    def test_problem_maximum_negative(self):
        self.assertEqual(calculate_ioi_scores({"A": -5}, []), (False, "Invalid problems"))

    def test_submissions_not_a_list(self):
        self.assertEqual(calculate_ioi_scores(P, "x"), (False, "Invalid submissions"))

    def test_submissions_none(self):
        self.assertEqual(calculate_ioi_scores(P, None), (False, "Invalid submissions"))

    def test_submission_not_a_dict(self):
        self.assertEqual(calculate_ioi_scores(P, [5]), (False, "Invalid submission"))

    def test_submission_missing_team(self):
        self.assertEqual(calculate_ioi_scores(P, [{"problem": "A", "points": 1}]), (False, "Invalid submission"))

    def test_submission_missing_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [{"team": "r", "points": 1}]), (False, "Invalid submission"))

    def test_submission_missing_points(self):
        self.assertEqual(calculate_ioi_scores(P, [{"team": "r", "problem": "A"}]), (False, "Invalid submission"))

    def test_submission_team_not_a_string(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(5, "A", 1)]), (False, "Invalid submission"))

    def test_submission_team_blank(self):
        self.assertEqual(calculate_ioi_scores(P, [sub("  ", "A", 1)]), (False, "Invalid submission"))

    def test_submission_unknown_problem(self):
        self.assertEqual(calculate_ioi_scores(P, [sub("r", "Z", 1)]), (False, "Unknown problem"))

    def test_submission_points_not_a_number(self):
        self.assertEqual(calculate_ioi_scores(P, [sub("r", "A", "5")]), (False, "Invalid points"))

    def test_submission_points_negative(self):
        self.assertEqual(calculate_ioi_scores(P, [sub("r", "A", -1)]), (False, "Invalid points"))

    def test_submission_points_above_problem_maximum(self):
        self.assertEqual(calculate_ioi_scores(P, [sub("r", "B", 51)]), (False, "Invalid points"))

    def test_submission_points_bool(self):
        self.assertEqual(calculate_ioi_scores(P, [sub("r", "A", True)]), (False, "Invalid points"))

    def test_input_is_not_changed(self):
        subs = [sub("red", "A", 40), sub("red", "A", 70)]
        before = [dict(s) for s in subs]
        calculate_ioi_scores(P, subs)
        self.assertEqual(subs, before)


if __name__ == "__main__":
    unittest.main()
