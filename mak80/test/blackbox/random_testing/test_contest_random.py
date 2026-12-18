# Black-box testing, technique: random testing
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


import random


def reference(name, start, end, ex, now):
    problems = []
    if not isinstance(name, str) or name.strip() == "":
        return (False, "Name is required")
    if start >= end:
        return (False, "Start must be before end")
    if start < now:
        return (False, "Start is in the past")
    mins = (end - start) / timedelta(minutes=1)
    if mins < 30:
        return (False, "Too short")
    if mins > 1440:
        return (False, "Too long")
    for c in ex:
        if c["name"].strip().lower() == name.strip().lower() or c["name"].lower() == name.strip().lower():
            return (False, "Duplicate name")
        if not (end <= c["start"] or c["end"] <= start):
            return (False, "Overlaps another contest")
    return (True, {"name": name.strip(), "start": start, "end": end})


class TestRandom(unittest.TestCase):
    def test_random_against_reference(self):
        rng = random.Random(1)
        names = ["Cup", "cup", " Cup ", "Final", "", "  ", "Open"]
        for _ in range(500):
            start = NOW + timedelta(minutes=rng.randint(-120, 3000))
            end = start + timedelta(minutes=rng.randint(-20, 2000))
            ex = []
            for _ in range(rng.randint(0, 3)):
                s = NOW + timedelta(minutes=rng.randint(0, 3000))
                ex.append(existing(rng.choice(names[:4] + ["Other"]).strip(), s, s + timedelta(minutes=rng.randint(30, 600))))
            name = rng.choice(names)
            self.assertEqual(create_contest(name, start, end, ex, NOW), reference(name, start, end, ex, NOW))

    def test_success_invariants(self):
        rng = random.Random(2)
        for _ in range(300):
            start = NOW + timedelta(minutes=rng.randint(0, 500))
            end = start + timedelta(minutes=rng.randint(30, 1440))
            ok, c = create_contest(" Cup%d " % rng.randint(0, 9), start, end, [], NOW)
            self.assertTrue(ok)
            self.assertEqual(c["name"], c["name"].strip())
            self.assertEqual((c["start"], c["end"]), (start, end))


if __name__ == "__main__":
    unittest.main()
