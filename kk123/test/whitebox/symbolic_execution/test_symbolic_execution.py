"""WHITE-BOX TESTING - Symbolic Execution (research component, Member D).

How symbolic execution was performed (full trees in docs/symbolic_execution.md):
  1. Every input is replaced by a SYMBOL (e.g. verdict = V, passed = P ...).
  2. The code is "executed" with symbols: at each decision B# the execution
     forks into a True branch and a False branch, giving a SYMBOLIC EXECUTION TREE.
  3. Each leaf (path) has a PATH CONDITION (PC): the conjunction of the branch
     conditions taken to reach it. Infeasible PCs (unsatisfiable) are pruned.
  4. Each feasible PC is SOLVED by hand to get one concrete input - that input
     becomes the test case, and the leaf's symbolic output is the expected result.

Each row below = one leaf of the tree: (path id, PC as a Python predicate,
concrete solution, expected output). Every test checks two things:
  (a) the solved input satisfies ITS OWN PC and no other PC (paths are disjoint),
  (b) running the real code on that input gives the expected symbolic output.
Loops are unrolled to at most 2 iterations (bounded symbolic execution).
"""

import json
import os
import shutil
import tempfile
import unittest

from judge.scoring import (VALID_VERDICTS, calculate_penalty, calculate_submission_score,
                           classify_problem_difficulty, is_visible_on_scoreboard,
                           rank_leaderboard)
from judge.storage import (REQUIRED_KEYS, StorageError, create_backup, empty_state,
                           export_results_csv, load_state, restore_backup, save_state)

VV = VALID_VERDICTS

# --- calculate_submission_score(V, P, T, M) ---------------------------------
SCORE_PATHS = [
    ("P1", lambda V, P, T, M: V not in VV, ("OK", 1, 2, 10), ValueError),
    ("P2", lambda V, P, T, M: V in VV and T <= 0, ("WA", 0, 0, 10), ValueError),
    ("P3", lambda V, P, T, M: V in VV and T > 0 and (P < 0 or P > T), ("WA", 3, 2, 10), ValueError),
    ("P4", lambda V, P, T, M: V in VV and T > 0 and 0 <= P <= T and M <= 0, ("WA", 1, 2, 0), ValueError),
    ("P5", lambda V, P, T, M: V == "CE" and T > 0 and 0 <= P <= T and M > 0, ("CE", 1, 2, 10), 0.0),
    ("P6", lambda V, P, T, M: V == "AC" and T > 0 and 0 <= P <= T and M > 0 and P != T,
     ("AC", 1, 2, 10), ValueError),
    ("P7", lambda V, P, T, M: V == "AC" and T > 0 and P == T and M > 0, ("AC", 2, 2, 10), 10.0),
    ("P8", lambda V, P, T, M: V in ("WA", "TLE", "RE") and T > 0 and 0 <= P <= T and M > 0,
     ("TLE", 1, 2, 10), 5.0),
]

# --- calculate_penalty(L, S, D, W) with len(L) <= 2 -------------------------
PENALTY_PATHS = [
    ("P1", lambda L, S, D, W: D <= 0, (["AC"], 0, 0, 20), ValueError),
    ("P2", lambda L, S, D, W: D > 0 and W < 0, (["AC"], 0, 60, -1), ValueError),
    ("P3", lambda L, S, D, W: D > 0 and W >= 0 and len(L) == 0, ([], 10, 60, 20), 0),
    ("P4", lambda L, S, D, W: D > 0 and W >= 0 and len(L) >= 1 and L[0] == "AC" and (S < 0 or S > D),
     (["AC"], 70, 60, 20), ValueError),
    ("P5", lambda L, S, D, W: D > 0 and W >= 0 and len(L) >= 1 and L[0] == "AC" and 0 <= S <= D,
     (["AC"], 10, 60, 20), 10),
    ("P6", lambda L, S, D, W: D > 0 and W >= 0 and L == ["CE"], (["CE"], 10, 60, 20), 0),
    ("P7", lambda L, S, D, W: D > 0 and W >= 0 and len(L) == 1 and L[0] not in ("AC", "CE"),
     (["WA"], 10, 60, 20), 0),
    ("P8", lambda L, S, D, W: D > 0 and W >= 0 and len(L) == 2 and L[0] not in ("AC", "CE")
     and L[1] == "AC" and 0 <= S <= D, (["WA", "AC"], 10, 60, 20), 30),
    ("P9", lambda L, S, D, W: D > 0 and W >= 0 and len(L) == 2 and L[0] == "CE"
     and L[1] == "AC" and 0 <= S <= D, (["CE", "AC"], 10, 60, 20), 10),
]

