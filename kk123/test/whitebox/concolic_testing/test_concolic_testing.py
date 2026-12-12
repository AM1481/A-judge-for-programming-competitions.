"""WHITE-BOX TESTING - Concolic Testing (research component, Member D).

How concolic testing was performed:
  1. Start with any CONCRETE input (iteration 1).
  2. Run the real code on it and, at the same time, record the SYMBOLIC
     path constraint of the path it took (here: the B# decisions observed,
     backed by the executed-line trace from concolic_helper.run_concrete).
  3. NEGATE the last not-yet-explored constraint of that path and SOLVE the new
     constraint to get the next concrete input.
  4. Repeat until every branch outcome has been negated (all paths explored).

Each ITERATIONS table row is: (concrete input, expected output,
"observed path constraint  ->  constraint negated for the next input").
Each test checks that (a) every output is as expected and (b) every iteration
executed a path that no earlier iteration executed (proved by the line trace).
"""

import json
import os
import shutil
import tempfile
import unittest

from judge.scoring import (calculate_penalty, calculate_submission_score,
                           classify_problem_difficulty, is_visible_on_scoreboard,
                           rank_leaderboard)
from judge.storage import (create_backup, empty_state, export_results_csv, load_state,
                           restore_backup, save_state)

from .concolic_helper import run_concrete


class ConcolicTestCase(unittest.TestCase):
    def explore(self, func, iterations):
        seen = []
        for args, expected, note in iterations:
            with self.subTest(args=args, note=note):
                outcome, trace = run_concrete(func, *args)
                self.assertEqual(outcome, expected)
                self.assertNotIn(trace, seen, "iteration did not reach a new path")
                seen.append(trace)
        return seen


class TestConcolicScoring(ConcolicTestCase):
    def test_calculate_submission_score(self):
        self.explore(calculate_submission_score, [
            (("AC", 3, 3, 90), 90.0, "V in VV, T>0, 0<=P<=T, M>0, V!=CE, V==AC, P==T -> negate P==T"),
            (("AC", 2, 3, 90), "ValueError", "... V==AC, P!=T -> negate V==AC"),
            (("WA", 2, 3, 90), 60.0, "... V!=AC -> negate V!=CE"),
            (("CE", 2, 3, 90), 0.0, "... V==CE -> negate M>0"),
            (("CE", 2, 3, 0), "ValueError", "M<=0 -> negate 0<=P<=T"),
            (("CE", 4, 3, 90), "ValueError", "P>T -> negate T>0"),
            (("CE", 0, 0, 90), "ValueError", "T<=0 -> negate V in VV"),
            (("XX", 0, 1, 90), "ValueError", "V not in VV -> all constraints negated, stop"),
        ])

    def test_calculate_penalty(self):
        self.explore(calculate_penalty, [
            ((["WA", "AC"], 30, 120, 20), 50, "D>0, W>=0, L0!=AC, L0!=CE, L1==AC, 0<=S<=D -> negate L0!=CE"),
            ((["CE", "AC"], 30, 120, 20), 30, "L0==CE, L1==AC -> negate L1==AC"),
            ((["CE", "WA"], 30, 120, 20), 0, "L1!=AC, loop ends -> negate loop entry (len>0)"),
            (([], 30, 120, 20), 0, "len(L)==0 -> negate L0!=AC (first item is AC)"),
            ((["AC"], 30, 120, 20), 30, "L0==AC, 0<=S<=D -> negate S<=D"),
            ((["AC"], 130, 120, 20), "ValueError", "S>D -> negate W>=0"),
            ((["AC"], 30, 120, -5), "ValueError", "W<0 -> negate D>0"),
            ((["AC"], 30, 0, 20), "ValueError", "D<=0 -> stop"),
        ])

    def test_rank_leaderboard(self):
        self.explore(rank_leaderboard, [
            (([{"team": "A", "solved": 2, "penalty": 9}, {"team": "B", "solved": 1, "penalty": 4}],),
             [{"team": "A", "solved": 2, "penalty": 9, "rank": 1},
              {"team": "B", "solved": 1, "penalty": 4, "rank": 2}],
             "n=2, valid, key0!=key1 -> negate key0!=key1"),
            (([{"team": "A", "solved": 2, "penalty": 9}, {"team": "B", "solved": 2, "penalty": 9}],),
             [{"team": "A", "solved": 2, "penalty": 9, "rank": 1},
              {"team": "B", "solved": 2, "penalty": 9, "rank": 1}],
             "key0==key1 -> negate n>1"),
            (([{"team": "A", "solved": 2, "penalty": 9}],),
             [{"team": "A", "solved": 2, "penalty": 9, "rank": 1}], "n=1 -> negate values>=0"),
            (([{"team": "A", "solved": 2, "penalty": -9}],), "ValueError", "penalty<0 -> negate keys present"),
            (([{"team": "A", "solved": 2}],), "ValueError", "key missing -> negate n>0"),
            (([],), [], "n=0 -> stop"),
        ])

    def test_is_visible_on_scoreboard(self):
        self.explore(is_visible_on_scoreboard, [
            ((100, 180, 30, "contestant", False), True, "valid, R not staff, not Pub, F!=0, m<D-F -> negate m<D-F"),
            ((160, 180, 30, "contestant", False), False, "m>=D-F -> negate F!=0"),
            ((160, 180, 0, "contestant", False), True, "F==0 -> negate not Pub"),
            ((160, 180, 30, "contestant", True), True, "Pub -> negate R not staff"),
            ((160, 180, 30, "judge", False), True, "R staff -> negate 0<=m<=D"),
            ((200, 180, 30, "judge", False), "ValueError", "m>D -> negate 0<=F<=D"),
            ((100, 180, 200, "judge", False), "ValueError", "F>D -> negate D>0"),
            ((0, 0, 0, "judge", False), "ValueError", "D<=0 -> stop"),
        ])

    def test_classify_problem_difficulty(self):
        self.explore(classify_problem_difficulty, [
            ((2, 10, 2, 8), "Hard", "valid, N!=0, S/T<0.40, S>0 -> negate S>0"),
            ((2, 10, 0, 8), "Unsolved", "S==0 -> negate S/T<0.40"),
            ((5, 10, 4, 8), "Medium", "0.40<=S/T<0.75 -> negate S/T<0.75"),
            ((7, 10, 6, 8), "Easy", "S/T>=0.75 -> negate N!=0"),
            ((0, 0, 0, 8), "Unattempted", "N==0 -> negate S<=A"),
            ((1, 10, 2, 8), "ValueError", "S>A -> negate A<=N"),
            ((11, 10, 2, 8), "ValueError", "A>N -> negate counts>=0"),
            ((-1, 10, 2, 8), "ValueError", "A<0 -> negate T>0"),
            ((1, 10, 1, 0), "ValueError", "T<=0 -> stop"),
        ])


