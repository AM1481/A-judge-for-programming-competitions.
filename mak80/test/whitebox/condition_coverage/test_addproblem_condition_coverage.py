# White-box testing, technique: condition coverage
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


class TestConditionCoverage(unittest.TestCase):
    def test_contest_not_dict(self):
        self.assertFalse(add_problem("x", prob(), 50)[0])

    def test_contest_dict_without_start(self):
        self.assertFalse(add_problem({"problems": []}, prob(), 50)[0])

    def test_contest_dict_with_start_without_problems(self):
        self.assertFalse(add_problem({"start": 100}, prob(), 50)[0])

    def test_contest_all_conditions_false(self):
        self.assertTrue(add_problem(contest(), prob(), 50)[0])

    def test_id_not_string(self):
        self.assertFalse(add_problem(contest(), prob(id=1), 50)[0])

    def test_id_string_but_blank(self):
        self.assertFalse(add_problem(contest(), prob(id=" "), 50)[0])

    def test_id_both_false(self):
        self.assertTrue(add_problem(contest(), prob(id="q"), 50)[0])

    def test_title_not_string(self):
        self.assertFalse(add_problem(contest(), prob(title=1), 50)[0])

    def test_title_string_but_blank(self):
        self.assertFalse(add_problem(contest(), prob(title=" "), 50)[0])

    def test_title_both_false(self):
        self.assertTrue(add_problem(contest(), prob(title="ok"), 50)[0])

    def test_time_not_number(self):
        self.assertFalse(add_problem(contest(), prob(time_limit="2"), 50)[0])

    def test_time_number_below_min(self):
        self.assertFalse(add_problem(contest(), prob(time_limit=0), 50)[0])

    def test_time_number_above_max(self):
        self.assertFalse(add_problem(contest(), prob(time_limit=11), 50)[0])

    def test_time_number_in_range(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=3), 50)[0])

    def test_memory_not_number(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=None), 50)[0])

    def test_memory_number_below_min(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=1), 50)[0])

    def test_memory_number_above_max(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=5000), 50)[0])

    def test_memory_number_in_range(self):
        self.assertTrue(add_problem(contest(), prob(memory_mb=100), 50)[0])

    def test_number_check_rejects_bool(self):
        self.assertFalse(add_problem(contest(), prob(memory_mb=True), 50)[0])


if __name__ == "__main__":
    unittest.main()