# --- rank_leaderboard(E) with len(E) <= 2 -----------------------------------
def _valid(e):
    return "team" in e and "solved" in e and "penalty" in e

RANK_PATHS = [
    ("P1", lambda E: len(E) == 0, ([],), []),
    ("P2", lambda E: len(E) >= 1 and not _valid(E[0]), ([{"team": "A"}],), ValueError),
    ("P3", lambda E: len(E) >= 1 and _valid(E[0]) and (E[0]["solved"] < 0 or E[0]["penalty"] < 0),
     ([{"team": "A", "solved": -1, "penalty": 0}],), ValueError),
    ("P4", lambda E: len(E) == 1 and _valid(E[0]) and E[0]["solved"] >= 0 and E[0]["penalty"] >= 0,
     ([{"team": "A", "solved": 1, "penalty": 5}],), [{"team": "A", "solved": 1, "penalty": 5, "rank": 1}]),
    ("P5", lambda E: len(E) == 2 and all(_valid(e) and e["solved"] >= 0 and e["penalty"] >= 0 for e in E)
     and (E[0]["solved"], E[0]["penalty"]) != (E[1]["solved"], E[1]["penalty"]),
     ([{"team": "A", "solved": 1, "penalty": 5}, {"team": "B", "solved": 2, "penalty": 9}],),
     [{"team": "B", "solved": 2, "penalty": 9, "rank": 1}, {"team": "A", "solved": 1, "penalty": 5, "rank": 2}]),
    ("P6", lambda E: len(E) == 2 and all(_valid(e) and e["solved"] >= 0 and e["penalty"] >= 0 for e in E)
     and (E[0]["solved"], E[0]["penalty"]) == (E[1]["solved"], E[1]["penalty"]),
     ([{"team": "B", "solved": 1, "penalty": 5}, {"team": "A", "solved": 1, "penalty": 5}],),
     [{"team": "A", "solved": 1, "penalty": 5, "rank": 1}, {"team": "B", "solved": 1, "penalty": 5, "rank": 1}]),
]

# --- is_visible_on_scoreboard(m, D, F, R, Pub) ------------------------------
def _ok(m, D, F):
    return D > 0 and 0 <= F <= D and 0 <= m <= D

STAFF = ("admin", "judge")
VISIBLE_PATHS = [
    ("P1", lambda m, D, F, R, Pub: D <= 0, (0, 0, 0, "admin", False), ValueError),
    ("P2", lambda m, D, F, R, Pub: D > 0 and (F < 0 or F > D), (0, 60, 70, "admin", False), ValueError),
    ("P3", lambda m, D, F, R, Pub: D > 0 and 0 <= F <= D and (m < 0 or m > D), (61, 60, 10, "admin", False), ValueError),
    ("P4", lambda m, D, F, R, Pub: _ok(m, D, F) and R in STAFF, (55, 60, 10, "admin", False), True),
    ("P5", lambda m, D, F, R, Pub: _ok(m, D, F) and R not in STAFF and Pub, (55, 60, 10, "contestant", True), True),
    ("P6", lambda m, D, F, R, Pub: _ok(m, D, F) and R not in STAFF and not Pub and F == 0,
     (55, 60, 0, "contestant", False), True),
    ("P7", lambda m, D, F, R, Pub: _ok(m, D, F) and R not in STAFF and not Pub and F != 0 and m < D - F,
     (49, 60, 10, "contestant", False), True),
    ("P8", lambda m, D, F, R, Pub: _ok(m, D, F) and R not in STAFF and not Pub and F != 0 and m >= D - F,
     (50, 60, 10, "contestant", False), False),
]

# --- classify_problem_difficulty(A, N, S, T) --------------------------------
def _valid_counts(A, N, S, T):
    return T > 0 and A >= 0 and N >= 0 and S >= 0 and A <= N and S <= T and S <= A

