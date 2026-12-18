# Black-box testing, technique: category partition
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


class TestCategoryPartition(unittest.TestCase):
    def test_valid_problem_added(self):
        ok, c = add_problem(contest(), prob(), 50)
        self.assertTrue(ok)
        self.assertEqual(len(c["problems"]), 1)

    def test_id_uppercased(self):
        self.assertEqual(add_problem(contest(), prob(id="b"), 50)[1]["problems"][0]["id"], "B")

    def test_id_and_title_trimmed(self):
        c = add_problem(contest(), prob(id=" b ", title="  Sum  "), 50)[1]["problems"][0]
        self.assertEqual((c["id"], c["title"]), ("B", "Sum"))

    def test_original_contest_not_changed(self):
        c = contest()
        add_problem(c, prob(), 50)
        self.assertEqual(c["problems"], [])

    def test_contest_not_dict(self):
        self.assertEqual(add_problem("x", prob(), 50), (False, "Invalid contest"))

    def test_contest_none(self):
        self.assertEqual(add_problem(None, prob(), 50), (False, "Invalid contest"))

    def test_contest_missing_start(self):
        self.assertEqual(add_problem({"problems": []}, prob(), 50), (False, "Invalid contest"))

    def test_contest_missing_problems(self):
        self.assertEqual(add_problem({"start": 100}, prob(), 50), (False, "Invalid contest"))

    def test_contest_already_started(self):
        self.assertEqual(add_problem(contest(), prob(), 150), (False, "Contest already started"))

    def test_problem_not_dict(self):
        self.assertEqual(add_problem(contest(), "x", 50), (False, "Invalid problem"))

    def test_problem_none(self):
        self.assertEqual(add_problem(contest(), None, 50), (False, "Invalid problem"))

    def test_id_missing(self):
        p = prob()
        del p["id"]
        self.assertEqual(add_problem(contest(), p, 50), (False, "Problem id is required"))

    def test_id_blank(self):
        self.assertEqual(add_problem(contest(), prob(id="  "), 50), (False, "Problem id is required"))

    def test_id_not_string(self):
        self.assertEqual(add_problem(contest(), prob(id=5), 50), (False, "Problem id is required"))

    def test_title_missing(self):
        p = prob()
        del p["title"]
        self.assertEqual(add_problem(contest(), p, 50), (False, "Title is required"))

    def test_title_blank(self):
        self.assertEqual(add_problem(contest(), prob(title=" "), 50), (False, "Title is required"))

    def test_title_not_string(self):
        self.assertEqual(add_problem(contest(), prob(title=3), 50), (False, "Title is required"))

    def test_title_too_long(self):
        self.assertEqual(add_problem(contest(), prob(title="x" * 101), 50), (False, "Title too long"))

    def test_time_limit_text(self):
        self.assertEqual(add_problem(contest(), prob(time_limit="2"), 50), (False, "Invalid time limit"))

    def test_time_limit_bool(self):
        self.assertEqual(add_problem(contest(), prob(time_limit=True), 50), (False, "Invalid time limit"))

    def test_time_limit_missing(self):
        p = prob()
        del p["time_limit"]
        self.assertEqual(add_problem(contest(), p, 50), (False, "Invalid time limit"))

    def test_time_limit_too_small(self):
        self.assertEqual(add_problem(contest(), prob(time_limit=0), 50), (False, "Invalid time limit"))

    def test_time_limit_too_big(self):
        self.assertEqual(add_problem(contest(), prob(time_limit=11), 50), (False, "Invalid time limit"))

    def test_time_limit_float_ok(self):
        self.assertTrue(add_problem(contest(), prob(time_limit=2.5), 50)[0])

    def test_memory_text(self):
        self.assertEqual(add_problem(contest(), prob(memory_mb="64"), 50), (False, "Invalid memory limit"))

    def test_memory_missing(self):
        p = prob()
        del p["memory_mb"]
        self.assertEqual(add_problem(contest(), p, 50), (False, "Invalid memory limit"))

    def test_memory_too_small(self):
        self.assertEqual(add_problem(contest(), prob(memory_mb=8), 50), (False, "Invalid memory limit"))

    def test_memory_too_big(self):
        self.assertEqual(add_problem(contest(), prob(memory_mb=2048), 50), (False, "Invalid memory limit"))

    def test_duplicate_id(self):
        c = add_problem(contest(), prob(id="a"), 50)[1]
        self.assertEqual(add_problem(c, prob(id="a"), 50), (False, "Duplicate problem id"))

    def test_duplicate_id_different_case(self):
        c = add_problem(contest(), prob(id="a"), 50)[1]
        self.assertEqual(add_problem(c, prob(id="A"), 50), (False, "Duplicate problem id"))

    def test_too_many_problems(self):
        self.assertEqual(add_problem(contest(MAX_PROBLEMS), prob(id="zz"), 50), (False, "Too many problems"))

    def test_second_problem_added(self):
        c = add_problem(contest(), prob(id="a"), 50)[1]
        ok, c2 = add_problem(c, prob(id="b"), 50)
        self.assertTrue(ok)
        self.assertEqual([p["id"] for p in c2["problems"]], ["A", "B"])


if __name__ == "__main__":
    unittest.main()
