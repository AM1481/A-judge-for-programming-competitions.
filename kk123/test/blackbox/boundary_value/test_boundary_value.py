"""BLACK-BOX TESTING - Boundary Value Analysis (Member D, stories D1-D9).

Technique: for every numeric or size limit in the specification we test the
value just BELOW the boundary, ON the boundary and just ABOVE it
(off-point / on-point / in-point). Comments name the boundary being tested.

Tool: Python unittest (run with coverage.py).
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


class TestScoreBoundaries(unittest.TestCase):
    # boundary: passed_tests in [0, total]
    def test_passed_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("WA", -1, 10, 100)

    def test_passed_zero(self):
        self.assertEqual(calculate_submission_score("WA", 0, 10, 100), 0.0)

    def test_passed_one(self):
        self.assertEqual(calculate_submission_score("WA", 1, 10, 100), 10.0)

    def test_passed_total_minus_one(self):
        self.assertEqual(calculate_submission_score("WA", 9, 10, 100), 90.0)

    def test_passed_equals_total(self):
        self.assertEqual(calculate_submission_score("WA", 10, 10, 100), 100.0)

    def test_passed_total_plus_one_invalid(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("WA", 11, 10, 100)

    # boundary: total_tests > 0
    def test_total_zero_invalid(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("CE", 0, 0, 100)

    def test_total_one(self):
        self.assertEqual(calculate_submission_score("AC", 1, 1, 100), 100.0)

    # boundary: max_points > 0
    def test_points_zero_invalid(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("AC", 1, 1, 0)

    def test_points_one(self):
        self.assertEqual(calculate_submission_score("AC", 1, 1, 1), 1.0)


class TestPenaltyBoundaries(unittest.TestCase):
    # boundary: solve_minute in [0, duration]
    def test_minute_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            calculate_penalty(["AC"], -1, 300)

    def test_minute_zero(self):
        self.assertEqual(calculate_penalty(["AC"], 0, 300), 0)

    def test_minute_duration(self):
        self.assertEqual(calculate_penalty(["AC"], 300, 300), 300)

    def test_minute_duration_plus_one_invalid(self):
        with self.assertRaises(ValueError):
            calculate_penalty(["AC"], 301, 300)

    # boundary: duration > 0
    def test_duration_zero_invalid(self):
        with self.assertRaises(ValueError):
            calculate_penalty([], 0, 0)

    def test_duration_one(self):
        self.assertEqual(calculate_penalty(["AC"], 1, 1), 1)

    # boundary: penalty_per_wrong >= 0
    def test_penalty_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            calculate_penalty(["WA", "AC"], 10, 300, -1)

    def test_penalty_zero(self):
        self.assertEqual(calculate_penalty(["WA", "AC"], 10, 300, 0), 10)

    # boundary: number of wrong attempts 0 / 1
    def test_zero_wrong_attempts(self):
        self.assertEqual(calculate_penalty(["AC"], 10, 300), 10)

    def test_one_wrong_attempt(self):
        self.assertEqual(calculate_penalty(["WA", "AC"], 10, 300), 30)


class TestRankingBoundaries(unittest.TestCase):
    # boundary: list size 0 / 1 / 2
    def test_size_zero(self):
        self.assertEqual(rank_leaderboard([]), [])

    def test_size_one(self):
        self.assertEqual(rank_leaderboard([{"team": "A", "solved": 0, "penalty": 0}])[0]["rank"], 1)

    def test_size_two(self):
        ranks = [r["rank"] for r in rank_leaderboard([{"team": "A", "solved": 1, "penalty": 0},
                                                       {"team": "B", "solved": 0, "penalty": 0}])]
        self.assertEqual(ranks, [1, 2])

    # boundary: solved / penalty >= 0
    def test_solved_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            rank_leaderboard([{"team": "A", "solved": -1, "penalty": 0}])

    def test_penalty_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            rank_leaderboard([{"team": "A", "solved": 0, "penalty": -1}])

    # boundary: penalty difference of 0 (tie) and 1 (no tie)
    def test_penalty_difference_zero_ties(self):
        ranks = [r["rank"] for r in rank_leaderboard([{"team": "A", "solved": 1, "penalty": 10},
                                                       {"team": "B", "solved": 1, "penalty": 10}])]
        self.assertEqual(ranks, [1, 1])

    def test_penalty_difference_one_no_tie(self):
        ranks = [r["rank"] for r in rank_leaderboard([{"team": "A", "solved": 1, "penalty": 10},
                                                       {"team": "B", "solved": 1, "penalty": 11}])]
        self.assertEqual(ranks, [1, 2])


class TestFreezeBoundaries(unittest.TestCase):
    # contest 300 minutes, freeze 60 -> freeze starts at minute 240
    def test_minute_239_visible(self):
        self.assertTrue(is_visible_on_scoreboard(239, 300, 60, "contestant", False))

    def test_minute_240_hidden(self):
        self.assertFalse(is_visible_on_scoreboard(240, 300, 60, "contestant", False))

    def test_minute_241_hidden(self):
        self.assertFalse(is_visible_on_scoreboard(241, 300, 60, "contestant", False))

    def test_minute_0(self):
        self.assertTrue(is_visible_on_scoreboard(0, 300, 60, "contestant", False))

    def test_minute_300_hidden(self):
        self.assertFalse(is_visible_on_scoreboard(300, 300, 60, "contestant", False))

    def test_minute_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(-1, 300, 60, "contestant", False)

    def test_minute_301_invalid(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(301, 300, 60, "contestant", False)

    # boundary: freeze in [0, duration]
    def test_freeze_minus_one_invalid(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(10, 300, -1, "contestant", False)

    def test_freeze_zero_always_visible(self):
        self.assertTrue(is_visible_on_scoreboard(300, 300, 0, "contestant", False))

    def test_freeze_one(self):
        self.assertFalse(is_visible_on_scoreboard(299, 300, 1, "contestant", False))

    def test_freeze_equals_duration(self):
        self.assertFalse(is_visible_on_scoreboard(0, 300, 300, "contestant", False))

    def test_freeze_duration_plus_one_invalid(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(0, 300, 301, "contestant", False)

    # boundary: duration > 0
    def test_duration_zero_invalid(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(0, 0, 0, "contestant", False)

    def test_duration_one(self):
        self.assertTrue(is_visible_on_scoreboard(1, 1, 0, "contestant", False))


class TestDifficultyBoundaries(unittest.TestCase):
    # 20 teams: 15 solved = 75% (Easy), 14 = 70% (Medium)
    def test_ratio_75_percent_easy(self):
        self.assertEqual(classify_problem_difficulty(15, 30, 15, 20), "Easy")

    def test_ratio_just_below_75_medium(self):
        self.assertEqual(classify_problem_difficulty(14, 30, 14, 20), "Medium")

    # 20 teams: 8 solved = 40% (Medium), 7 = 35% (Hard)
    def test_ratio_40_percent_medium(self):
        self.assertEqual(classify_problem_difficulty(8, 30, 8, 20), "Medium")

    def test_ratio_just_below_40_hard(self):
        self.assertEqual(classify_problem_difficulty(7, 30, 7, 20), "Hard")

    # solved teams 0 / 1
    def test_one_solver_hard(self):
        self.assertEqual(classify_problem_difficulty(1, 30, 1, 20), "Hard")

    def test_zero_solvers_unsolved(self):
        self.assertEqual(classify_problem_difficulty(0, 30, 0, 20), "Unsolved")

    # attempts 0 / 1
    def test_attempts_zero(self):
        self.assertEqual(classify_problem_difficulty(0, 0, 0, 20), "Unattempted")

    def test_attempts_one(self):
        self.assertEqual(classify_problem_difficulty(0, 1, 0, 20), "Unsolved")

    # total_teams > 0 ; accepted <= attempts ; solved <= teams
    def test_teams_zero_invalid(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(0, 0, 0, 0)

    def test_teams_one(self):
        self.assertEqual(classify_problem_difficulty(1, 1, 1, 1), "Easy")

    def test_accepted_equals_attempts(self):
        self.assertEqual(classify_problem_difficulty(5, 5, 5, 5), "Easy")

    def test_accepted_attempts_plus_one_invalid(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(6, 5, 5, 10)

    def test_solved_teams_plus_one_invalid(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(6, 6, 6, 5)

    def test_negative_count_invalid(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(0, -1, 0, 5)


class TestStorageBoundaries(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.data = os.path.join(self.folder, "data.json")
        save_state(empty_state(), self.data)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # boundary: max_backups >= 1
    def test_max_backups_zero_invalid(self):
        with self.assertRaises(ValueError):
            create_backup(self.data, os.path.join(self.folder, "b"), 0, "1")

    def test_max_backups_one_keeps_one(self):
        folder = os.path.join(self.folder, "b")
        create_backup(self.data, folder, 1, "1")
        create_backup(self.data, folder, 1, "2")
        self.assertEqual(os.listdir(folder), ["judge_backup_2.json"])

    # boundary: number of backups == max (nothing deleted) and max + 1 (one deleted)
    def test_count_equals_max(self):
        folder = os.path.join(self.folder, "b")
        for stamp in ("1", "2", "3"):
            create_backup(self.data, folder, 3, stamp)
        self.assertEqual(len(os.listdir(folder)), 3)

    def test_count_max_plus_one(self):
        folder = os.path.join(self.folder, "b")
        for stamp in ("1", "2", "3", "4"):
            create_backup(self.data, folder, 3, stamp)
        self.assertNotIn("judge_backup_1.json", os.listdir(folder))

    # boundary: empty timestamp
    def test_empty_timestamp_invalid(self):
        with self.assertRaises(ValueError):
            create_backup(self.data, os.path.join(self.folder, "b"), 3, "")

    # boundary: file content empty vs one character of whitespace vs one valid object
    def test_load_zero_bytes(self):
        path = os.path.join(self.folder, "z.json")
        open(path, "w").close()
        self.assertEqual(load_state(path), empty_state())

    def test_load_whitespace_only(self):
        path = os.path.join(self.folder, "w.json")
        with open(path, "w") as handle:
            handle.write(" \n")
        self.assertEqual(load_state(path), empty_state())

    def test_load_one_character_invalid(self):
        path = os.path.join(self.folder, "c.json")
        with open(path, "w") as handle:
            handle.write("{")
        with self.assertRaises(StorageError):
            load_state(path)

    # boundary: CSV with 0, 1 and 2 rows
    def test_csv_row_counts(self):
        row = {"rank": 1, "team": "A", "solved": 0, "penalty": 0, "points": 0}
        for count in (0, 1, 2):
            path = os.path.join(self.folder, "r%d.csv" % count)
            self.assertEqual(export_results_csv([row] * count, path), count)

    # boundary: path suffix exactly ".json" / ".csv"
    def test_save_path_exactly_json(self):
        self.assertGreater(save_state(empty_state(), os.path.join(self.folder, ".json")), 0)

    def test_save_path_json_plus_char_invalid(self):
        with self.assertRaises(ValueError):
            save_state(empty_state(), os.path.join(self.folder, "a.jsonx"))

    # boundary: format version 0 / 1 / 2 (only 1 is valid)
    def test_version_boundaries(self):
        for version, valid in ((0, False), (1, True), (2, False)):
            path = os.path.join(self.folder, "v%d.json" % version)
            with open(path, "w") as handle:
                handle.write('{"version": %d, "data": {}}' % version)
            if valid:
                self.assertEqual(load_state(path), empty_state())
            else:
                self.assertRaises(StorageError, load_state, path)

    # boundary: required sections - all 5 present / 4 present (one missing)
    def test_sections_five_vs_four(self):
        self.assertGreater(save_state(empty_state(), os.path.join(self.folder, "five.json")), 0)
        four = empty_state()
        del four["submissions"]
        self.assertRaises(ValueError, save_state, four, os.path.join(self.folder, "four.json"))

    # boundary: state type - empty dict vs non-dict; path type str vs non-str
    def test_type_boundaries(self):
        self.assertRaises(ValueError, save_state, {}, os.path.join(self.folder, "a.json"))
        self.assertRaises(TypeError, save_state, None, os.path.join(self.folder, "a.json"))
        self.assertRaises(ValueError, save_state, empty_state(), None)

    # boundary: CSV row with all 5 columns vs 4 columns; ".csv" vs ".csvx"
    def test_csv_column_and_suffix_boundaries(self):
        full = {"rank": 1, "team": "A", "solved": 0, "penalty": 0, "points": 0}
        four = dict(full)
        del four["points"]
        self.assertEqual(export_results_csv([full], os.path.join(self.folder, "new", "a.csv")), 1)
        self.assertRaises(ValueError, export_results_csv, [four], os.path.join(self.folder, "b.csv"))
        self.assertRaises(ValueError, export_results_csv, [full], os.path.join(self.folder, "b.csvx"))
        self.assertRaises(TypeError, export_results_csv, None, os.path.join(self.folder, "b.csv"))

    # boundary: backup source present / absent; restore target present / absent
    def test_backup_source_boundaries(self):
        missing = os.path.join(self.folder, "missing.json")
        self.assertRaises(StorageError, create_backup, missing, self.folder, 1, "1")
        self.assertRaises(StorageError, restore_backup, missing, self.data)

    def test_restore_after_boundary_backup(self):
        folder = os.path.join(self.folder, "b")
        backup = create_backup(self.data, folder, 1, "1")
        self.assertEqual(restore_backup(backup, self.data), self.data)


if __name__ == "__main__":
    unittest.main()