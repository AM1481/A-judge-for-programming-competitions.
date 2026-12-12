"""WHITE-BOX TESTING - Condition Coverage / MC/DC (Member D).

Technique: Modified Condition/Decision Coverage. Every COMPOUND decision
(one with ``and`` / ``or``) is listed with its atomic conditions c1, c2, ...
For each condition we include a pair of tests where ONLY that condition
changes and the decision outcome changes with it, showing that the condition
independently affects the decision. Python short-circuits, so "-" marks a
condition that is not evaluated.

For an OR of n conditions the MC/DC set is: all False, plus each single one True.
For an AND of 2 conditions the set is: (T,T), (F,-), (T,F).
"""

import os
import shutil
import tempfile
import unittest

from judge.scoring import (calculate_penalty, calculate_submission_score,
                           classify_problem_difficulty, is_visible_on_scoreboard,
                           rank_leaderboard)
from judge.storage import (StorageError, create_backup, empty_state, export_results_csv,
                           load_state, restore_backup, save_state)


class TestScoreMCDC(unittest.TestCase):
    """B3: c1 = passed < 0  OR  c2 = passed > total."""

    def test_c1_F_c2_F_decision_F(self):
        self.assertEqual(calculate_submission_score("WA", 1, 2, 10), 5.0)

    def test_c1_T_decision_T(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", -1, 2, 10)

    def test_c1_F_c2_T_decision_T(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", 3, 2, 10)

    def test_simple_decisions_both_ways(self):
        # B1, B2, B4, B5, B6, B7 are single conditions: True and False each
        self.assertRaises(ValueError, calculate_submission_score, "??", 1, 2, 10)
        self.assertRaises(ValueError, calculate_submission_score, "WA", 1, 0, 10)
        self.assertRaises(ValueError, calculate_submission_score, "WA", 1, 2, 0)
        self.assertEqual(calculate_submission_score("CE", 1, 2, 10), 0.0)
        self.assertRaises(ValueError, calculate_submission_score, "AC", 1, 2, 10)
        self.assertEqual(calculate_submission_score("AC", 2, 2, 10), 10.0)


class TestPenaltyMCDC(unittest.TestCase):
    """B5: c1 = solve_minute < 0  OR  c2 = solve_minute > duration."""

    def test_c1_F_c2_F_decision_F(self):
        self.assertEqual(calculate_penalty(["AC"], 10, 60), 10)

    def test_c1_T_decision_T(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], -1, 60)

    def test_c1_F_c2_T_decision_T(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 61, 60)

    def test_single_conditions(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 1, 0)        # B1 T
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 1, 60, -1)   # B2 T
        self.assertEqual(calculate_penalty(["WA", "CE", "AC"], 1, 60), 21)    # B4 F/T, B6 T/F


class TestRankMCDC(unittest.TestCase):
    """B3: c1 = 'team' missing OR c2 = 'solved' missing OR c3 = 'penalty' missing.
    B4: c1 = solved < 0 OR c2 = penalty < 0."""

    def test_b3_all_false(self):
        self.assertEqual(rank_leaderboard([{"team": "A", "solved": 0, "penalty": 0}])[0]["rank"], 1)

    def test_b3_c1_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"solved": 0, "penalty": 0}])

    def test_b3_c2_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "penalty": 0}])

    def test_b3_c3_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": 0}])

    def test_b4_c1_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": -1, "penalty": 0}])

    def test_b4_c1_false_c2_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": 0, "penalty": -1}])

    def test_b1_and_b6(self):
        self.assertEqual(rank_leaderboard([]), [])
        ranks = [r["rank"] for r in rank_leaderboard([{"team": "A", "solved": 1, "penalty": 1},
                                                       {"team": "B", "solved": 1, "penalty": 1},
                                                       {"team": "C", "solved": 1, "penalty": 2}])]
        self.assertEqual(ranks, [1, 1, 3])


class TestVisibilityMCDC(unittest.TestCase):
    """B2: c1 = freeze < 0 OR c2 = freeze > duration.
    B3: c1 = minute < 0 OR c2 = minute > duration."""

    def test_b2_all_false(self):
        self.assertTrue(is_visible_on_scoreboard(0, 10, 10, "admin", False))

    def test_b2_c1_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 10, -1, "admin", False)

    def test_b2_c2_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 10, 11, "admin", False)

    def test_b3_all_false(self):
        self.assertTrue(is_visible_on_scoreboard(10, 10, 0, "contestant", False))

    def test_b3_c1_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, -1, 10, 0, "admin", False)

    def test_b3_c2_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 11, 10, 0, "admin", False)

    def test_single_conditions(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 0, 0, "admin", False)   # B1
        self.assertTrue(is_visible_on_scoreboard(9, 10, 5, "admin", False))                # B4 T
        self.assertTrue(is_visible_on_scoreboard(9, 10, 5, "contestant", True))            # B5 T
        self.assertTrue(is_visible_on_scoreboard(9, 10, 0, "contestant", False))           # B6 T
        self.assertTrue(is_visible_on_scoreboard(4, 10, 5, "contestant", False))           # B7 T
        self.assertFalse(is_visible_on_scoreboard(5, 10, 5, "contestant", False))          # B7 F


