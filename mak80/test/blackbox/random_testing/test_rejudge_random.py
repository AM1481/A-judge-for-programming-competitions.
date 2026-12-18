# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: calculate_score and rejudge_submission in rejudge.py
# Each test states its input and expected result; run to see the actual result.

import random
import unittest
from mak80.rejudge import calculate_score, rejudge_submission, VERDICTS, PENALTY_PER_WRONG


def sub(sid, team, problem, minute, verdict):
    return {"id": sid, "team": team, "problem": problem, "minute": minute, "verdict": verdict}


def reference(subs):
    solved = 0
    penalty = 0
    for problem in {s["problem"] for s in subs}:
        wrong = 0
        for s in sorted((x for x in subs if x["problem"] == problem), key=lambda x: x["minute"]):
            if s["verdict"] == "Accepted":
                solved += 1
                penalty += s["minute"] + 20 * wrong
                break
            if s["verdict"] != "Compile Error":
                wrong += 1
    return {"solved": solved, "penalty": penalty}


def random_submissions(rng):
    n = rng.randint(1, 15)
    minutes = rng.sample(range(0, 300), n)
    return [sub(i, rng.choice(["red", "blue", "green"]), rng.choice("ABCD"), minutes[i], rng.choice(VERDICTS)) for i in range(n)]


class TestRandom(unittest.TestCase):
    def test_score_matches_reference(self):
        rng = random.Random(61)
        for _ in range(300):
            subs = random_submissions(rng)
            self.assertEqual(calculate_score(subs), reference(subs))

    def test_rejudge_changes_only_the_target(self):
        rng = random.Random(62)
        for _ in range(200):
            subs = random_submissions(rng)
            target = rng.choice(subs)
            verdict = rng.choice([v for v in VERDICTS if v != target["verdict"]])
            ok, r = rejudge_submission(subs, target["id"], verdict)
            self.assertTrue(ok)
            for old, new in zip(subs, r["submissions"]):
                if old["id"] == target["id"]:
                    self.assertEqual(new["verdict"], verdict)
                else:
                    self.assertEqual(new, old)

    def test_before_and_after_match_reference_for_the_team(self):
        rng = random.Random(63)
        for _ in range(200):
            subs = random_submissions(rng)
            target = rng.choice(subs)
            verdict = rng.choice([v for v in VERDICTS if v != target["verdict"]])
            ok, r = rejudge_submission(subs, target["id"], verdict)
            team = [s for s in subs if s["team"] == target["team"]]
            new_team = [s for s in r["submissions"] if s["team"] == target["team"]]
            self.assertEqual(r["before"], reference(team))
            self.assertEqual(r["after"], reference(new_team))

    def test_original_never_changed(self):
        rng = random.Random(64)
        for _ in range(100):
            subs = random_submissions(rng)
            copy = [dict(s) for s in subs]
            target = rng.choice(subs)
            rejudge_submission(subs, target["id"], rng.choice(VERDICTS))
            self.assertEqual(subs, copy)

    def test_same_verdict_always_unchanged(self):
        rng = random.Random(65)
        for _ in range(100):
            subs = random_submissions(rng)
            target = rng.choice(subs)
            self.assertEqual(rejudge_submission(subs, target["id"], target["verdict"]), (False, "Verdict unchanged"))

    def test_score_never_negative_and_solved_bounded(self):
        rng = random.Random(66)
        for _ in range(200):
            subs = random_submissions(rng)
            score = calculate_score(subs)
            self.assertGreaterEqual(score["penalty"], 0)
            self.assertLessEqual(score["solved"], len({s["problem"] for s in subs}))

    def test_unknown_id_always_not_found(self):
        rng = random.Random(67)
        for _ in range(100):
            subs = random_submissions(rng)
            self.assertEqual(rejudge_submission(subs, 1000, "Accepted"), (False, "Submission not found"))


if __name__ == "__main__":
    unittest.main()
