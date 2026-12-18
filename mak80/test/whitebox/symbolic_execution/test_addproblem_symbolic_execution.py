# White-box testing, technique: symbolic execution and concolic testing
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


class TestSymbolicExecution(unittest.TestCase):
    def test_P1_invalid_contest(self):
        self.assertEqual(add_problem(None, prob(), 0)[1], "Invalid contest")

    def test_P2_started(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, prob(), 5)[1], "Contest already started")

    def test_P3_invalid_problem(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, 0, 4)[1], "Invalid problem")

    def test_P4_id_required(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, {"id": ""}, 4)[1], "Problem id is required")

    def test_P5_title_required(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, {"id": "a", "title": ""}, 4)[1], "Title is required")

    def test_P6_title_long(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, prob(title="x" * 101), 4)[1], "Title too long")

    def test_P7_time_limit(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, prob(time_limit=0), 4)[1], "Invalid time limit")

    def test_P8_memory(self):
        self.assertEqual(add_problem({"start": 5, "problems": []}, prob(memory_mb=0), 4)[1], "Invalid memory limit")

    def test_P9_full(self):
        self.assertEqual(add_problem(contest(MAX_PROBLEMS, 5), prob(id="zz"), 4)[1], "Too many problems")

    def test_P10_duplicate(self):
        self.assertEqual(add_problem(contest(1, 5), prob(id="P0"), 4)[1], "Duplicate problem id")

    def test_P11_success(self):
        ok, c = add_problem(contest(1, 5), prob(id="n"), 4)
        self.assertTrue(ok)
        self.assertEqual(c["problems"][1], {"id": "N", "title": "Sum", "time_limit": 2, "memory_mb": 256})

    def test_concolic_run1_success_path(self):
        self.assertTrue(add_problem({"start": 10, "problems": []}, prob(id="a", time_limit=5), 1)[0])

    def test_concolic_negate_time_upper(self):
        self.assertFalse(add_problem({"start": 10, "problems": []}, prob(id="a", time_limit=10.5), 1)[0])

    def test_concolic_negate_time_lower(self):
        self.assertFalse(add_problem({"start": 10, "problems": []}, prob(id="a", time_limit=0.5), 1)[0])

    def test_concolic_negate_memory_upper(self):
        self.assertFalse(add_problem({"start": 10, "problems": []}, prob(id="a", memory_mb=1025), 1)[0])

    def test_concolic_negate_memory_lower(self):
        self.assertFalse(add_problem({"start": 10, "problems": []}, prob(id="a", memory_mb=15), 1)[0])


if __name__ == "__main__":
    unittest.main()