DIFFICULTY_PATHS = [
    ("P1", lambda A, N, S, T: T <= 0, (0, 0, 0, 0), ValueError),
    ("P2", lambda A, N, S, T: T > 0 and (A < 0 or N < 0 or S < 0), (0, -1, 0, 4), ValueError),
    ("P3", lambda A, N, S, T: T > 0 and A >= 0 and N >= 0 and S >= 0 and A > N, (3, 2, 0, 4), ValueError),
    ("P4", lambda A, N, S, T: T > 0 and 0 <= A <= N and N >= 0 and S >= 0 and (S > T or S > A),
     (1, 2, 2, 4), ValueError),
    ("P5", lambda A, N, S, T: _valid_counts(A, N, S, T) and N == 0, (0, 0, 0, 4), "Unattempted"),
    ("P6", lambda A, N, S, T: _valid_counts(A, N, S, T) and N != 0 and S / T >= 0.75, (3, 5, 3, 4), "Easy"),
    ("P7", lambda A, N, S, T: _valid_counts(A, N, S, T) and N != 0 and 0.40 <= S / T < 0.75,
     (2, 5, 2, 4), "Medium"),
    ("P8", lambda A, N, S, T: _valid_counts(A, N, S, T) and N != 0 and S / T < 0.40 and S > 0,
     (1, 5, 1, 4), "Hard"),
    ("P9", lambda A, N, S, T: _valid_counts(A, N, S, T) and N != 0 and S == 0, (0, 5, 0, 4), "Unsolved"),
]


def _add_path_tests(cls, prefix, func, paths):
    """Create one test method per symbolic path: test_<prefix>_<path id>."""
    for name, condition, args, expected in paths:
        def test(self, name=name, args=args, expected=expected):
            satisfied = [n for n, pc, _, _ in paths if pc(*args)]
            self.assertEqual(satisfied, [name], "input must satisfy only its own path condition")
            if isinstance(expected, type) and issubclass(expected, Exception):
                self.assertRaises(expected, func, *args)
            else:
                self.assertEqual(func(*args), expected)
        test.__doc__ = "%s %s: solved input %r -> %r" % (prefix, name, args, expected)
        setattr(cls, "test_%s_%s" % (prefix, name), test)


class TestSymbolicScoring(unittest.TestCase):
    pass


_add_path_tests(TestSymbolicScoring, "score", calculate_submission_score, SCORE_PATHS)
_add_path_tests(TestSymbolicScoring, "penalty", calculate_penalty, PENALTY_PATHS)
_add_path_tests(TestSymbolicScoring, "rank", rank_leaderboard, RANK_PATHS)
_add_path_tests(TestSymbolicScoring, "visible", is_visible_on_scoreboard, VISIBLE_PATHS)
_add_path_tests(TestSymbolicScoring, "difficulty", classify_problem_difficulty, DIFFICULTY_PATHS)


