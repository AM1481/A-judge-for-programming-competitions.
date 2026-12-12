"""BLACK-BOX TESTING - Combinatorial (pairwise / all-pairs) testing (Member D).

Technique: each function's inputs are reduced to a few FACTORS with a few
LEVELS. Instead of testing every combination, each table below is a pairwise
(all-pairs) covering array: every pair of levels of any two factors appears in
at least one row. Each row lists the inputs and the expected result taken
from the specification (an exception class for invalid combinations).

Tool: Python unittest with subTest (one sub-result per table row).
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


class TestVisibilityPairwise(unittest.TestCase):
    """Factors: role {admin, judge, contestant} x published {T, F}
    x freeze {0, 60} x minute {100 = before freeze, 250 = inside freeze}.
    Contest length 300. Rows 1-6 are the all-pairs array, 7-8 are extra checks."""

    TABLE = [
        ("admin", True, 0, 100, True),
        ("admin", False, 60, 250, True),
        ("judge", True, 60, 100, True),
        ("judge", False, 0, 250, True),
        ("contestant", True, 60, 250, True),
        ("contestant", False, 0, 100, True),
        ("contestant", False, 60, 250, False),
        ("contestant", False, 60, 100, True),
    ]

    def test_pairwise_table(self):
        for role, published, freeze, minute, expected in self.TABLE:
            with self.subTest(role=role, published=published, freeze=freeze, minute=minute):
                self.assertEqual(is_visible_on_scoreboard(minute, 300, freeze, role, published),
                                 expected)


class TestScorePairwise(unittest.TestCase):
    """Factors: verdict {AC, WA, TLE, RE, CE} x passed {0, 2, 4 of 4} x points {1, 100}."""

    TABLE = [
        ("AC", 0, 1, ValueError), ("AC", 2, 100, ValueError), ("AC", 4, 1, 1.0),
        ("AC", 4, 100, 100.0),
        ("WA", 0, 100, 0.0), ("WA", 2, 1, 0.5), ("WA", 4, 100, 100.0),
        ("TLE", 0, 1, 0.0), ("TLE", 2, 100, 50.0), ("TLE", 4, 1, 1.0),
        ("RE", 0, 100, 0.0), ("RE", 2, 1, 0.5), ("RE", 4, 100, 100.0),
        ("CE", 0, 1, 0.0), ("CE", 2, 100, 0.0), ("CE", 4, 1, 0.0),
    ]

    def test_pairwise_table(self):
        for verdict, passed, points, expected in self.TABLE:
            with self.subTest(verdict=verdict, passed=passed, points=points):
                if expected is ValueError:
                    with self.assertRaises(ValueError):
                        calculate_submission_score(verdict, passed, 4, points)
                else:
                    self.assertEqual(calculate_submission_score(verdict, passed, 4, points), expected)


class TestPenaltyPairwise(unittest.TestCase):
    """Factors: attempt pattern {none, AC, WA-AC, CE-AC, WA-WA} x minute {0, 150, 300}
    x penalty per wrong {0, 20}. Contest length 300."""

    TABLE = [
        ([], 0, 20, 0), ([], 150, 0, 0), ([], 300, 20, 0),
        (["AC"], 0, 0, 0), (["AC"], 150, 20, 150), (["AC"], 300, 0, 300),
        (["WA", "AC"], 0, 20, 20), (["WA", "AC"], 150, 0, 150), (["WA", "AC"], 300, 20, 320),
        (["CE", "AC"], 0, 0, 0), (["CE", "AC"], 150, 20, 150), (["CE", "AC"], 300, 0, 300),
        (["WA", "WA"], 0, 20, 0), (["WA", "WA"], 150, 0, 0), (["WA", "WA"], 300, 20, 0),
    ]

    def test_pairwise_table(self):
        for verdicts, minute, per_wrong, expected in self.TABLE:
            with self.subTest(verdicts=verdicts, minute=minute, per_wrong=per_wrong):
                self.assertEqual(calculate_penalty(verdicts, minute, 300, per_wrong), expected)


class TestDifficultyPairwise(unittest.TestCase):
    """Factors: total teams {4, 10} x solving band {none tried, tried-unsolved,
    low, middle, high}."""

    TABLE = [
        (0, 0, 0, 4, "Unattempted"), (0, 3, 0, 4, "Unsolved"), (1, 6, 1, 4, "Hard"),
        (2, 6, 2, 4, "Medium"), (3, 6, 3, 4, "Easy"),
        (0, 0, 0, 10, "Unattempted"), (0, 5, 0, 10, "Unsolved"), (3, 9, 3, 10, "Hard"),
        (5, 9, 5, 10, "Medium"), (8, 9, 8, 10, "Easy"),
    ]

    def test_pairwise_table(self):
        for accepted, attempts, solved, teams, expected in self.TABLE:
            with self.subTest(accepted=accepted, attempts=attempts, solved=solved, teams=teams):
                self.assertEqual(classify_problem_difficulty(accepted, attempts, solved, teams),
                                 expected)

    def test_invalid_combinations(self):
        for args in [(0, 0, 0, 0), (-1, 0, 0, 4), (3, 2, 0, 4), (1, 3, 2, 4), (5, 5, 5, 4)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    classify_problem_difficulty(*args)


class TestRankingPairwise(unittest.TestCase):
    """Factors: number of teams {1, 3} x tie type {no tie, solved tie, full tie}."""

    def test_pairwise_table(self):
        table = [
            ([("A", 1, 10)], [("A", 1)]),
            ([("A", 2, 10), ("B", 1, 5), ("C", 0, 0)], [("A", 1), ("B", 2), ("C", 3)]),
            ([("A", 2, 30), ("B", 2, 10), ("C", 1, 0)], [("B", 1), ("A", 2), ("C", 3)]),
            ([("C", 2, 10), ("A", 2, 10), ("B", 0, 0)], [("A", 1), ("C", 1), ("B", 3)]),
        ]
        for teams, expected in table:
            entries = [{"team": t, "solved": s, "penalty": p} for t, s, p in teams]
            with self.subTest(teams=teams):
                self.assertEqual([(r["team"], r["rank"]) for r in rank_leaderboard(entries)],
                                 expected)

    def test_invalid_entries(self):
        for entries in ([{"team": "A"}], [{"team": "A", "solved": 0, "penalty": -5}]):
            with self.subTest(entries=entries):
                with self.assertRaises(ValueError):
                    rank_leaderboard(entries)
        self.assertEqual(rank_leaderboard([]), [])


class TestStoragePairwise(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def path(self, *parts):
        return os.path.join(self.folder, *parts)

    def test_save_state_pairwise(self):
        """Factors: state {valid, missing section, list} x path {.json, .txt} x folder {exists, new}."""
        table = [
            ("valid", "d1.json", False, None), ("valid", "d2.txt", True, ValueError),
            ("missing", "d3.json", True, ValueError), ("missing", "d4.txt", False, ValueError),
            ("list", "d5.json", False, TypeError), ("list", "d6.txt", True, TypeError),
            ("valid", "d7.json", True, None),
        ]
        states = {"valid": empty_state(), "missing": {"users": {}}, "list": []}
        for kind, name, new_folder, error in table:
            target = self.path("new_" + name, name) if new_folder else self.path(name)
            with self.subTest(kind=kind, name=name, new_folder=new_folder):
                if error:
                    with self.assertRaises(error):
                        save_state(states[kind], target)
                else:
                    save_state(states[kind], target)
                    self.assertEqual(load_state(target), empty_state())

    def test_load_state_file_kinds(self):
        """Single factor with 6 levels: every level once."""
        contents = {"missing": None, "empty": "", "valid": '{"version": 1, "data": {}}',
                    "corrupt": "{{", "shape": '{"version": 1}', "version": '{"version": 2, "data": {}}'}
        for kind, text in contents.items():
            target = self.path(kind + ".json")
            if text is not None:
                with open(target, "w") as handle:
                    handle.write(text)
            with self.subTest(kind=kind):
                if kind in ("corrupt", "shape", "version"):
                    with self.assertRaises(StorageError):
                        load_state(target)
                else:
                    self.assertEqual(load_state(target), empty_state())

    def test_export_csv_pairwise(self):
        """Factors: rows {empty, one, bad} x header {yes, no} x folder {exists, new}."""
        good = {"rank": 1, "team": "A", "solved": 1, "penalty": 9, "points": 50}
        bad = {"rank": 1}
        table = [
            ([], True, False, 1), ([], False, True, 0), ([good], True, True, 2),
            ([good], False, False, 1), ([bad], True, False, ValueError), ([bad], False, True, ValueError),
        ]
        for index, (rows, header, new_folder, expected) in enumerate(table):
            target = self.path("n%d" % index, "r.csv") if new_folder else self.path("r%d.csv" % index)
            with self.subTest(row=index):
                if expected is ValueError:
                    with self.assertRaises(ValueError):
                        export_results_csv(rows, target, header)
                else:
                    export_results_csv(rows, target, header)
                    with open(target) as handle:
                        self.assertEqual(len(handle.read().splitlines()), expected)

    def test_backup_pairwise(self):
        """Factors: max_backups {1, 3} x existing backups {0, 2, 3} x folder {new, exists}."""
        data = self.path("data.json")
        save_state(empty_state(), data)
        table = [(1, 0, 1), (3, 0, 1), (1, 2, 1), (3, 2, 3), (1, 3, 1), (3, 3, 3)]
        for index, (maximum, existing, expected) in enumerate(table):
            folder = self.path("b%d" % index)
            for stamp in range(existing):
                create_backup(data, folder, 10, str(stamp))
            with self.subTest(maximum=maximum, existing=existing):
                latest = create_backup(data, folder, maximum, "99")
                self.assertEqual(len(os.listdir(folder)), expected)
                self.assertEqual(restore_backup(latest, data), data)

    def test_backup_invalid_combinations(self):
        data = self.path("data.json")
        save_state(empty_state(), data)
        for source, maximum, stamp, error in [(self.path("x.json"), 1, "1", StorageError),
                                              (data, 0, "1", ValueError),
                                              (data, 1, "a", ValueError)]:
            with self.subTest(source=source, maximum=maximum, stamp=stamp):
                with self.assertRaises(error):
                    create_backup(source, self.path("b"), maximum, stamp)
        with self.assertRaises(StorageError):
            restore_backup(self.path("nothing.json"), data)


if __name__ == "__main__":
    unittest.main()