class TestConcolicStorage(ConcolicTestCase):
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

    def test_save_state(self):
        outcome, _ = run_concrete(save_state, empty_state(), self.p("x.json"))
        self.assertIsInstance(outcome, int)
        self.explore(save_state, [
            ((empty_state(), self.p("n", "a.json")), outcome, "Dct, Str, K, Dir -> negate Dir"),
            ((empty_state(), self.p("b.json")), outcome, "not Dir -> negate K"),
            (({"users": {}}, self.p("c.json")), "ValueError", "not K -> negate Str"),
            ((empty_state(), self.p("c.txt")), "ValueError", "not Str -> negate Dct"),
            (([], self.p("c.json")), "TypeError", "not Dct -> stop"),
        ])

    def test_load_state(self):
        good = self.p("good.json")
        save_state(empty_state(), good)
        self.explore(load_state, [
            ((good,), empty_state(), "X, not B, J, Dct, Ver, all K -> negate all K"),
            ((self.write("k.json", json.dumps({"version": 1, "data": {}})),), empty_state(),
             "some K missing -> negate Ver"),
            ((self.write("v.json", '{"version": 5, "data": {}}'),), "StorageError", "not Ver -> negate Dct"),
            ((self.write("d.json", "[]"),), "StorageError", "not Dct -> negate J"),
            ((self.write("j.json", "{{"),), "StorageError", "not J -> negate not B"),
            ((self.write("b.json", ""),), empty_state(), "B -> negate X"),
            ((self.p("none.json"),), empty_state(), "not X -> stop"),
        ])

    def test_export_results_csv(self):
        row = {"rank": 1, "team": "A", "solved": 1, "penalty": 1, "points": 1}
        self.explore(export_results_csv, [
            (([row], self.p("o", "r.csv"), True), 1, "Csv, Lst, n=1, Cols, Dir, H -> negate H"),
            (([row], self.p("r2.csv"), False), 1, "not H, not Dir -> negate n>=1"),
            (([], self.p("r3.csv"), True), 0, "n=0 -> negate Cols"),
            (([{"rank": 1}], self.p("r4.csv"), True), "ValueError", "not Cols -> negate Lst"),
            (("rows", self.p("r5.csv"), True), "TypeError", "not Lst -> negate Csv"),
            (([], self.p("r6.txt"), True), "ValueError", "not Csv -> stop"),
        ])

    def test_create_backup_and_restore(self):
        data = self.p("d.json")
        save_state(empty_state(), data)
        first = os.path.join(self.p("b"), "judge_backup_1.json")
        second = os.path.join(self.p("b"), "judge_backup_2.json")
        self.explore(create_backup, [
            ((data, self.p("b"), 1, "1"), first, "X, I, Ts, folder missing, k<=Mx -> negate k<=Mx"),
            ((data, self.p("b"), 1, "2"), second, "folder exists, k>Mx (1 deletion) -> negate Ts"),
            ((data, self.p("b"), 1, "x"), "ValueError", "not Ts -> negate I"),
            ((data, self.p("b"), 0, "1"), "ValueError", "not I -> negate X"),
            ((self.p("no.json"), self.p("b"), 1, "1"), "StorageError", "not X -> stop"),
        ])
        self.explore(restore_backup, [
            ((second, data), data, "X, V -> negate V"),
            ((self.write("bad.json", "{"), data), "StorageError", "not V -> negate X"),
            ((self.p("no.json"), data), "StorageError", "not X -> stop"),
        ])


if __name__ == "__main__":
    unittest.main()