# White-box testing, technique: statement coverage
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


class TestStatementCoverage(unittest.TestCase):
    def test_all_error_returns(self):
        self.assertFalse(create_contest("", START, END, [], NOW)[0])
        self.assertFalse(create_contest("A", None, END, [], NOW)[0])
        self.assertFalse(create_contest("A", END, START, [], NOW)[0])
        self.assertFalse(create_contest("A", NOW - timedelta(hours=3), NOW - timedelta(hours=1), [], NOW)[0])
        self.assertFalse(create_contest("A", START, START + timedelta(minutes=5), [], NOW)[0])
        self.assertFalse(create_contest("A", START, START + timedelta(days=2), [], NOW)[0])

    def test_loop_returns(self):
        ex = [existing("A", START + timedelta(days=1), START + timedelta(days=1, hours=2))]
        self.assertEqual(create_contest("A", START, END, ex, NOW)[1], "Duplicate name")
        ex = [existing("B", START, END)]
        self.assertEqual(create_contest("A", START, END, ex, NOW)[1], "Overlaps another contest")

    def test_success_return(self):
        self.assertTrue(create_contest("A", START, END, [], NOW)[0])


if __name__ == "__main__":
    unittest.main()
