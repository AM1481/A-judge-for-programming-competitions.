"""BLACK-BOX TESTING - Random (random-based) testing (Member D).

Technique: inputs are generated at random from the valid (and sometimes
invalid) input domain, and each result is checked with an ORACLE: a property
taken from the specification that must always hold, e.g. "a score is never
above max_points". The generator uses a fixed SEED so every run uses the same
inputs and any failure can be repeated.

Tool: Python unittest + the standard ``random`` module.
"""

import os
import random
import shutil
import tempfile
import unittest

from judge.scoring import (VALID_VERDICTS, calculate_penalty, calculate_submission_score,
                           classify_problem_difficulty, is_visible_on_scoreboard,
                           rank_leaderboard)
from judge.storage import (REQUIRED_KEYS, StorageError, create_backup, empty_state,
                           export_results_csv, load_state, restore_backup, save_state)

SEED = 7095
RUNS = 300


class TestScoringRandom(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(SEED)

    def test_score_properties(self):
        for _ in range(RUNS):
            total = self.rng.randint(1, 50)
            passed = self.rng.randint(0, total)
            points = self.rng.randint(1, 1000)
            verdict = self.rng.choice(VALID_VERDICTS)
            if verdict == "AC":
                passed = total
            score = calculate_submission_score(verdict, passed, total, points)
            # oracle: 0 <= score <= points; CE -> 0; AC -> full; others proportional
            self.assertTrue(0 <= score <= points)
            if verdict == "CE":
                self.assertEqual(score, 0.0)
            elif verdict == "AC":
                self.assertEqual(score, float(points))
            else:
                # rounded to 2 decimals, so it may differ by at most 0.005
                self.assertAlmostEqual(score, points * passed / total, delta=0.0051)

    def test_score_invalid_random(self):
        for _ in range(100):
            total = self.rng.randint(1, 20)
            with self.assertRaises(ValueError):
                calculate_submission_score("WA", total + self.rng.randint(1, 5), total, 100)
            with self.assertRaises(ValueError):
                calculate_submission_score(self.rng.choice(["ok", "", "ac"]), 0, total, 100)

    def test_penalty_properties(self):
        for _ in range(RUNS):
            duration = self.rng.randint(1, 600)
            verdicts = [self.rng.choice(VALID_VERDICTS) for _ in range(self.rng.randint(0, 8))]
            minute = self.rng.randint(0, duration)
            per_wrong = self.rng.randint(0, 30)
            result = calculate_penalty(verdicts, minute, duration, per_wrong)
            # oracle: unsolved -> 0, solved -> minute + per_wrong * non-CE attempts before AC
            if "AC" not in verdicts:
                self.assertEqual(result, 0)
            else:
                before = verdicts[:verdicts.index("AC")]
                wrong = len([v for v in before if v != "CE"])
                self.assertEqual(result, minute + per_wrong * wrong)

    def test_penalty_invalid_random(self):
        for _ in range(100):
            duration = self.rng.randint(1, 600)
            with self.assertRaises(ValueError):
                calculate_penalty(["AC"], duration + self.rng.randint(1, 50), duration)
            with self.assertRaises(ValueError):
                calculate_penalty(["AC"], 0, -self.rng.randint(0, 50))
            with self.assertRaises(ValueError):
                calculate_penalty(["AC"], 0, duration, -self.rng.randint(1, 9))

    def test_ranking_properties(self):
        for _ in range(RUNS):
            entries = [{"team": "T%02d" % i, "solved": self.rng.randint(0, 5),
                        "penalty": self.rng.randint(0, 50)}
                       for i in range(self.rng.randint(0, 12))]
            ranked = rank_leaderboard(entries)
            # oracle 1: same teams, same length
            self.assertEqual(sorted(r["team"] for r in ranked), sorted(e["team"] for e in entries))
            for i in range(1, len(ranked)):
                prev, cur = ranked[i - 1], ranked[i]
                # oracle 2: order is solved desc, then penalty asc
                self.assertTrue((prev["solved"], -prev["penalty"]) >= (cur["solved"], -cur["penalty"]))
                # oracle 3: equal score -> equal rank, otherwise rank = position
                if (prev["solved"], prev["penalty"]) == (cur["solved"], cur["penalty"]):
                    self.assertEqual(prev["rank"], cur["rank"])
                else:
                    self.assertEqual(cur["rank"], i + 1)
            if ranked:
                self.assertEqual(ranked[0]["rank"], 1)

    def test_ranking_invalid_random(self):
        for _ in range(50):
            with self.assertRaises(ValueError):
                rank_leaderboard([{"team": "A", "solved": -self.rng.randint(1, 9), "penalty": 0}])
            with self.assertRaises(ValueError):
                rank_leaderboard([{"team": "A", "penalty": 0}])

    def test_visibility_properties(self):
        for _ in range(RUNS):
            duration = self.rng.randint(1, 600)
            freeze = self.rng.randint(0, duration)
            minute = self.rng.randint(0, duration)
            role = self.rng.choice(["admin", "judge", "contestant"])
            published = self.rng.choice([True, False])
            result = is_visible_on_scoreboard(minute, duration, freeze, role, published)
            # oracle: hidden only for a contestant, unpublished, freeze>0, inside freeze
            hidden = (role == "contestant" and not published and freeze > 0
                      and minute >= duration - freeze)
            self.assertEqual(result, not hidden)

    def test_visibility_invalid_random(self):
        for _ in range(100):
            duration = self.rng.randint(1, 600)
            with self.assertRaises(ValueError):
                is_visible_on_scoreboard(duration + self.rng.randint(1, 9), duration, 0, "admin", False)
            with self.assertRaises(ValueError):
                is_visible_on_scoreboard(0, duration, duration + self.rng.randint(1, 9), "admin", False)
            with self.assertRaises(ValueError):
                is_visible_on_scoreboard(0, -self.rng.randint(0, 9), 0, "admin", False)

    def test_difficulty_properties(self):
        for _ in range(RUNS):
            teams = self.rng.randint(1, 40)
            solved = self.rng.randint(0, teams)
            accepted = solved + self.rng.randint(0, 10)
            attempts = accepted + self.rng.randint(0, 20)
            label = classify_problem_difficulty(accepted, attempts, solved, teams)
            ratio = solved / teams
            # oracle: label follows the thresholds in story D9
            if attempts == 0:
                self.assertEqual(label, "Unattempted")
            elif ratio >= 0.75:
                self.assertEqual(label, "Easy")
            elif ratio >= 0.40:
                self.assertEqual(label, "Medium")
            elif solved > 0:
                self.assertEqual(label, "Hard")
            else:
                self.assertEqual(label, "Unsolved")

    def test_difficulty_invalid_random(self):
        for _ in range(100):
            teams = self.rng.randint(1, 40)
            with self.assertRaises(ValueError):
                classify_problem_difficulty(5, 4, 0, teams)
            with self.assertRaises(ValueError):
                classify_problem_difficulty(0, 0, 0, -self.rng.randint(0, 5))
            with self.assertRaises(ValueError):
                classify_problem_difficulty(teams + 1, teams + 1, teams + 1, teams)
            with self.assertRaises(ValueError):
                classify_problem_difficulty(-1, 0, 0, teams)


class TestStorageRandom(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(SEED)
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def random_state(self):
        state = empty_state()
        for key in REQUIRED_KEYS:
            for i in range(self.rng.randint(0, 4)):
                state[key]["%s%d" % (key[0], i)] = {"n": self.rng.randint(0, 999),
                                                   "flag": self.rng.choice([True, False]),
                                                   "text": self.rng.choice(["a", "é", "x y", ""])}
        return state

    def test_save_load_round_trip(self):
        for run in range(60):
            state = self.random_state()
            path = os.path.join(self.folder, "sub%d" % (run % 3), "d.json")
            save_state(state, path)
            # oracle: what is loaded equals what was saved
            self.assertEqual(load_state(path), state)

    def test_load_random_garbage(self):
        for run in range(60):
            path = os.path.join(self.folder, "g%d.json" % run)
            garbage = "".join(self.rng.choice("{}[]:,abc") for _ in range(self.rng.randint(1, 15)))
            with open(path, "w") as handle:
                handle.write(garbage)
            # oracle: garbage is always rejected with StorageError, never accepted silently
            with self.assertRaises(StorageError):
                load_state(path)

    def test_load_random_missing_sections(self):
        for run in range(30):
            keep = [k for k in REQUIRED_KEYS if self.rng.random() < 0.5]
            path = os.path.join(self.folder, "m%d.json" % run)
            with open(path, "w") as handle:
                handle.write('{"version": 1, "data": {%s}}' % ", ".join('"%s": {}' % k for k in keep))
            self.assertEqual(sorted(load_state(path)), sorted(REQUIRED_KEYS))

    def test_save_random_invalid(self):
        for run in range(30):
            with self.assertRaises((TypeError, ValueError)):
                choice = self.rng.randint(0, 2)
                if choice == 0:
                    save_state(self.rng.choice([[], "x", 5]), os.path.join(self.folder, "a.json"))
                elif choice == 1:
                    save_state(empty_state(), os.path.join(self.folder, "a" + self.rng.choice([".txt", ".js", ""])))
                else:
                    save_state({"users": {}}, os.path.join(self.folder, "a.json"))

    def test_csv_row_count_random(self):
        for run in range(60):
            rows = [{"rank": i + 1, "team": "T%d" % i, "solved": self.rng.randint(0, 5),
                     "penalty": self.rng.randint(0, 900), "points": self.rng.randint(0, 500)}
                    for i in range(self.rng.randint(0, 10))]
            header = self.rng.choice([True, False])
            path = os.path.join(self.folder, "out%d" % (run % 2), "r%d.csv" % run)
            self.assertEqual(export_results_csv(rows, path, header), len(rows))
            with open(path) as handle:
                self.assertEqual(len(handle.read().splitlines()), len(rows) + (1 if header else 0))

    def test_csv_invalid_random(self):
        for _ in range(20):
            with self.assertRaises(ValueError):
                export_results_csv([{"rank": 1}], os.path.join(self.folder, "x.csv"))
            with self.assertRaises(TypeError):
                export_results_csv(self.rng.choice(["rows", 3, None]), os.path.join(self.folder, "x.csv"))
            with self.assertRaises(ValueError):
                export_results_csv([], os.path.join(self.folder, "x.txt"))

    def test_backup_never_exceeds_max(self):
        data = os.path.join(self.folder, "data.json")
        save_state(self.random_state(), data)
        for run in range(20):
            folder = os.path.join(self.folder, "b%d" % run)
            maximum = self.rng.randint(1, 5)
            count = self.rng.randint(1, 9)
            for stamp in range(count):
                latest = create_backup(data, folder, maximum, "%03d" % stamp)
            # oracle: never more than max backups, and the newest one is always kept
            self.assertEqual(len(os.listdir(folder)), min(count, maximum))
            self.assertTrue(os.path.exists(latest))
            self.assertEqual(restore_backup(latest, data), data)

    def test_backup_invalid_random(self):
        data = os.path.join(self.folder, "data.json")
        save_state(empty_state(), data)
        for _ in range(20):
            with self.assertRaises(ValueError):
                create_backup(data, self.folder, -self.rng.randint(0, 5), "1")
            with self.assertRaises(ValueError):
                create_backup(data, self.folder, 2, self.rng.choice(["a", "1-2", "x_y"]))
            with self.assertRaises(StorageError):
                create_backup(os.path.join(self.folder, "no%d.json" % self.rng.randint(0, 99)),
                              self.folder, 2, "1")
            with self.assertRaises(StorageError):
                restore_backup(os.path.join(self.folder, "missing.json"), data)


if __name__ == "__main__":
    unittest.main()