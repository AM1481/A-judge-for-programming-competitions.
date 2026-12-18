# Black-box testing, technique: boundary value analysis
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


class TestBoundaryValue(unittest.TestCase):
    def test_now_one_before_start(self):
        self.assertTrue(add_problem(contest(), prob(), 99)[0])

    def test_now_equal_start(self):
        self.assertEqual(add_problem(contest(), prob(), 100), (False, "Contest already started"))

    def test_now_one_after_start(self):
        self.assertEqual(add_problem(contest(), prob(), 101), (False, "Contest already started"))

    def test_title_length_1(self):
        self.assertTrue(add_problem(contest(), prob(title="x"), 50)[0])

    def test_title_length_100(self):
        self.assertTrue(add_problem(contest(), prob(title="x" * 100), 50)[0])

    def test_title_length_101(self):
        self.assertEqual(add_problem(contest(), prob(title="x" * 101), 50), (False, "Title too long"))

    def test_title_100_with_outer_spaces(self):
        self.assertTrue(add_problem(contest(), prob(title=" " + "x" * 100 + " "), 50)[0])

    def test_time_limit_below_min(self):
        self.assertFalse(add_problem(contest(), prob(time_limit=0.99), 50)[0])

    def test_time_limit_min(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=1), 50)[0])

    def test_time_limit_above_min(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=1.01), 50)[0])

    def test_time_limit_below_max(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=9.99), 50)[0])

    def test_time_limit_max(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=10), 50)[0])

    def test_time_limit_above_max(self):
        self.assertFalse(add_problem(contest(), prob(time_limit=10.01), 50)[0])

    def test_memory_below_min(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=15), 50)[0])

    def test_memory_min(self):
        self.assertTrue(add_problem(contest(), prob(memory_mb=16), 50)[0])

    def test_memory_above_min(self):
        self.assertTrue(add_problem(contest(), prob(memory_mb=17), 50)[0])

    def test_memory_below_max(self):
        self.assertTrue(add_problem(contest(), prob(memory_mb=1023), 50)[0])

    def test_memory_max(self):
        self.assertTrue(add_problem(contest(), prob(memory_mb=1024), 50)[0])

    def test_memory_above_max(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=1025), 50)[0])

    def test_problems_count_25_allows_one_more(self):
        self.assertTrue(add_problem(contest(MAX_PROBLEMS - 1), prob(id="zz"), 50)[0])

    def test_problems_count_26_is_full(self):
        self.assertEqual(add_problem(contest(MAX_PROBLEMS), prob(id="zz"), 50), (False, "Too many problems"))

    def test_problems_count_27_is_full(self):
        self.assertFalse(add_problem(contest(MAX_PROBLEMS + 1), prob(id="zz"), 50)[0])

    def test_empty_problem_list_ok(self):
        self.assertTrue(add_problem(contest(0), prob(), 50)[0])


if __name__ == "__main__":
    unittest.main()
