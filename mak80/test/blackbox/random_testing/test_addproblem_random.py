# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: add_problem() in addproblem.py
# Each test states its input and expected result; run to see the actual result.

import random
import unittest
from mak80.addproblem import add_problem

LIMITS = {"time_limit": (1, 10), "memory_mb": (16, 1024)}


def expected(c, p, now):
    if now >= c["start"]:
        return False
    if not (1 <= p["time_limit"] <= 10) or not (16 <= p["memory_mb"] <= 1024):
        return False
    if len(p["title"].strip()) == 0 or len(p["title"].strip()) > 100:
        return False
    if any(q["id"].lower() == p["id"].strip().lower() for q in c["problems"]):
        return False
    return len(c["problems"]) < 26


class TestRandom(unittest.TestCase):
    def test_random_against_reference(self):
        rng = random.Random(5)
        for _ in range(500):
            ids = rng.sample("abcdefghij", rng.randint(0, 5))
            c = {"start": 100, "problems": [{"id": i.upper(), "title": "t", "time_limit": 2, "memory_mb": 64} for i in ids]}
            p = {
                "id": rng.choice("abcdefghijkl"),
                "title": "x" * rng.randint(0, 120),
                "time_limit": rng.uniform(0, 12),
                "memory_mb": rng.uniform(0, 1200),
            }
            now = rng.randint(0, 200)
            ok, _ = add_problem(c, p, now)
            self.assertEqual(ok, expected(c, p, now))

    def test_success_never_changes_original(self):
        rng = random.Random(55)
        for _ in range(200):
            c = {"start": 100, "problems": []}
            p = {"id": rng.choice("abc"), "title": "t", "time_limit": rng.uniform(1, 10), "memory_mb": rng.uniform(16, 1024)}
            ok, result = add_problem(c, p, 10)
            self.assertTrue(ok)
            self.assertEqual(c["problems"], [])
            self.assertEqual(len(result["problems"]), 1)

    def test_failure_returns_message(self):
        rng = random.Random(555)
        for _ in range(200):
            p = {"id": "a", "title": "t", "time_limit": rng.uniform(11, 50), "memory_mb": 64}
            ok, msg = add_problem({"start": 100, "problems": []}, p, 10)
            self.assertFalse(ok)
            self.assertIsInstance(msg, str)

    def test_ids_always_uppercase(self):
        rng = random.Random(5555)
        for _ in range(200):
            letter = rng.choice("abcdefghij")
            ok, c = add_problem({"start": 100, "problems": []}, {"id": letter, "title": "t", "time_limit": 2, "memory_mb": 64}, 1)
            self.assertEqual(c["problems"][0]["id"], letter.upper())


if __name__ == "__main__":
    unittest.main()
