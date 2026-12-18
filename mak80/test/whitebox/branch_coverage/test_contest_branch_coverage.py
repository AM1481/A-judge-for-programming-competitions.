# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: create_contest
# Each test states its input and expected result; run to see the actual result.

from datetime import datetime, timedelta
import unittest
from mak80.contest import create_contest

NOW = datetime(2026, 12, 20, 9, 0)
START = NOW + timedelta(hours=1)
END = START + timedelta(hours=2)


def existing(name, start, end):
    return {"name": name, "start": start, "end": end}


class TestBranchCoverage(unittest.TestCase):
    def test_name_branch_true_and_false(self):
        self.assertEqual(create_contest(None, START, END, [], NOW)[1], "Name is required")
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_time_type_branch_true_and_false(self):
        self.assertEqual(create_contest("A", 1, 2, [], NOW)[1], "Invalid time")
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_order_branch_true_and_false(self):
        self.assertEqual(create_contest("A", END, START, [], NOW)[1], "Start must be before end")
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_past_branch_true_and_false(self):
        s = NOW - timedelta(hours=1)
        self.assertEqual(create_contest("A", s, s + timedelta(hours=1), [], NOW)[1], "Start is in the past")
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_short_branch_true_and_false(self):
        self.assertEqual(create_contest("A", START, START + timedelta(minutes=1), [], NOW)[1], "Too short")
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_long_branch_true_and_false(self):
        self.assertEqual(create_contest("A", START, START + timedelta(days=2), [], NOW)[1], "Too long")
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_loop_zero_and_many_iterations(self):
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])
        ex = [existing("X", START + timedelta(days=2), START + timedelta(days=2, hours=1)),
              existing("Y", START + timedelta(days=4), START + timedelta(days=4, hours=1))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])

    def test_duplicate_branch_true_and_false(self):
        ex = [existing("a", START + timedelta(days=2), START + timedelta(days=2, hours=1))]
        self.assertEqual(create_contest("A", START, END, ex, NOW)[1], "Duplicate name")
        ex = [existing("b", START + timedelta(days=2), START + timedelta(days=2, hours=1))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])

    def test_overlap_branch_true_and_false(self):
        ex = [existing("b", START, END)]
        self.assertEqual(create_contest("A", START, END, ex, NOW)[1], "Overlaps another contest")
        ex = [existing("b", END, END + timedelta(hours=1))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])

    def test_second_existing_contest_triggers_error(self):
        ex = [existing("b", START + timedelta(days=3), START + timedelta(days=3, hours=1)),
              existing("c", START, END)]
        self.assertEqual(create_contest("A", START, END, ex, NOW)[1], "Overlaps another contest")


if __name__ == "__main__":
    unittest.main()
