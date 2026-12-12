"""WHITE-BOX TESTING - Branch (decision) Coverage (Member D).

Technique: every decision B# in the code must be taken both ways (True and
False) at least once, including loop decisions (loop entered / loop skipped).
Test names give the decision and outcome, e.g. b3_true / b3_false.
Measured with ``coverage run --branch``.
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


class TestScoreBranches(unittest.TestCase):
    def test_b1_true(self):
        self.assertRaises(ValueError, calculate_submission_score, "BAD", 0, 1, 1)

    def test_b1_false_b2_true(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", 0, -1, 1)

    def test_b2_false_b3_true(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", -1, 1, 1)

    def test_b3_false_b4_true(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", 1, 1, -5)

    def test_b4_false_b5_true(self):
        self.assertEqual(calculate_submission_score("CE", 1, 1, 5), 0.0)

    def test_b5_false_b6_true_b7_true(self):
        self.assertRaises(ValueError, calculate_submission_score, "AC", 1, 2, 5)

    def test_b6_true_b7_false(self):
        self.assertEqual(calculate_submission_score("AC", 2, 2, 5), 5.0)

    def test_b6_false(self):
        self.assertEqual(calculate_submission_score("TLE", 1, 2, 5), 2.5)


class TestPenaltyBranches(unittest.TestCase):
    def test_b1_true(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 0, 0)

    def test_b1_false_b2_true(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 0, 5, -2)

    def test_b3_loop_not_entered(self):
        self.assertEqual(calculate_penalty([], 0, 5), 0)

    def test_b4_true_b5_true(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], -1, 5)

    def test_b4_true_b5_false(self):
        self.assertEqual(calculate_penalty(["AC"], 3, 5), 3)

    def test_b4_false_b6_true(self):
        self.assertEqual(calculate_penalty(["RE", "AC"], 3, 5), 23)

    def test_b4_false_b6_false_loop_exits(self):
        self.assertEqual(calculate_penalty(["CE"], 3, 5), 0)


class TestRankBranches(unittest.TestCase):
    def test_b1_true(self):
        self.assertEqual(rank_leaderboard([]), [])

    def test_b3_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"solved": 1, "penalty": 1}])

    def test_b3_false_b4_true(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": 0, "penalty": -1}])

    def test_b6_true_and_false(self):
        ranked = rank_leaderboard([{"team": "A", "solved": 1, "penalty": 5},
                                   {"team": "B", "solved": 1, "penalty": 5},   # B6 False (tie)
                                   {"team": "C", "solved": 0, "penalty": 0}])  # B6 True
        self.assertEqual([r["rank"] for r in ranked], [1, 1, 3])


class TestVisibilityBranches(unittest.TestCase):
    def test_b1_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, -1, 0, "judge", False)

    def test_b2_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 10, -1, "judge", False)

    def test_b3_true(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, -1, 10, 0, "judge", False)

    def test_b4_true(self):
        self.assertTrue(is_visible_on_scoreboard(9, 10, 5, "judge", False))

    def test_b4_false_b5_true(self):
        self.assertTrue(is_visible_on_scoreboard(9, 10, 5, "contestant", True))

    def test_b5_false_b6_true(self):
        self.assertTrue(is_visible_on_scoreboard(9, 10, 0, "contestant", False))

    def test_b6_false_b7_true(self):
        self.assertTrue(is_visible_on_scoreboard(4, 10, 5, "contestant", False))

    def test_b7_false(self):
        self.assertFalse(is_visible_on_scoreboard(5, 10, 5, "contestant", False))


class TestDifficultyBranches(unittest.TestCase):
    def test_b1_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, 0, 0, 0)

    def test_b2_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, 0, -1, 3)

    def test_b3_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 3, 2, 0, 3)

    def test_b4_true(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 2, 2, 4, 3)

    def test_b5_true(self):
        self.assertEqual(classify_problem_difficulty(0, 0, 0, 3), "Unattempted")

    def test_b6_true(self):
        self.assertEqual(classify_problem_difficulty(3, 3, 3, 3), "Easy")

    def test_b7_true(self):
        self.assertEqual(classify_problem_difficulty(2, 3, 2, 5), "Medium")

    def test_b8_true(self):
        self.assertEqual(classify_problem_difficulty(1, 3, 1, 5), "Hard")

    def test_b8_false(self):
        self.assertEqual(classify_problem_difficulty(0, 3, 0, 5), "Unsolved")


class TestStorageBranches(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def p(self, *parts):
        return os.path.join(self.folder, *parts)

    def write(self, name, text):
        with open(self.p(name), "w") as handle:
            handle.write(text)
        return self.p(name)

    # save_state
    def test_save_b1_true(self):
        self.assertRaises(TypeError, save_state, None, self.p("a.json"))

    def test_save_b2_true(self):
        self.assertRaises(ValueError, save_state, empty_state(), 42)

    def test_save_b3_true(self):
        self.assertRaises(ValueError, save_state, {"users": {}}, self.p("a.json"))

    def test_save_b4_true_and_false(self):
        save_state(empty_state(), self.p("sub", "a.json"))    # B4 True: folder created
        save_state(empty_state(), self.p("sub", "b.json"))    # B4 False: folder exists
        self.assertEqual(sorted(os.listdir(self.p("sub"))), ["a.json", "b.json"])

    def test_save_b4_false_no_directory_part(self):
        cwd = os.getcwd()
        os.chdir(self.folder)
        try:
            save_state(empty_state(), "plain.json")             # dirname == "" -> B4 False
        finally:
            os.chdir(cwd)
        self.assertTrue(os.path.exists(self.p("plain.json")))

    # load_state
    def test_load_b1_true(self):
        self.assertEqual(load_state(self.p("missing.json")), empty_state())

    def test_load_b2_true(self):
        self.assertEqual(load_state(self.write("e.json", "   ")), empty_state())

    def test_load_b3_true(self):
        self.assertRaises(StorageError, load_state, self.write("c.json", "[1,"))

    def test_load_b4_true_not_dict(self):
        self.assertRaises(StorageError, load_state, self.write("s.json", '"text"'))

    def test_load_b4_true_data_not_dict(self):
        self.assertRaises(StorageError, load_state, self.write("d.json", '{"version": 1, "data": []}'))

    def test_load_b5_true(self):
        self.assertRaises(StorageError, load_state, self.write("v.json", '{"version": 3, "data": {}}'))

    def test_load_b7_true_and_false(self):
        text = json.dumps({"version": 1, "data": {"users": {}, "teams": {}}})
        data = load_state(self.write("p.json", text))           # users: B7 False, others: B7 True
        self.assertEqual(data, empty_state())

    # export_results_csv
    def test_csv_b1_true(self):
        self.assertRaises(ValueError, export_results_csv, [], None)

    def test_csv_b2_true(self):
        self.assertRaises(TypeError, export_results_csv, (), self.p("r.csv"))

    def test_csv_b4_true(self):
        self.assertRaises(ValueError, export_results_csv, [{"team": "A"}], self.p("r.csv"))

    def test_csv_b5_true_b6_true(self):
        row = {"rank": 1, "team": "A", "solved": 0, "penalty": 0, "points": 0}
        self.assertEqual(export_results_csv([row], self.p("new", "r.csv")), 1)

    def test_csv_b5_false_b6_false_b3_skipped(self):
        self.assertEqual(export_results_csv([], self.p("r.csv"), include_header=False), 0)
        with open(self.p("r.csv")) as handle:
            self.assertEqual(handle.read(), "")

    # create_backup / restore_backup
    def test_backup_b1_true(self):
        self.assertRaises(StorageError, create_backup, self.p("none.json"), self.p("b"), 1, "1")

    def test_backup_b2_true(self):
        data = self.write("d.json", "{}")
        self.assertRaises(ValueError, create_backup, data, self.p("b"), "2", "1")

    def test_backup_b3_true(self):
        data = self.write("d.json", "{}")
        self.assertRaises(ValueError, create_backup, data, self.p("b"), 2, None)

    def test_backup_b4_true_b5_false_then_b4_false_b5_true(self):
        data = self.write("d.json", "{}")
        create_backup(data, self.p("b"), 1, "1")                 # B4 True, B5 False
        create_backup(data, self.p("b"), 1, "2")                 # B4 False, B5 True once
        self.assertEqual(os.listdir(self.p("b")), ["judge_backup_2.json"])

    def test_restore_b1_true(self):
        self.assertRaises(StorageError, restore_backup, self.p("none.json"), self.p("d.json"))

    def test_restore_b1_false(self):
        save_state(empty_state(), self.p("good.json"))
        self.assertEqual(restore_backup(self.p("good.json"), self.p("d.json")), self.p("d.json"))


if __name__ == "__main__":
    unittest.main()