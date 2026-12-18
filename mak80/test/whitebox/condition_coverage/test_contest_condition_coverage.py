# White-box testing, technique: condition coverage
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


class TestConditionCoverage(unittest.TestCase):
    def test_name_not_string(self):
        self.assertEqual(create_contest(5, START, END, [], NOW)[1], "Name is required")

    def test_name_string_but_blank(self):
        self.assertEqual(create_contest("  ", START, END, [], NOW)[1], "Name is required")

    def test_name_both_false(self):
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_start_not_datetime(self):
        self.assertEqual(create_contest("A", None, END, [], NOW)[1], "Invalid time")

    def test_end_not_datetime_only(self):
        self.assertEqual(create_contest("A", START, None, [], NOW)[1], "Invalid time")

    def test_both_datetimes(self):
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_start_equal_end(self):
        self.assertEqual(create_contest("A", START, START, [], NOW)[1], "Start must be before end")

    def test_start_greater_than_end(self):
        self.assertEqual(create_contest("A", END, START, [], NOW)[1], "Start must be before end")

    def test_overlap_both_true(self):
        ex = [existing("b", START, END)]
        self.assertEqual(create_contest("A", START, END, ex, NOW)[1], "Overlaps another contest")

    def test_overlap_first_false_existing_ended_before(self):
        ex = [existing("b", START - timedelta(hours=3), START - timedelta(hours=1))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])

    def test_overlap_first_true_second_false_existing_starts_after(self):
        ex = [existing("b", END + timedelta(hours=1), END + timedelta(hours=3))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])

    def test_name_equal_true_and_false(self):
        ex = [existing("A", END + timedelta(days=1), END + timedelta(days=1, hours=1))]
        self.assertEqual(create_contest("a", START, END, ex, NOW)[1], "Duplicate name")
        ex = [existing("Z", END + timedelta(days=1), END + timedelta(days=1, hours=1))]
        self.assertTrue(create_contest("a", START, END, ex, NOW)[0])


if __name__ == "__main__":
    unittest.main()
