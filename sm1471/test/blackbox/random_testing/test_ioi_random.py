# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: score_submission and calculate_ioi_scores in ioi_scoring.py
# Each test states its input and expected result; run to see the actual result.

import random
import unittest
from sm1471.ioi_scoring import score_submission, calculate_ioi_scores

TEAMS = ["red", "blue", "green", "gold", "silver"]
PROBLEMS = {"A": 100, "B": 50, "C": 30, "D": 20}


def random_submissions(rng):
    out = []
    for _ in range(rng.randint(0, 25)):
        problem = rng.choice(list(PROBLEMS))
        out.append({
            "team": rng.choice(TEAMS),
            "problem": problem,
            "points": rng.randint(0, PROBLEMS[problem]),
        })
    return out


def reference(subs):
    best = {}
    for s in subs:
        d = best.setdefault(s["team"], {})
        d[s["problem"]] = max(d.get(s["problem"], 0), s["points"])
    rows = [{"team": t, "total": round(sum(d.values()), 2), "per_problem": d} for t, d in best.items()]
    return sorted(rows, key=lambda r: (-r["total"], r["team"]))


class TestRandom(unittest.TestCase):
    def check_seed(self, seed):
        rng = random.Random(seed)
        for _ in range(60):
            subs = random_submissions(rng)
            self.assertEqual(calculate_ioi_scores(PROBLEMS, subs), (True, reference(subs)))

    def test_seed_1(self):
        self.check_seed(1)

    def test_seed_2(self):
        self.check_seed(2)

    def test_seed_3(self):
        self.check_seed(3)

    def test_seed_4(self):
        self.check_seed(4)

    def test_seed_5(self):
        self.check_seed(5)

    def test_seed_42(self):
        self.check_seed(42)

    def test_seed_100(self):
        self.check_seed(100)

    def test_seed_2026(self):
        self.check_seed(2026)

    def test_totals_never_exceed_sum_of_maximums(self):
        rng = random.Random(7)
        for _ in range(80):
            ok, rows = calculate_ioi_scores(PROBLEMS, random_submissions(rng))
            for row in rows:
                self.assertLessEqual(row["total"], sum(PROBLEMS.values()))

    def test_results_sorted_by_total_descending(self):
        rng = random.Random(8)
        for _ in range(80):
            ok, rows = calculate_ioi_scores(PROBLEMS, random_submissions(rng))
            totals = [r["total"] for r in rows]
            self.assertEqual(totals, sorted(totals, reverse=True))

    def test_every_submitting_team_listed_once(self):
        rng = random.Random(9)
        for _ in range(80):
            subs = random_submissions(rng)
            ok, rows = calculate_ioi_scores(PROBLEMS, subs)
            self.assertEqual(sorted(r["team"] for r in rows), sorted({s["team"] for s in subs}))

    def test_order_of_submissions_does_not_change_result(self):
        rng = random.Random(10)
        for _ in range(60):
            subs = random_submissions(rng)
            shuffled = subs[:]
            rng.shuffle(shuffled)
            self.assertEqual(calculate_ioi_scores(PROBLEMS, subs), calculate_ioi_scores(PROBLEMS, shuffled))

    def test_random_partial_scores_match_formula(self):
        rng = random.Random(11)
        for _ in range(200):
            total = rng.randint(1, 50)
            passed = rng.randint(0, total)
            maximum = rng.randint(1, 200)
            self.assertEqual(score_submission(passed, total, maximum), (True, round(maximum * passed / total, 2)))

    def test_random_partial_scores_stay_in_range(self):
        rng = random.Random(12)
        for _ in range(200):
            total = rng.randint(1, 50)
            passed = rng.randint(0, total)
            maximum = rng.randint(1, 200)
            ok, value = score_submission(passed, total, maximum)
            self.assertTrue(0 <= value <= maximum)

    def test_random_passed_above_total_rejected(self):
        rng = random.Random(13)
        for _ in range(50):
            total = rng.randint(1, 50)
            self.assertEqual(score_submission(total + rng.randint(1, 20), total, 10), (False, "Invalid passed"))

    def test_random_points_above_maximum_rejected(self):
        rng = random.Random(14)
        for _ in range(50):
            sub = {"team": "red", "problem": "B", "points": 50 + rng.randint(1, 30)}
            self.assertEqual(calculate_ioi_scores(PROBLEMS, [sub]), (False, "Invalid points"))


if __name__ == "__main__":
    unittest.main()
