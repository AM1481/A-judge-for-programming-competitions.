# Black-box testing, technique: random testing
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import random
import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


MESSAGES = {"Invalid cases", "Invalid input", "Invalid expected output", "Invalid hidden flag", "Invalid id",
            "Test case not found", "Invalid role"}


def random_text(rng, allow_blank=True):
    letters = "ab 1\n"
    text = "".join(rng.choice(letters) for _ in range(rng.randint(0 if allow_blank else 1, 8)))
    if not allow_blank and not text.strip():
        text = "x" + text
    return text


class TestRandomOperations(unittest.TestCase):
    def test_ids_are_1_to_n_after_random_adds(self):
        rng = random.Random(1401)
        for _ in range(200):
            cases = []
            n = rng.randint(0, 12)
            for _ in range(n):
                ok, cases = add_test_case(cases, random_text(rng), random_text(rng, False), rng.random() < 0.5)
                self.assertTrue(ok)
            self.assertEqual([c["id"] for c in cases], list(range(1, n + 1)))

    def test_add_then_remove_keeps_ids_unique(self):
        rng = random.Random(1402)
        for _ in range(200):
            cases = []
            for _ in range(rng.randint(1, 30)):
                if cases and rng.random() < 0.4:
                    target = rng.choice(cases)["id"]
                    before = len(cases)
                    ok, cases = remove_test_case(cases, target)
                    self.assertTrue(ok)
                    self.assertEqual(len(cases), before - 1)
                    self.assertNotIn(target, [c["id"] for c in cases])
                else:
                    ok, cases = add_test_case(cases, random_text(rng), random_text(rng, False), rng.random() < 0.5)
                    self.assertTrue(ok)
                ids = [c["id"] for c in cases]
                self.assertEqual(len(ids), len(set(ids)))

    def test_new_id_is_always_above_all_existing(self):
        rng = random.Random(1403)
        for _ in range(200):
            cases = []
            for _ in range(rng.randint(1, 25)):
                before = max([c["id"] for c in cases], default=0)
                if cases and rng.random() < 0.3:
                    ok, cases = remove_test_case(cases, rng.choice(cases)["id"])
                else:
                    ok, cases = add_test_case(cases, "i", "o", rng.random() < 0.5)
                    self.assertEqual(cases[-1]["id"], before + 1)

    def test_participant_view_never_contains_hidden(self):
        rng = random.Random(1404)
        for _ in range(300):
            cases = []
            for _ in range(rng.randint(0, 15)):
                ok, cases = add_test_case(cases, "i", "o", rng.random() < 0.5)
            ok, view = get_test_cases(cases, "participant")
            self.assertTrue(all(not c["hidden"] for c in view))
            self.assertEqual(len(view), sum(1 for c in cases if not c["hidden"]))

    def test_admin_view_equals_all_cases(self):
        rng = random.Random(1405)
        for _ in range(300):
            cases = []
            for _ in range(rng.randint(0, 15)):
                ok, cases = add_test_case(cases, "i", "o", rng.random() < 0.5)
            self.assertEqual(get_test_cases(cases, "admin"), (True, cases))

    def test_hidden_plus_visible_equals_total(self):
        rng = random.Random(1406)
        for _ in range(200):
            cases = []
            for _ in range(rng.randint(0, 20)):
                ok, cases = add_test_case(cases, "i", "o", rng.random() < 0.5)
            visible = len(get_test_cases(cases, "participant")[1])
            hidden = sum(1 for c in cases if c["hidden"])
            self.assertEqual(visible + hidden, len(cases))

    def test_inputs_are_never_modified(self):
        rng = random.Random(1407)
        for _ in range(200):
            cases = []
            for _ in range(rng.randint(0, 10)):
                ok, cases = add_test_case(cases, random_text(rng), "o", rng.random() < 0.5)
            snapshot = [dict(c) for c in cases]
            add_test_case(cases, "i", "o")
            if cases:
                remove_test_case(cases, cases[0]["id"])
            get_test_cases(cases, "participant")
            self.assertEqual(cases, snapshot)

    def test_random_garbage_gives_known_error(self):
        rng = random.Random(1408)
        junk = [None, 0, -3, 7, 2.5, "", "abc", [], [1], {}, {"id": 1}, True, (1, 2)]
        for _ in range(500):
            result = add_test_case(rng.choice(junk), rng.choice(junk), rng.choice(junk), rng.choice(junk))
            self.assertFalse(result[0])
            self.assertIn(result[1], MESSAGES)
            result = remove_test_case(rng.choice(junk), rng.choice(junk))
            self.assertFalse(result[0])
            self.assertIn(result[1], MESSAGES)
            result = get_test_cases(rng.choice(junk), rng.choice(junk))
            self.assertFalse(result[0])
            self.assertIn(result[1], MESSAGES)

    def test_random_bad_hidden_and_bad_elements(self):
        rng = random.Random(1410)
        bad_flags = [1, 0, "yes", None, 2.5, [], {}]
        bad_cases = [[1], [None], [{"id": 1}], [case(0)], [case(2), case(2)], [case(1, 5)], [case("1")]]
        for _ in range(200):
            self.assertEqual(add_test_case([], "i", "o", rng.choice(bad_flags)), (False, "Invalid hidden flag"))
            self.assertEqual(add_test_case(rng.choice(bad_cases), "i", "o"), (False, "Invalid cases"))
            self.assertEqual(remove_test_case(rng.choice(bad_cases), 1), (False, "Invalid cases"))
            self.assertEqual(get_test_cases(rng.choice(bad_cases), "admin"), (False, "Invalid cases"))

    def test_remove_every_case_one_by_one(self):
        rng = random.Random(1409)
        for _ in range(100):
            cases = []
            for _ in range(rng.randint(1, 15)):
                ok, cases = add_test_case(cases, "i", "o", rng.random() < 0.5)
            ids = [c["id"] for c in cases]
            rng.shuffle(ids)
            for target in ids:
                ok, cases = remove_test_case(cases, target)
                self.assertTrue(ok)
            self.assertEqual(cases, [])


if __name__ == "__main__":
    unittest.main()