class TestDifficultyMCDC(unittest.TestCase):
    """B2: c1 = accepted<0 OR c2 = attempts<0 OR c3 = solved<0.
    B4: c1 = solved > teams OR c2 = solved > accepted."""

    def test_b2_all_false(self):
        self.assertEqual(classify_problem_difficulty(0, 0, 0, 1), "Unattempted")

    def test_b2_c1_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, -1, 0, 0, 1)

    def test_b2_c2_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, -1, 0, 1)

    def test_b2_c3_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, 0, -1, 1)

    def test_b4_all_false(self):
        self.assertEqual(classify_problem_difficulty(1, 1, 1, 1), "Easy")

    def test_b4_c1_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 3, 3, 2, 1)

    def test_b4_c1_false_c2_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 1, 3, 2, 5)

    def test_single_conditions(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, 0, 0, 0)   # B1
        self.assertRaises(ValueError, classify_problem_difficulty, 2, 1, 0, 1)   # B3
        self.assertEqual(classify_problem_difficulty(2, 4, 2, 5), "Medium")      # B6 F, B7 T
        self.assertEqual(classify_problem_difficulty(1, 4, 1, 5), "Hard")        # B7 F, B8 T
        self.assertEqual(classify_problem_difficulty(0, 4, 0, 5), "Unsolved")    # B8 F


class TestStorageMCDC(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def p(self, *parts):
        return os.path.join(self.folder, *parts)

    # save_state B2: c1 = not isinstance(path, str) OR c2 = not path.endswith(".json")
    def test_save_b2_c1_true(self):
        self.assertRaises(ValueError, save_state, empty_state(), None)

    def test_save_b2_c1_false_c2_true(self):
        self.assertRaises(ValueError, save_state, empty_state(), self.p("a.csv"))

    def test_save_b2_all_false(self):
        self.assertGreater(save_state(empty_state(), self.p("a.json")), 0)

    # save_state B4: c1 = directory (non-empty) AND c2 = not isdir(directory)
    def test_save_b4_c1_true_c2_true(self):
        save_state(empty_state(), self.p("new", "a.json"))
        self.assertTrue(os.path.isdir(self.p("new")))

    def test_save_b4_c1_true_c2_false(self):
        save_state(empty_state(), self.p("b.json"))
        self.assertTrue(os.path.exists(self.p("b.json")))

    def test_save_b4_c1_false(self):
        cwd = os.getcwd()
        os.chdir(self.folder)
        try:
            save_state(empty_state(), "c.json")
        finally:
            os.chdir(cwd)
        self.assertTrue(os.path.exists(self.p("c.json")))

    def test_save_single_conditions(self):
        self.assertRaises(TypeError, save_state, "x", self.p("a.json"))     # B1
        self.assertRaises(ValueError, save_state, {}, self.p("a.json"))     # B3

    # load_state B4: c1 = payload not dict OR c2 = payload["data"] not dict
    def _write(self, name, text):
        with open(self.p(name), "w") as handle:
            handle.write(text)
        return self.p(name)

    def test_load_b4_c1_true(self):
        self.assertRaises(StorageError, load_state, self._write("a.json", "[]"))

    def test_load_b4_c1_false_c2_true(self):
        self.assertRaises(StorageError, load_state, self._write("b.json", '{"data": 5}'))

    def test_load_b4_all_false(self):
        self.assertEqual(load_state(self._write("c.json", '{"version": 1, "data": {}}')), empty_state())

    def test_load_single_conditions(self):
        self.assertEqual(load_state(self.p("none.json")), empty_state())                     # B1
        self.assertEqual(load_state(self._write("e.json", "")), empty_state())               # B2
        self.assertRaises(StorageError, load_state, self._write("x.json", "{"))              # B3
        self.assertRaises(StorageError, load_state, self._write("v.json", '{"data": {}}'))   # B5

    # export_results_csv B1 (same shape as save B2) and B5 (same as save B4)
    def test_csv_b1_c1_true(self):
        self.assertRaises(ValueError, export_results_csv, [], 7)

    def test_csv_b1_c1_false_c2_true(self):
        self.assertRaises(ValueError, export_results_csv, [], self.p("r.json"))

    def test_csv_b1_false_b5_c1_true_c2_true(self):
        self.assertEqual(export_results_csv([], self.p("o", "r.csv")), 0)

    def test_csv_b5_c1_true_c2_false(self):
        self.assertEqual(export_results_csv([], self.p("r.csv"), False), 0)

    def test_csv_b5_c1_false(self):
        cwd = os.getcwd()
        os.chdir(self.folder)
        try:
            self.assertEqual(export_results_csv([], "r2.csv"), 0)
        finally:
            os.chdir(cwd)

    def test_csv_single_conditions(self):
        self.assertRaises(TypeError, export_results_csv, None, self.p("r.csv"))      # B2
        self.assertRaises(ValueError, export_results_csv, [{}], self.p("r.csv"))     # B4

    # create_backup B2: c1 = not int OR c2 = max < 1 ; B3: c1 = not timestamp OR c2 = not digits
    def test_backup_conditions(self):
        data = self.p("d.json")
        save_state(empty_state(), data)
        folder = self.p("b")
        self.assertRaises(ValueError, create_backup, data, folder, 1.5, "1")    # B2 c1 T
        self.assertRaises(ValueError, create_backup, data, folder, 0, "1")      # B2 c1 F c2 T
        self.assertRaises(ValueError, create_backup, data, folder, 1, "")       # B3 c1 T
        self.assertRaises(ValueError, create_backup, data, folder, 1, "a1")     # B3 c1 F c2 T
        create_backup(data, folder, 1, "1_1")                                   # B2 F, B3 F, B4 T
        create_backup(data, folder, 1, "2_2")                                   # B4 F, B5 T
        self.assertEqual(os.listdir(folder), ["judge_backup_2_2.json"])
        self.assertRaises(StorageError, create_backup, self.p("no.json"), folder, 1, "1")   # B1
        self.assertRaises(StorageError, restore_backup, self.p("no.json"), data)
        self.assertEqual(restore_backup(os.path.join(folder, "judge_backup_2_2.json"), data), data)


if __name__ == "__main__":
    unittest.main()