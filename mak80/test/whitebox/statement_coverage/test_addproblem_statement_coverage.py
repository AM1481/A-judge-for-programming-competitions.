# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: add_problem() in addproblem.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from mak80.addproblem import add_problem, MAX_PROBLEMS


def contest(n=0, start=100):
    return {"start": start, "problems": [{"id": "P%d" % i, "title": "t", "time_limit": 2, "memory_mb": 64} for i in range(n)]}


def prob(**kw):
    p = {"id": "a", "title": "Sum", "time_limit": 2, "memory_mb": 256}
    p.update(kw)
    return p


class TestStatementCoverage(unittest.TestCase):
    def test_invalid_contest_statement(self):
        self.assertFalse(add_problem(None, prob(), 50)[0])

    def test_started_statement(self):
        self.assertFalse(add_problem(contest(), prob(), 100)[0])

    def test_invalid_problem_statement(self):
        self.assertFalse(add_problem(contest(), 5, 50)[0])

    def test_id_statement(self):
        self.assertFalse(add_problem(contest(), prob(id=""), 50)[0])

    def test_title_required_statement(self):
        self.assertFalse(add_problem(contest(), prob(title=""), 50)[0])

    def test_title_long_statement(self):
        self.assertFalse(add_problem(contest(), prob(title="x" * 101), 50)[0])

    def test_time_limit_statement(self):
        self.assertFalse(add_problem(contest(), prob(time_limit=0), 50)[0])

    def test_memory_statement(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=0), 50)[0])

    def test_too_many_statement(self):
        self.assertFalse(add_problem(contest(MAX_PROBLEMS), prob(id="zz"), 50)[0])

    def test_duplicate_statement(self):
        self.assertFalse(add_problem(contest(1), prob(id="p0"), 50)[0])

    def test_success_statements(self):
        ok, c = add_problem(contest(1), prob(id="new"), 50)
        self.assertTrue(ok)
        self.assertEqual(c["problems"][-1]["id"], "NEW")


if __name__ == "__main__":
    unittest.main()
