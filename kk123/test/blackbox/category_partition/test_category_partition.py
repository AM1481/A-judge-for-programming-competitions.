"""BLACK-BOX TESTING - Category Partition (Member D, stories D1-D9).

Technique: for every function we split each input into CATEGORIES, list the
CHOICES of each category from the user-story specification only (not the
code), mark error choices [error] / single choices [single], and build one
TEST FRAME per meaningful combination. Each test method name is the frame.

Tool: Python unittest (run with coverage.py).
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


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def path(self, *parts):
        return os.path.join(self.folder, *parts)


# ---------------------------------------------------------------------------
# D3 calculate_submission_score(verdict, passed, total, max_points)
#   Category verdict : AC | partial verdict (WA/TLE/RE) | CE | unknown [error]
#   Category passed  : none (0) | some | all | negative [error] | > total [error]
#   Category total   : positive | zero or less [error]
#   Category points  : positive | zero or less [error]
# ---------------------------------------------------------------------------
class TestCalculateSubmissionScoreCP(unittest.TestCase):
    def test_frame1_ac_all_passed(self):
        self.assertEqual(calculate_submission_score("AC", 5, 5, 100), 100.0)

    def test_frame2_ac_not_all_passed_error(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("AC", 4, 5, 100)

    def test_frame3_wa_some_passed(self):
        self.assertEqual(calculate_submission_score("WA", 2, 5, 100), 40.0)

    def test_frame4_tle_none_passed(self):
        self.assertEqual(calculate_submission_score("TLE", 0, 4, 100), 0.0)

    def test_frame5_re_some_passed_rounding(self):
        self.assertEqual(calculate_submission_score("RE", 1, 3, 100), 33.33)

    def test_frame6_ce_gives_zero(self):
        self.assertEqual(calculate_submission_score("CE", 0, 3, 100), 0.0)

    def test_frame7_unknown_verdict_error(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("XX", 1, 3, 100)

    def test_frame8_negative_passed_error(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("WA", -1, 3, 100)

    def test_frame9_passed_above_total_error(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("WA", 4, 3, 100)

    def test_frame10_total_not_positive_error(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("WA", 0, 0, 100)

    def test_frame11_points_not_positive_error(self):
        with self.assertRaises(ValueError):
            calculate_submission_score("WA", 1, 3, 0)


# ---------------------------------------------------------------------------
# D4 calculate_penalty(verdicts, solve_minute, duration, penalty_per_wrong)
#   Category verdicts : empty | no AC | AC first | wrong tries then AC | CE then AC
#   Category minute   : inside contest | outside contest [error]
#   Category duration : positive | zero or less [error]
#   Category penalty  : default 20 | custom | negative [error]
# ---------------------------------------------------------------------------
class TestCalculatePenaltyCP(unittest.TestCase):
    def test_frame1_empty_list_unsolved(self):
        self.assertEqual(calculate_penalty([], 50, 300), 0)

    def test_frame2_no_ac_unsolved(self):
        self.assertEqual(calculate_penalty(["WA", "TLE", "RE"], 50, 300), 0)

    def test_frame3_ac_first_try(self):
        self.assertEqual(calculate_penalty(["AC"], 37, 300), 37)

    def test_frame4_two_wrong_then_ac(self):
        self.assertEqual(calculate_penalty(["WA", "RE", "AC"], 60, 300), 100)

    def test_frame5_compile_error_not_counted(self):
        self.assertEqual(calculate_penalty(["CE", "CE", "AC"], 10, 300), 10)

    def test_frame6_custom_penalty(self):
        self.assertEqual(calculate_penalty(["WA", "AC"], 10, 300, penalty_per_wrong=5), 15)

    def test_frame7_attempts_after_ac_ignored(self):
        self.assertEqual(calculate_penalty(["AC", "WA", "WA"], 5, 300), 5)

    def test_frame8_minute_outside_contest_error(self):
        with self.assertRaises(ValueError):
            calculate_penalty(["AC"], 301, 300)

    def test_frame9_duration_not_positive_error(self):
        with self.assertRaises(ValueError):
            calculate_penalty(["AC"], 0, 0)

    def test_frame10_negative_penalty_error(self):
        with self.assertRaises(ValueError):
            calculate_penalty(["AC"], 5, 300, penalty_per_wrong=-1)


# ---------------------------------------------------------------------------
# D5 rank_leaderboard(entries)
#   Category size      : empty | one team | many teams
#   Category ordering  : different solved | same solved, different penalty | full tie
#   Category validity  : valid | missing key [error] | negative value [error]
# ---------------------------------------------------------------------------
class TestRankLeaderboardCP(unittest.TestCase):
    def test_frame1_empty(self):
        self.assertEqual(rank_leaderboard([]), [])

    def test_frame2_single_team(self):
        result = rank_leaderboard([{"team": "A", "solved": 0, "penalty": 0}])
        self.assertEqual(result[0]["rank"], 1)

    def test_frame3_sorted_by_solved(self):
        result = rank_leaderboard([{"team": "A", "solved": 1, "penalty": 10},
                                   {"team": "B", "solved": 3, "penalty": 90}])
        self.assertEqual([r["team"] for r in result], ["B", "A"])

    def test_frame4_same_solved_lower_penalty_wins(self):
        result = rank_leaderboard([{"team": "A", "solved": 2, "penalty": 80},
                                   {"team": "B", "solved": 2, "penalty": 40}])
        self.assertEqual([(r["team"], r["rank"]) for r in result], [("B", 1), ("A", 2)])

    def test_frame5_full_tie_shares_rank(self):
        result = rank_leaderboard([{"team": "Zed", "solved": 2, "penalty": 50},
                                   {"team": "Amy", "solved": 2, "penalty": 50},
                                   {"team": "Bob", "solved": 1, "penalty": 5}])
        self.assertEqual([(r["team"], r["rank"]) for r in result],
                         [("Amy", 1), ("Zed", 1), ("Bob", 3)])

    def test_frame6_input_not_modified(self):
        entries = [{"team": "A", "solved": 1, "penalty": 1}]
        rank_leaderboard(entries)
        self.assertNotIn("rank", entries[0])

    def test_frame7_missing_key_error(self):
        with self.assertRaises(ValueError):
            rank_leaderboard([{"team": "A", "solved": 1}])

    def test_frame8_negative_value_error(self):
        with self.assertRaises(ValueError):
            rank_leaderboard([{"team": "A", "solved": -1, "penalty": 0}])


# ---------------------------------------------------------------------------
# D6 is_visible_on_scoreboard(minute, duration, freeze, role, published)
#   Category role      : staff (admin/judge) | contestant
#   Category published : yes | no
#   Category freeze    : none (0) | some
#   Category minute    : before freeze | inside freeze | outside contest [error]
#   Category inputs    : valid | bad duration [error] | bad freeze [error]
# ---------------------------------------------------------------------------
class TestIsVisibleCP(unittest.TestCase):
    def test_frame1_staff_inside_freeze_visible(self):
        self.assertTrue(is_visible_on_scoreboard(290, 300, 60, "judge", False))

    def test_frame2_contestant_published_visible(self):
        self.assertTrue(is_visible_on_scoreboard(290, 300, 60, "contestant", True))

    def test_frame3_contestant_no_freeze_visible(self):
        self.assertTrue(is_visible_on_scoreboard(290, 300, 0, "contestant", False))

    def test_frame4_contestant_before_freeze_visible(self):
        self.assertTrue(is_visible_on_scoreboard(100, 300, 60, "contestant", False))

    def test_frame5_contestant_inside_freeze_hidden(self):
        self.assertFalse(is_visible_on_scoreboard(250, 300, 60, "contestant", False))

    def test_frame6_minute_outside_contest_error(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(301, 300, 60, "contestant", False)

    def test_frame7_bad_duration_error(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(0, 0, 0, "contestant", False)

    def test_frame8_bad_freeze_error(self):
        with self.assertRaises(ValueError):
            is_visible_on_scoreboard(10, 300, 400, "contestant", False)


# ---------------------------------------------------------------------------
# D9 classify_problem_difficulty(accepted, attempts, solved_teams, teams)
#   Category attempts : zero | some
#   Category ratio    : >=75% | 40-75% | <40% but >0 | 0
#   Category validity : valid | teams<=0 | negative | accepted>attempts | solved inconsistent [error]
# ---------------------------------------------------------------------------
class TestClassifyDifficultyCP(unittest.TestCase):
    def test_frame1_unattempted(self):
        self.assertEqual(classify_problem_difficulty(0, 0, 0, 10), "Unattempted")

    def test_frame2_easy(self):
        self.assertEqual(classify_problem_difficulty(9, 12, 8, 10), "Easy")

    def test_frame3_medium(self):
        self.assertEqual(classify_problem_difficulty(5, 20, 5, 10), "Medium")

    def test_frame4_hard(self):
        self.assertEqual(classify_problem_difficulty(2, 30, 2, 10), "Hard")

    def test_frame5_unsolved(self):
        self.assertEqual(classify_problem_difficulty(0, 15, 0, 10), "Unsolved")

    def test_frame6_no_teams_error(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(0, 0, 0, 0)

    def test_frame7_negative_error(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(-1, 5, 0, 10)

    def test_frame8_accepted_above_attempts_error(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(6, 5, 1, 10)

    def test_frame9_solved_inconsistent_error(self):
        with self.assertRaises(ValueError):
            classify_problem_difficulty(1, 5, 3, 10)


# ---------------------------------------------------------------------------
# D1 save_state / D2 load_state
#   save: state type (dict | not dict [error]) x sections (all | missing [error])
#         x path (.json | other [error]) x folder (exists | must be created)
#   load: file (missing | empty | valid | invalid JSON | wrong shape | wrong version
#         | sections missing)
# ---------------------------------------------------------------------------
class TestSaveLoadCP(TempDirTestCase):
    def test_save_frame1_valid_existing_folder(self):
        self.assertGreater(save_state(empty_state(), self.path("d.json")), 0)
        self.assertTrue(os.path.exists(self.path("d.json")))

    def test_save_frame2_folder_created(self):
        save_state(empty_state(), self.path("new", "d.json"))
        self.assertTrue(os.path.exists(self.path("new", "d.json")))

    def test_save_frame3_not_dict_error(self):
        with self.assertRaises(TypeError):
            save_state(["users"], self.path("d.json"))

    def test_save_frame4_wrong_extension_error(self):
        with self.assertRaises(ValueError):
            save_state(empty_state(), self.path("d.txt"))

    def test_save_frame5_missing_section_error(self):
        with self.assertRaises(ValueError):
            save_state({"users": {}}, self.path("d.json"))

    def test_load_frame1_missing_file(self):
        self.assertEqual(load_state(self.path("none.json")), empty_state())

    def test_load_frame2_empty_file(self):
        open(self.path("e.json"), "w").close()
        self.assertEqual(load_state(self.path("e.json")), empty_state())

    def test_load_frame3_round_trip(self):
        state = empty_state()
        state["users"]["amy"] = {"role": "admin"}
        save_state(state, self.path("d.json"))
        self.assertEqual(load_state(self.path("d.json")), state)

    def test_load_frame4_invalid_json_error(self):
        with open(self.path("bad.json"), "w") as handle:
            handle.write("{not json")
        with self.assertRaises(StorageError):
            load_state(self.path("bad.json"))

    def test_load_frame5_wrong_shape_error(self):
        with open(self.path("shape.json"), "w") as handle:
            json.dump([1, 2], handle)
        with self.assertRaises(StorageError):
            load_state(self.path("shape.json"))

    def test_load_frame6_wrong_version_error(self):
        with open(self.path("v.json"), "w") as handle:
            json.dump({"version": 99, "data": {}}, handle)
        with self.assertRaises(StorageError):
            load_state(self.path("v.json"))

    def test_load_frame7_missing_sections_repaired(self):
        with open(self.path("p.json"), "w") as handle:
            json.dump({"version": 1, "data": {"users": {"x": {}}}}, handle)
        data = load_state(self.path("p.json"))
        self.assertEqual(data["users"], {"x": {}})
        self.assertEqual(data["teams"], {})


# ---------------------------------------------------------------------------
# D7 export_results_csv(rows, path, include_header)
#   rows: empty | some | not a list [error] | row missing column [error]
#   path: .csv | other [error];  folder: exists | created;  header: yes | no
# ---------------------------------------------------------------------------
class TestExportCsvCP(TempDirTestCase):
    ROW = {"rank": 1, "team": "A", "solved": 2, "penalty": 30, "points": 150.0}

    def read(self, name):
        with open(self.path(name), encoding="utf-8") as handle:
            return handle.read().splitlines()

    def test_frame1_rows_with_header(self):
        self.assertEqual(export_results_csv([self.ROW], self.path("r.csv")), 1)
        self.assertEqual(self.read("r.csv"), ["rank,team,solved,penalty,points", "1,A,2,30,150.0"])

    def test_frame2_rows_without_header(self):
        export_results_csv([self.ROW], self.path("r.csv"), include_header=False)
        self.assertEqual(self.read("r.csv"), ["1,A,2,30,150.0"])

    def test_frame3_empty_rows_header_only(self):
        self.assertEqual(export_results_csv([], self.path("r.csv")), 0)
        self.assertEqual(len(self.read("r.csv")), 1)

    def test_frame4_folder_created(self):
        export_results_csv([self.ROW], self.path("out", "r.csv"))
        self.assertTrue(os.path.exists(self.path("out", "r.csv")))

    def test_frame5_wrong_extension_error(self):
        with self.assertRaises(ValueError):
            export_results_csv([self.ROW], self.path("r.txt"))

    def test_frame6_not_list_error(self):
        with self.assertRaises(TypeError):
            export_results_csv("rows", self.path("r.csv"))

    def test_frame7_missing_column_error(self):
        with self.assertRaises(ValueError):
            export_results_csv([{"rank": 1, "team": "A"}], self.path("r.csv"))


# ---------------------------------------------------------------------------
# D8 create_backup / restore_backup
#   source: exists | missing [error];  max: >=1 | <1 [error]
#   timestamp: digits/underscores | other [error];  folder: exists | created
#   count after backup: <= max | > max (oldest deleted)
#   restore: valid backup | missing [error] | corrupt [error]
# ---------------------------------------------------------------------------
class TestBackupCP(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.data = self.path("data.json")
        save_state(empty_state(), self.data)
        self.backups = self.path("backups")

    def test_frame1_first_backup_creates_folder(self):
        path = create_backup(self.data, self.backups, 3, "20261212_1000")
        self.assertTrue(os.path.exists(path))

    def test_frame2_rotation_keeps_newest(self):
        for stamp in ("1", "2", "3", "4"):
            create_backup(self.data, self.backups, 2, stamp)
        self.assertEqual(sorted(os.listdir(self.backups)),
                         ["judge_backup_3.json", "judge_backup_4.json"])

    def test_frame3_missing_source_error(self):
        with self.assertRaises(StorageError):
            create_backup(self.path("none.json"), self.backups, 3, "1")

    def test_frame4_bad_max_error(self):
        with self.assertRaises(ValueError):
            create_backup(self.data, self.backups, 0, "1")

    def test_frame5_bad_timestamp_error(self):
        with self.assertRaises(ValueError):
            create_backup(self.data, self.backups, 3, "12-12")

    def test_frame6_restore_valid(self):
        backup = create_backup(self.data, self.backups, 3, "1")
        state = empty_state()
        state["users"]["new"] = {}
        save_state(state, self.data)
        restore_backup(backup, self.data)
        self.assertEqual(load_state(self.data), empty_state())

    def test_frame7_restore_missing_error(self):
        with self.assertRaises(StorageError):
            restore_backup(self.path("none.json"), self.data)

    def test_frame8_restore_corrupt_error(self):
        with open(self.path("bad.json"), "w") as handle:
            handle.write("garbage")
        with self.assertRaises(StorageError):
            restore_backup(self.path("bad.json"), self.data)


if __name__ == "__main__":
    unittest.main()