# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


class TestStatementCoverage(unittest.TestCase):
    def test_score_empty_statements(self):
        self.assertEqual(calculate_score([]), {"solved": 0, "penalty": 0})

    def test_score_accepted_statements(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 4, "Accepted")]), {"solved": 1, "penalty": 4})

    def test_score_wrong_statement(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 4, "Wrong Answer")])["solved"], 0)

    def test_score_compile_error_statement(self):
        self.assertEqual(calculate_score([sub(1, "t", "A", 4, "Compile Error")])["solved"], 0)

    def test_not_a_list_statement(self):
        self.assertFalse(rejudge_submission({}, 1, "Accepted")[0])

    def test_invalid_verdict_statement(self):
        self.assertFalse(rejudge_submission([], 1, "Nope")[0])

    def test_invalid_submission_statement(self):
        self.assertFalse(rejudge_submission([5], 1, "Accepted")[0])

    def test_not_found_statement(self):
        self.assertFalse(rejudge_submission([sub(1, "t", "A", 1, "Wrong Answer")], 2, "Accepted")[0])

    def test_unchanged_statement(self):
        self.assertFalse(rejudge_submission([sub(1, "t", "A", 1, "Wrong Answer")], 1, "Wrong Answer")[0])

    def test_success_statements(self):
        ok, r = rejudge_submission([sub(1, "t", "A", 1, "Wrong Answer")], 1, "Accepted")
        self.assertTrue(ok)
        self.assertEqual(set(r), {"submissions", "team", "before", "after"})


if __name__ == "__main__":
    unittest.main()