class TestSymbolicStorage(unittest.TestCase):
    """Storage functions depend on the FILE SYSTEM, so the symbols describe the
    environment as well as the arguments, e.g. for load_state:
        X = file exists, B = content is blank, J = content is valid JSON,
        Dct = payload and payload['data'] are dicts, Ver = version == 1,
        K = set of sections present.
    Each test sets up the environment that solves one path condition."""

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

    # save_state(St, Fp)
    def test_save_P1_not_Dct(self):
        """PC: not Dct -> TypeError"""
        self.assertRaises(TypeError, save_state, [], self.p("a.json"))

    def test_save_P2_Dct_not_Str(self):
        """PC: Dct and not Str -> ValueError"""
        self.assertRaises(ValueError, save_state, empty_state(), self.p("a.dat"))

    def test_save_P3_Dct_Str_not_K(self):
        """PC: Dct and Str and not K -> ValueError"""
        self.assertRaises(ValueError, save_state, {"users": {}}, self.p("a.json"))

    def test_save_P4_Dct_Str_K_Dir(self):
        """PC: Dct and Str and K and Dir -> folder created, len(text) > 0"""
        self.assertGreater(save_state(empty_state(), self.p("n", "a.json")), 0)
        self.assertTrue(os.path.isdir(self.p("n")))

    def test_save_P5_Dct_Str_K_not_Dir(self):
        """PC: Dct and Str and K and not Dir -> file written"""
        self.assertGreater(save_state(empty_state(), self.p("a.json")), 0)

    # load_state(Fp)
    def test_load_P1_not_X(self):
        """PC: not X -> empty_state()"""
        self.assertEqual(load_state(self.p("none.json")), empty_state())

    def test_load_P2_X_B(self):
        """PC: X and B -> empty_state()"""
        self.assertEqual(load_state(self.write("b.json", "  ")), empty_state())

    def test_load_P3_X_notB_notJ(self):
        """PC: X and not B and not J -> StorageError"""
        self.assertRaises(StorageError, load_state, self.write("j.json", "{x"))

    def test_load_P4_J_not_Dct(self):
        """PC: X and not B and J and not Dct -> StorageError"""
        self.assertRaises(StorageError, load_state, self.write("d.json", "[]"))

    def test_load_P5_Dct_not_Ver(self):
        """PC: ... and Dct and not Ver -> StorageError"""
        self.assertRaises(StorageError, load_state, self.write("v.json", '{"version": 2, "data": {}}'))

    def test_load_P6_Ver_K_full(self):
        """PC: ... and Ver and K == all sections -> data unchanged"""
        save_state(empty_state(), self.p("f.json"))
        self.assertEqual(load_state(self.p("f.json")), empty_state())

    def test_load_P7_Ver_K_partial(self):
        """PC: ... and Ver and K != all sections -> missing sections added"""
        data = load_state(self.write("k.json", json.dumps({"version": 1, "data": {"users": {"u": 1}}})))
        self.assertEqual(sorted(data), sorted(REQUIRED_KEYS))
        self.assertEqual(data["users"], {"u": 1})

    # export_results_csv(R, Fp, H)
    def test_csv_P1_not_Csv(self):
        """PC: not Csv -> ValueError"""
        self.assertRaises(ValueError, export_results_csv, [], self.p("r.txt"))

    def test_csv_P2_Csv_not_Lst(self):
        """PC: Csv and not Lst -> TypeError"""
        self.assertRaises(TypeError, export_results_csv, None, self.p("r.csv"))

    def test_csv_P3_Lst_not_Cols(self):
        """PC: Csv and Lst and n >= 1 and not Cols -> ValueError"""
        self.assertRaises(ValueError, export_results_csv, [{"rank": 1}], self.p("r.csv"))

    def test_csv_P4_n0_H(self):
        """PC: Csv and Lst and n == 0 and not Dir and H -> 0 (header only)"""
        self.assertEqual(export_results_csv([], self.p("r.csv"), True), 0)

    def test_csv_P5_n1_Dir_notH(self):
        """PC: Csv and Lst and n == 1 and Cols and Dir and not H -> 1"""
        row = {"rank": 1, "team": "A", "solved": 1, "penalty": 2, "points": 3}
        self.assertEqual(export_results_csv([row], self.p("o", "r.csv"), False), 1)
        with open(self.p("o", "r.csv")) as handle:
            self.assertEqual(handle.read().strip(), "1,A,1,2,3")

    # create_backup(Src, Dir, Mx, Ts)
    def test_backup_P1_not_X(self):
        """PC: not X -> StorageError"""
        self.assertRaises(StorageError, create_backup, self.p("no.json"), self.p("b"), 1, "1")

    def test_backup_P2_X_not_I(self):
        """PC: X and not I -> ValueError"""
        self.assertRaises(ValueError, create_backup, self.write("d.json", "{}"), self.p("b"), 0, "1")

    def test_backup_P3_I_not_Ts(self):
        """PC: X and I and not Ts -> ValueError"""
        self.assertRaises(ValueError, create_backup, self.write("d.json", "{}"), self.p("b"), 1, "t")

    def test_backup_P4_k_le_Mx(self):
        """PC: X and I and Ts and k <= Mx -> nothing deleted"""
        data = self.write("d.json", "{}")
        create_backup(data, self.p("b"), 2, "1")
        self.assertEqual(len(os.listdir(self.p("b"))), 1)

    def test_backup_P5_k_eq_Mx_plus_1(self):
        """PC: X and I and Ts and k == Mx + 1 -> loop runs once, oldest deleted"""
        data = self.write("d.json", "{}")
        create_backup(data, self.p("b"), 1, "1")
        create_backup(data, self.p("b"), 1, "2")
        self.assertEqual(os.listdir(self.p("b")), ["judge_backup_2.json"])

    # restore_backup(Bk, Tg)
    def test_restore_P1_not_X(self):
        """PC: not X -> StorageError"""
        self.assertRaises(StorageError, restore_backup, self.p("no.json"), self.p("t.json"))

    def test_restore_P2_X_not_V(self):
        """PC: X and not V -> StorageError"""
        self.assertRaises(StorageError, restore_backup, self.write("c.json", "{"), self.p("t.json"))

    def test_restore_P3_X_V(self):
        """PC: X and V -> target path returned"""
        save_state(empty_state(), self.p("g.json"))
        self.assertEqual(restore_backup(self.p("g.json"), self.p("t.json")), self.p("t.json"))


if __name__ == "__main__":
    unittest.main()