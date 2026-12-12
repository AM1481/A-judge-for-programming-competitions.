"""WHITE-BOX TESTING - Statement Coverage (Member D).

Technique: read the code and choose the SMALLEST set of tests that makes every
statement execute at least once. Each test's comment lists which statements
(by the B# decision labels in judge/scoring.py and judge/storage.py) it reaches.
Goal: 100% statement coverage, measured with coverage.py.
"""

import json
import os
import shutil
import tempfile
import unittest

from judge.scoring import (calculate_penalty, calculate_submission_score,
                           classify_problem_difficulty, is_visible_on_scoreboard,
                           rank_leaderboard)
from judge.storage import (StorageError, create_backup, empty_state, export_results_csv,
                           load_state, restore_backup, save_state)


class TestScoreStatements(unittest.TestCase):
    """calculate_submission_score: 7 raise/return statements -> 7 tests."""

    def test_s1_raise_unknown_verdict(self):          # B1 raise
        self.assertRaises(ValueError, calculate_submission_score, "?", 0, 1, 1)

    def test_s2_raise_total(self):                    # B2 raise
        self.assertRaises(ValueError, calculate_submission_score, "WA", 0, 0, 1)

    def test_s3_raise_passed(self):                   # B3 raise
        self.assertRaises(ValueError, calculate_submission_score, "WA", 5, 1, 1)

    def test_s4_raise_points(self):                   # B4 raise
        self.assertRaises(ValueError, calculate_submission_score, "WA", 0, 1, 0)

    def test_s5_return_ce(self):                      # B5 return 0.0
        self.assertEqual(calculate_submission_score("CE", 0, 1, 10), 0.0)

    def test_s6_raise_ac_partial(self):               # B7 raise
        self.assertRaises(ValueError, calculate_submission_score, "AC", 0, 1, 10)

    def test_s7_return_full_and_partial(self):        # B7 return max, final return
        self.assertEqual(calculate_submission_score("AC", 1, 1, 10), 10.0)
        self.assertEqual(calculate_submission_score("WA", 1, 2, 10), 5.0)


class TestPenaltyStatements(unittest.TestCase):
    def test_raises(self):                            # B1 raise, B2 raise, B5 raise
        self.assertRaises(ValueError, calculate_penalty, [], 0, 0)
        self.assertRaises(ValueError, calculate_penalty, [], 0, 10, -1)
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 11, 10)

    def test_wrong_then_ac_and_unsolved(self):        # wrong_attempts += 1, return penalty, return 0
        self.assertEqual(calculate_penalty(["WA", "AC"], 5, 10), 25)
        self.assertEqual(calculate_penalty(["CE"], 5, 10), 0)


class TestRankStatements(unittest.TestCase):
    def test_all_statements(self):                    # B1 return [], B3 raise, B4 raise, loop body
        self.assertEqual(rank_leaderboard([]), [])
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A"}])
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": -1, "penalty": 0}])
        ranked = rank_leaderboard([{"team": "A", "solved": 1, "penalty": 3}])
        self.assertEqual(ranked[0]["rank"], 1)


class TestVisibilityStatements(unittest.TestCase):
    def test_raises(self):                            # B1, B2, B3 raise
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 0, 0, "admin", False)
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 10, 11, "admin", False)
        self.assertRaises(ValueError, is_visible_on_scoreboard, 11, 10, 0, "admin", False)

    def test_returns(self):                           # B4, B5, B6, B7 True and final False
        self.assertTrue(is_visible_on_scoreboard(9, 10, 5, "admin", False))
        self.assertTrue(is_visible_on_scoreboard(9, 10, 5, "contestant", True))
        self.assertTrue(is_visible_on_scoreboard(9, 10, 0, "contestant", False))
        self.assertTrue(is_visible_on_scoreboard(1, 10, 5, "contestant", False))
        self.assertFalse(is_visible_on_scoreboard(9, 10, 5, "contestant", False))


class TestDifficultyStatements(unittest.TestCase):
    def test_raises(self):                            # B1..B4 raise
        for args in [(0, 0, 0, 0), (-1, 0, 0, 1), (2, 1, 0, 1), (1, 1, 2, 1)]:
            self.assertRaises(ValueError, classify_problem_difficulty, *args)

    def test_returns(self):                           # B5..B8 returns and final return
        self.assertEqual(classify_problem_difficulty(0, 0, 0, 4), "Unattempted")
        self.assertEqual(classify_problem_difficulty(4, 4, 4, 4), "Easy")
        self.assertEqual(classify_problem_difficulty(2, 4, 2, 4), "Medium")
        self.assertEqual(classify_problem_difficulty(1, 4, 1, 4), "Hard")
        self.assertEqual(classify_problem_difficulty(0, 4, 0, 4), "Unsolved")


class TestStorageStatements(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def p(self, *parts):
        return os.path.join(self.folder, *parts)

    def test_save_state(self):                        # B1, B2, B3 raise; B4 makedirs; write
        self.assertRaises(TypeError, save_state, [], self.p("a.json"))
        self.assertRaises(ValueError, save_state, {}, self.p("a.txt"))
        self.assertRaises(ValueError, save_state, {}, self.p("a.json"))
        self.assertGreater(save_state(empty_state(), self.p("new", "a.json")), 0)

    def test_load_state(self):                        # every return/raise and the repair line
        self.assertEqual(load_state(self.p("none.json")), empty_state())
        cases = {"e.json": "", "c.json": "{", "s.json": "[]", "v.json": '{"version": 0, "data": {}}',
                 "ok.json": json.dumps({"version": 1, "data": {"users": {}}})}
        for name, text in cases.items():
            with open(self.p(name), "w") as handle:
                handle.write(text)
        self.assertEqual(load_state(self.p("e.json")), empty_state())
        for name in ("c.json", "s.json", "v.json"):
            self.assertRaises(StorageError, load_state, self.p(name))
        self.assertEqual(load_state(self.p("ok.json")), empty_state())

    def test_export(self):                            # B1, B2, B4 raise; B5 makedirs; B6 header; rows
        row = {"rank": 1, "team": "A", "solved": 1, "penalty": 1, "points": 1}
        self.assertRaises(ValueError, export_results_csv, [], self.p("a.txt"))
        self.assertRaises(TypeError, export_results_csv, {}, self.p("a.csv"))
        self.assertRaises(ValueError, export_results_csv, [{}], self.p("a.csv"))
        self.assertEqual(export_results_csv([row], self.p("out", "a.csv")), 1)

    def test_backup_and_restore(self):                # B1..B3 raise; B4 makedirs; B5 rotation; restore
        data = self.p("d.json")
        save_state(empty_state(), data)
        self.assertRaises(StorageError, create_backup, self.p("x.json"), self.p("b"), 1, "1")
        self.assertRaises(ValueError, create_backup, data, self.p("b"), 0, "1")
        self.assertRaises(ValueError, create_backup, data, self.p("b"), 1, "x")
        create_backup(data, self.p("b"), 1, "1")
        latest = create_backup(data, self.p("b"), 1, "2")
        self.assertEqual(os.listdir(self.p("b")), ["judge_backup_2.json"])
        self.assertRaises(StorageError, restore_backup, self.p("x.json"), data)
        self.assertEqual(restore_backup(latest, data), data)


if __name__ == "__main__":
    unittest.main()