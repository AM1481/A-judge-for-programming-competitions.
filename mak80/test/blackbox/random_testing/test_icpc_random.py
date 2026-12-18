# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: calculate_team_score and rank_teams
# Each test states its input and expected result; run to see the actual result.

import random
import unittest
from mak80.icpc import calculate_team_score, PENALTY_PER_WRONG

VERDICTS = ["Accepted", "Wrong Answer", "Runtime Error", "Time Limit Exceeded", "Compile Error"]


def reference(subs):
    solved = 0
    penalty = 0
    for p in {s["problem"] for s in subs}:
        wrong = 0
        for s in sorted((x for x in subs if x["problem"] == p), key=lambda x: x["minute"]):
            if s["verdict"] == "Accepted":
                solved += 1
                penalty += s["minute"] + PENALTY_PER_WRONG * wrong
                break
            if s["verdict"] != "Compile Error":
                wrong += 1
    return solved, penalty


class TestRandom(unittest.TestCase):
    def test_random_against_reference(self):
        rng = random.Random(4)
        for _ in range(300):
            n = rng.randint(0, 15)
            minutes = rng.sample(range(0, 300), n)
            subs = [
                {"problem": rng.choice("ABCDE"), "minute": m, "verdict": rng.choice(VERDICTS)}
                for m in minutes
            ]
            ok, r = calculate_team_score(subs)
            self.assertTrue(ok)
            self.assertEqual((r["solved"], r["penalty"]), reference(subs))

    def test_invariants(self):
        rng = random.Random(44)
        for _ in range(300):
            subs = [
                {"problem": rng.choice("ABC"), "minute": rng.uniform(0, 300), "verdict": rng.choice(VERDICTS)}
                for _ in range(rng.randint(0, 12))
            ]
            ok, r = calculate_team_score(subs)
            self.assertTrue(ok)
            self.assertLessEqual(r["solved"], len({s["problem"] for s in subs}))
            self.assertGreaterEqual(r["penalty"], 0)
            if r["solved"] == 0:
                self.assertEqual(r["penalty"], 0)


if __name__ == "__main__":
    unittest.main()
