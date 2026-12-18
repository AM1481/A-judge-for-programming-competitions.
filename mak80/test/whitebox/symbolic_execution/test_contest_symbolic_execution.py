# White-box testing, technique: symbolic execution and concolic testing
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


class TestSymbolicPaths(unittest.TestCase):

    def test_P1_name_not_str(self):
        self.assertEqual(create_contest(None, START, END, [], NOW), (False, "Name is required"))

    def test_P2_name_blank(self):
        self.assertEqual(create_contest(" ", START, END, [], NOW), (False, "Name is required"))

    def test_P3_start_not_datetime(self):
        self.assertEqual(create_contest("A", 1, END, [], NOW), (False, "Invalid time"))

    def test_P4_end_not_datetime(self):
        self.assertEqual(create_contest("A", START, 1, [], NOW), (False, "Invalid time"))

    def test_P5_start_not_before_end(self):
        self.assertEqual(create_contest("A", END, START, [], NOW), (False, "Start must be before end"))

    def test_P6_start_in_past(self):
        s = NOW - timedelta(minutes=1)
        self.assertEqual(create_contest("A", s, s + timedelta(hours=1), [], NOW), (False, "Start is in the past"))

    def test_P7_too_short(self):
        self.assertEqual(create_contest("A", START, START + timedelta(minutes=29), [], NOW), (False, "Too short"))

    def test_P8_too_long(self):
        self.assertEqual(create_contest("A", START, START + timedelta(minutes=1441), [], NOW), (False, "Too long"))

    def test_P9_duplicate_name(self):
        ex = [existing("a", START, END)]
        self.assertEqual(create_contest("A", START, END, ex, NOW), (False, "Duplicate name"))

    def test_P10_overlap(self):
        ex = [existing("b", START, END)]
        self.assertEqual(create_contest("A", START, END, ex, NOW), (False, "Overlaps another contest"))

    def test_P11_success(self):
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])

    def test_concolic_negations_of_valid_run(self):
        base = dict(name="A", start=START, end=END, existing=[], now=NOW)
        negations = [
            ({"name": ""}, "Name is required"),
            ({"start": None}, "Invalid time"),
            ({"start": END, "end": START}, "Start must be before end"),
            ({"now": START + timedelta(minutes=1)}, "Start is in the past"),
            ({"end": START + timedelta(minutes=29)}, "Too short"),
            ({"end": START + timedelta(minutes=1441)}, "Too long"),
            ({"existing": [existing("a", START + timedelta(days=9), START + timedelta(days=9, hours=1))]}, "Duplicate name"),
            ({"existing": [existing("b", START, END)]}, "Overlaps another contest"),
        ]
        self.assertTrue(create_contest(**base)[0])
        for change, message in negations:
            with self.subTest(change=message):
                args = dict(base)
                args.update(change)
                self.assertEqual(create_contest(**args), (False, message))


if __name__ == "__main__":
    unittest.main()
