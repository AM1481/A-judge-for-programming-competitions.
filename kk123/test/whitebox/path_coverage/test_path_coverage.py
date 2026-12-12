"""WHITE-BOX TESTING - Path Coverage (Member D).

Technique: draw each function's control-flow graph and list every
independent path from entry to exit. Loops are bounded to 0, 1 and 2
iterations (the usual "boundary-interior" rule) so the number of paths is
finite. Each test is one path, written as the sequence of decisions taken.

    calculate_submission_score   8 paths
    calculate_penalty            loop bounded -> 9 paths
    rank_leaderboard             loop bounded -> 7 paths
    is_visible_on_scoreboard     8 paths
    classify_problem_difficulty  9 paths
    save_state 5, load_state 7, export_results_csv 7, create_backup 6, restore_backup 3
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


class TestScorePaths(unittest.TestCase):
    def test_p1_B1T(self):
        self.assertRaises(ValueError, calculate_submission_score, "X", 0, 1, 1)

    def test_p2_B1F_B2T(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", 0, 0, 1)

    def test_p3_B1F_B2F_B3T(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", 2, 1, 1)

    def test_p4_B3F_B4T(self):
        self.assertRaises(ValueError, calculate_submission_score, "WA", 1, 1, 0)

    def test_p5_B4F_B5T(self):
        self.assertEqual(calculate_submission_score("CE", 0, 1, 50), 0.0)

    def test_p6_B5F_B6T_B7T(self):
        self.assertRaises(ValueError, calculate_submission_score, "AC", 0, 1, 50)

    def test_p7_B6T_B7F(self):
        self.assertEqual(calculate_submission_score("AC", 1, 1, 50), 50.0)

    def test_p8_B6F(self):
        self.assertEqual(calculate_submission_score("RE", 1, 4, 50), 12.5)


class TestPenaltyPaths(unittest.TestCase):
    def test_p1_B1T(self):
        self.assertRaises(ValueError, calculate_penalty, [], 0, 0)

    def test_p2_B1F_B2T(self):
        self.assertRaises(ValueError, calculate_penalty, [], 0, 9, -1)

    def test_p3_loop_0_iterations(self):
        self.assertEqual(calculate_penalty([], 5, 9), 0)

    def test_p4_loop_1_AC_B5T(self):
        self.assertRaises(ValueError, calculate_penalty, ["AC"], 10, 9)

    def test_p5_loop_1_AC_B5F(self):
        self.assertEqual(calculate_penalty(["AC"], 5, 9), 5)

    def test_p6_loop_1_CE_exit(self):
        self.assertEqual(calculate_penalty(["CE"], 5, 9), 0)

    def test_p7_loop_1_WA_exit(self):
        self.assertEqual(calculate_penalty(["WA"], 5, 9), 0)

    def test_p8_loop_2_WA_then_AC(self):
        self.assertEqual(calculate_penalty(["WA", "AC"], 5, 9), 25)

    def test_p9_loop_2_CE_then_AC(self):
        self.assertEqual(calculate_penalty(["CE", "AC"], 5, 9), 5)


class TestRankPaths(unittest.TestCase):
    def test_p1_B1T(self):
        self.assertEqual(rank_leaderboard([]), [])

    def test_p2_check_loop_B3T(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": 1}])

    def test_p3_check_loop_B4T(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": 1, "penalty": -3}])

    def test_p4_second_entry_invalid(self):
        self.assertRaises(ValueError, rank_leaderboard, [{"team": "A", "solved": 1, "penalty": 3},
                                                         {"team": "B"}])

    def test_p5_one_entry_B6T(self):
        self.assertEqual(rank_leaderboard([{"team": "A", "solved": 1, "penalty": 3}])[0]["rank"], 1)

    def test_p6_two_entries_B6T_B6T(self):
        ranks = [r["rank"] for r in rank_leaderboard([{"team": "A", "solved": 1, "penalty": 3},
                                                       {"team": "B", "solved": 2, "penalty": 3}])]
        self.assertEqual(ranks, [1, 2])

    def test_p7_two_entries_B6T_B6F(self):
        ranks = [r["rank"] for r in rank_leaderboard([{"team": "A", "solved": 1, "penalty": 3},
                                                       {"team": "B", "solved": 1, "penalty": 3}])]
        self.assertEqual(ranks, [1, 1])


class TestVisibilityPaths(unittest.TestCase):
    def test_p1_B1T(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 0, 0, "judge", True)

    def test_p2_B2T(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 0, 60, 61, "judge", True)

    def test_p3_B3T(self):
        self.assertRaises(ValueError, is_visible_on_scoreboard, 61, 60, 10, "judge", True)

    def test_p4_B4T(self):
        self.assertTrue(is_visible_on_scoreboard(55, 60, 10, "admin", False))

    def test_p5_B5T(self):
        self.assertTrue(is_visible_on_scoreboard(55, 60, 10, "contestant", True))

    def test_p6_B6T(self):
        self.assertTrue(is_visible_on_scoreboard(55, 60, 0, "contestant", False))

    def test_p7_B7T(self):
        self.assertTrue(is_visible_on_scoreboard(49, 60, 10, "contestant", False))

    def test_p8_B7F(self):
        self.assertFalse(is_visible_on_scoreboard(50, 60, 10, "contestant", False))


class TestDifficultyPaths(unittest.TestCase):
    def test_p1_B1T(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, 0, 0, -3)

    def test_p2_B2T(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 0, -3, 0, 3)

    def test_p3_B3T(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 4, 3, 0, 3)

    def test_p4_B4T(self):
        self.assertRaises(ValueError, classify_problem_difficulty, 1, 3, 2, 3)

    def test_p5_B5T(self):
        self.assertEqual(classify_problem_difficulty(0, 0, 0, 3), "Unattempted")

    def test_p6_B6T(self):
        self.assertEqual(classify_problem_difficulty(4, 6, 4, 4), "Easy")

    def test_p7_B7T(self):
        self.assertEqual(classify_problem_difficulty(2, 6, 2, 4), "Medium")

    def test_p8_B8T(self):
        self.assertEqual(classify_problem_difficulty(1, 6, 1, 4), "Hard")

    def test_p9_B8F(self):
        self.assertEqual(classify_problem_difficulty(0, 6, 0, 4), "Unsolved")


class TestStoragePaths(unittest.TestCase):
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

    # save_state: 5 paths
    def test_save_p1_B1T(self):
        self.assertRaises(TypeError, save_state, 1, self.p("a.json"))

    def test_save_p2_B2T(self):
        self.assertRaises(ValueError, save_state, {}, self.p("a"))

    def test_save_p3_B3T(self):
        self.assertRaises(ValueError, save_state, {"teams": {}}, self.p("a.json"))

    def test_save_p4_B4T(self):
        self.assertGreater(save_state(empty_state(), self.p("x", "a.json")), 0)

    def test_save_p5_B4F(self):
        self.assertGreater(save_state(empty_state(), self.p("a.json")), 0)

    # load_state: 7 paths (repair loop: all present / some missing)
    def test_load_p1_B1T(self):
        self.assertEqual(load_state(self.p("no.json")), empty_state())

    def test_load_p2_B2T(self):
        self.assertEqual(load_state(self.write("e.json", "\n")), empty_state())

    def test_load_p3_B3T(self):
        self.assertRaises(StorageError, load_state, self.write("c.json", "nope"))

    def test_load_p4_B4T(self):
        self.assertRaises(StorageError, load_state, self.write("s.json", "123"))

    def test_load_p5_B5T(self):
        self.assertRaises(StorageError, load_state, self.write("v.json", '{"data": {}}'))

    def test_load_p6_all_sections_B7F(self):
        save_state(empty_state(), self.p("ok.json"))
        self.assertEqual(load_state(self.p("ok.json")), empty_state())

    def test_load_p7_sections_missing_B7T(self):
        text = json.dumps({"version": 1, "data": {}})
        self.assertEqual(load_state(self.write("m.json", text)), empty_state())

    # export_results_csv: 7 paths
    def test_csv_p1_B1T(self):
        self.assertRaises(ValueError, export_results_csv, [], self.p("a"))

    def test_csv_p2_B2T(self):
        self.assertRaises(TypeError, export_results_csv, "x", self.p("a.csv"))

    def test_csv_p3_B4T(self):
        self.assertRaises(ValueError, export_results_csv, [{"rank": 1}], self.p("a.csv"))

    def test_csv_p4_empty_B5F_B6T(self):
        self.assertEqual(export_results_csv([], self.p("a.csv")), 0)

    def test_csv_p5_empty_B5F_B6F(self):
        self.assertEqual(export_results_csv([], self.p("a.csv"), False), 0)

    def test_csv_p6_one_row_B5T_B6T(self):
        row = {"rank": 1, "team": "A", "solved": 1, "penalty": 1, "points": 1}
        self.assertEqual(export_results_csv([row], self.p("n", "a.csv")), 1)

    def test_csv_p7_two_rows_B6F(self):
        row = {"rank": 1, "team": "A", "solved": 1, "penalty": 1, "points": 1}
        self.assertEqual(export_results_csv([row, row], self.p("a.csv"), False), 2)

    # create_backup: 6 paths (rotation loop 0, 1, 2 times)
    def test_backup_p1_B1T(self):
        self.assertRaises(StorageError, create_backup, self.p("no.json"), self.p("b"), 1, "1")

    def test_backup_p2_B2T(self):
        data = self.write("d.json", "{}")
        self.assertRaises(ValueError, create_backup, data, self.p("b"), -1, "1")

    def test_backup_p3_B3T(self):
        data = self.write("d.json", "{}")
        self.assertRaises(ValueError, create_backup, data, self.p("b"), 1, "x")

    def test_backup_p4_B4T_loop0(self):
        data = self.write("d.json", "{}")
        create_backup(data, self.p("b"), 2, "1")
        self.assertEqual(len(os.listdir(self.p("b"))), 1)

    def test_backup_p5_B4F_loop1(self):
        data = self.write("d.json", "{}")
        create_backup(data, self.p("b"), 5, "1")
        create_backup(data, self.p("b"), 1, "2")
        self.assertEqual(os.listdir(self.p("b")), ["judge_backup_2.json"])

    def test_backup_p6_B4F_loop2(self):
        data = self.write("d.json", "{}")
        create_backup(data, self.p("b"), 5, "1")
        create_backup(data, self.p("b"), 5, "2")
        create_backup(data, self.p("b"), 1, "3")
        self.assertEqual(os.listdir(self.p("b")), ["judge_backup_3.json"])

    # restore_backup: 3 paths
    def test_restore_p1_missing(self):
        self.assertRaises(StorageError, restore_backup, self.p("no.json"), self.p("d.json"))

    def test_restore_p2_corrupt(self):
        self.assertRaises(StorageError, restore_backup, self.write("bad.json", "{"), self.p("d.json"))

    def test_restore_p3_ok(self):
        save_state(empty_state(), self.p("good.json"))
        self.assertEqual(restore_backup(self.p("good.json"), self.p("d.json")), self.p("d.json"))


if __name__ == "__main__":
    unittest.main()