# Black-box testing, technique: category partition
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


class TestCategories(unittest.TestCase):
    def test_valid_contest_no_existing(self):
        ok, c = create_contest("Spring Cup", START, END, [], NOW)
        self.assertTrue(ok)
        self.assertEqual(c, {"name": "Spring Cup", "start": START, "end": END})

    def test_name_is_trimmed(self):
        ok, c = create_contest("  Spring Cup  ", START, END, [], NOW)
        self.assertEqual(c["name"], "Spring Cup")

    def test_invalid_names(self):
        for bad in ("", "   ", None, 123, ["x"]):
            with self.subTest(name=bad):
                self.assertEqual(create_contest(bad, START, END, [], NOW), (False, "Name is required"))

    def test_invalid_times(self):
        self.assertEqual(create_contest("A", "2026-12-20", END, [], NOW), (False, "Invalid time"))
        self.assertEqual(create_contest("A", START, None, [], NOW), (False, "Invalid time"))

    def test_start_after_end(self):
        self.assertEqual(create_contest("A", END, START, [], NOW), (False, "Start must be before end"))

    def test_start_in_past(self):
        s = NOW - timedelta(hours=2)
        self.assertEqual(create_contest("A", s, s + timedelta(hours=2), [], NOW), (False, "Start is in the past"))

    def test_too_short(self):
        self.assertEqual(create_contest("A", START, START + timedelta(minutes=10), [], NOW), (False, "Too short"))

    def test_too_long(self):
        self.assertEqual(create_contest("A", START, START + timedelta(days=3), [], NOW), (False, "Too long"))

    def test_duplicate_name(self):
        ex = [existing("Spring Cup", START + timedelta(days=5), START + timedelta(days=5, hours=2))]
        self.assertEqual(create_contest("Spring Cup", START, END, ex, NOW), (False, "Duplicate name"))

    def test_duplicate_name_ignores_case_and_spaces(self):
        ex = [existing("spring cup", START + timedelta(days=5), START + timedelta(days=5, hours=2))]
        self.assertEqual(create_contest("  SPRING CUP ", START, END, ex, NOW), (False, "Duplicate name"))

    def test_overlap(self):
        ex = [existing("Other", START + timedelta(hours=1), END + timedelta(hours=1))]
        self.assertEqual(create_contest("A", START, END, ex, NOW), (False, "Overlaps another contest"))

    def test_no_overlap_different_day(self):
        ex = [existing("Other", START + timedelta(days=2), START + timedelta(days=2, hours=2))]
        self.assertTrue(create_contest("A", START, END, ex, NOW)[0])


if __name__ == "__main__":
    unittest.main()
