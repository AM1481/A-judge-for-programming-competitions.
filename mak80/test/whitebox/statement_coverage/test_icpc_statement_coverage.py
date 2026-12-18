# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.icpc import calculate_team_score, rank_teams


def sub(problem, minute, verdict):
    return {"problem": problem, "minute": minute, "verdict": verdict}


class TestStatementCoverage(unittest.TestCase):
    def test_every_validation_return(self):
        for bad in ("x", ["x"], [sub("", 1, "Accepted")], [sub("A", -1, "Accepted")], [sub("A", 1, 5)]):
            self.assertFalse(calculate_team_score(bad)[0])

    def test_all_scoring_statements(self):
        subs = [sub("A", 1, "Compile Error"), sub("A", 2, "Wrong Answer"), sub("A", 3, "Accepted"),
                sub("A", 4, "Accepted"), sub("B", 5, "Wrong Answer")]
        ok, r = calculate_team_score(subs)
        self.assertEqual((r["solved"], r["penalty"]), (1, 23))

    def test_rank_statements(self):
        ok, t = rank_teams({"a": [sub("A", 1, "Accepted")], "b": [sub("A", 1, "Accepted")], "c": []})
        self.assertEqual([row["rank"] for row in t], [1, 1, 3])
        self.assertFalse(rank_teams({"a": "bad"})[0])


if __name__ == "__main__":
    unittest.main()
