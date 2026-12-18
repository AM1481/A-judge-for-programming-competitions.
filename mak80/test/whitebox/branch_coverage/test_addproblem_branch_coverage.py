# White-box testing, technique: branch coverage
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


class TestBranchCoverage(unittest.TestCase):
    def test_contest_check_true(self):
        self.assertEqual(add_problem([], prob(), 50)[1], "Invalid contest")

    def test_contest_check_false(self):
        self.assertTrue(add_problem(contest(), prob(), 50)[0])

    def test_started_true(self):
        self.assertEqual(add_problem(contest(), prob(), 100)[1], "Contest already started")

    def test_started_false(self):
        self.assertTrue(add_problem(contest(), prob(), 99)[0])

    def test_problem_check_true(self):
        self.assertEqual(add_problem(contest(), [], 50)[1], "Invalid problem")

    def test_problem_check_false(self):
        self.assertTrue(add_problem(contest(), prob(), 50)[0])

    def test_id_check_true(self):
        self.assertEqual(add_problem(contest(), prob(id=None), 50)[1], "Problem id is required")

    def test_id_check_false(self):
        self.assertTrue(add_problem(contest(), prob(id="x"), 50)[0])

    def test_title_check_true(self):
        self.assertEqual(add_problem(contest(), prob(title=None), 50)[1], "Title is required")

    def test_title_check_false(self):
        self.assertTrue(add_problem(contest(), prob(title="ok"), 50)[0])

    def test_title_length_true(self):
        self.assertEqual(add_problem(contest(), prob(title="x" * 200), 50)[1], "Title too long")

    def test_title_length_false(self):
        self.assertTrue(add_problem(contest(), prob(title="x" * 100), 50)[0])

    def test_time_check_true(self):
        self.assertEqual(add_problem(contest(), prob(time_limit=99), 50)[1], "Invalid time limit")

    def test_time_check_false(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=5), 50)[0])

    def test_memory_check_true(self):
        self.assertEqual(add_problem(contest(), prob(memory_mb=1), 50)[1], "Invalid memory limit")

    def test_memory_check_false(self):
        self.assertTrue(add_problem(contest(), prob(memory_mb=512), 50)[0])

    def test_max_check_true(self):
        self.assertEqual(add_problem(contest(MAX_PROBLEMS), prob(id="zz"), 50)[1], "Too many problems")

    def test_max_check_false(self):
        self.assertTrue(add_problem(contest(3), prob(id="zz"), 50)[0])

    def test_duplicate_true(self):
        self.assertEqual(add_problem(contest(2), prob(id="p1"), 50)[1], "Duplicate problem id")

    def test_duplicate_false_loop_ends(self):
        self.assertTrue(add_problem(contest(2), prob(id="p9"), 50)[0])

    def test_loop_not_entered(self):
        self.assertTrue(add_problem(contest(0), prob(), 50)[0])


if __name__ == "__main__":
    unittest.main()
