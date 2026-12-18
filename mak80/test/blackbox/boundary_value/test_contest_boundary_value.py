# Black-box testing, technique: boundary value analysis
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


def run(minutes, **kw):
    return create_contest("A", kw.get("start", START), kw.get("start", START) + timedelta(minutes=minutes), [], NOW)


class TestBoundaries(unittest.TestCase):
    def test_duration_29_30_31(self):
        self.assertEqual(run(29), (False, "Too short"))
        self.assertTrue(run(30)[0])
        self.assertTrue(run(31)[0])

    def test_duration_1439_1440_1441(self):
        self.assertTrue(run(1439)[0])
        self.assertTrue(run(1440)[0])
        self.assertEqual(run(1441), (False, "Too long"))

    def test_start_equals_now_is_allowed(self):
        self.assertTrue(create_contest("A", NOW, NOW + timedelta(hours=1), [], NOW)[0])

    def test_start_one_second_before_now(self):
        s = NOW - timedelta(seconds=1)
        self.assertEqual(create_contest("A", s, s + timedelta(hours=1), [], NOW), (False, "Start is in the past"))

    def test_start_equals_end(self):
        self.assertEqual(create_contest("A", START, START, [], NOW), (False, "Start must be before end"))

    def test_end_one_second_after_start(self):
        self.assertEqual(create_contest("A", START, START + timedelta(seconds=1), [], NOW), (False, "Too short"))

    def test_back_to_back_contests_allowed(self):
        ex = [existing("Other", START - timedelta(hours=2), START)]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])
        ex = [existing("Other", END, END + timedelta(hours=2))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])

    def test_overlap_by_one_second(self):
        ex = [existing("Other", START - timedelta(hours=2), START + timedelta(seconds=1))]
        self.assertEqual(create_contest("A", START, END, ex, NOW), (False, "Overlaps another contest"))
        ex = [existing("Other", END - timedelta(seconds=1), END + timedelta(hours=2))]
        self.assertEqual(create_contest("A", START, END, ex, NOW), (False, "Overlaps another contest"))

    def test_name_length_boundary(self):
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])
        self.assertFalse(create_contest(" ", START, END, [], NOW)[0])
        self.assertFalse(create_contest("", START, END, [], NOW)[0])


if __name__ == "__main__":
    unittest.main()
