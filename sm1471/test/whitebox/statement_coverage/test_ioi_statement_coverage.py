# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores, _is_number

P = {"A": 10}


def sub(team="red", problem="A", points=5):
    return {"team": team, "problem": problem, "points": points}


class TestStatementCoverage(unittest.TestCase):
    def test_is_number_statement(self):
        self.assertTrue(_is_number(1))

    def test_score_invalid_passed_type_statement(self):
        self.assertEqual(score_submission("1", 2, 10), (False, "Invalid passed"))

    def test_score_invalid_total_statement(self):
        self.assertEqual(score_submission(1, 0, 10), (False, "Invalid total"))

    def test_score_invalid_passed_range_statement(self):
        self.assertEqual(score_submission(3, 2, 10), (False, "Invalid passed"))

    def test_score_invalid_max_points_statement(self):
        self.assertEqual(score_submission(1, 2, 0), (False, "Invalid max points"))

    def test_score_result_statement(self):
        self.assertEqual(score_submission(1, 2, 10), (True, 5.0))

    def test_ioi_invalid_problems_container_statement(self):
        self.assertEqual(calculate_ioi_scores(None, []), (False, "Invalid problems"))

    def test_ioi_invalid_problem_name_statement(self):
        self.assertEqual(calculate_ioi_scores({"": 5}, []), (False, "Invalid problems"))

    def test_ioi_invalid_problem_maximum_statement(self):
        self.assertEqual(calculate_ioi_scores({"A": 0}, []), (False, "Invalid problems"))

    def test_ioi_invalid_submissions_statement(self):
        self.assertEqual(calculate_ioi_scores(P, 5), (False, "Invalid submissions"))

    def test_ioi_invalid_submission_shape_statement(self):
        self.assertEqual(calculate_ioi_scores(P, [1]), (False, "Invalid submission"))

    def test_ioi_invalid_team_statement(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(team="")]), (False, "Invalid submission"))

    def test_ioi_unknown_problem_statement(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(problem="Q")]), (False, "Unknown problem"))

    def test_ioi_invalid_points_statement(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=99)]), (False, "Invalid points"))

    def test_ioi_first_score_stored_statement(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=3)])[1][0]["per_problem"], {"A": 3})

    def test_ioi_higher_score_replaces_statement(self):
        self.assertEqual(calculate_ioi_scores(P, [sub(points=3), sub(points=8)])[1][0]["per_problem"], {"A": 8})

    def test_ioi_results_built_sorted_statement(self):
        ok, r = calculate_ioi_scores(P, [sub("b", points=1), sub("a", points=9)])
        self.assertEqual([x["team"] for x in r], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
