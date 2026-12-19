# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


BAD_CASES = [None, "x", {}, 5, (), [1], [{"id": 1}], [case(0)], [case(-1)], [case(True)], [case("1")], [case(1), case(1)],
             [case(1, 5, "1")], [case(1, "1", 5)], [case(1, "1", "1", 1)]]


class TestAddCategories(unittest.TestCase):
    def test_add_to_empty_list(self):
        self.assertEqual(add_test_case([], "1 2", "3"), (True, [case(1, "1 2", "3", False)]))

    def test_hidden_defaults_to_false(self):
        ok, result = add_test_case([], "a", "b")
        self.assertFalse(result[0]["hidden"])

    def test_add_hidden_case(self):
        self.assertEqual(add_test_case([], "a", "b", True), (True, [case(1, "a", "b", True)]))

    def test_add_sample_case_explicit(self):
        self.assertEqual(add_test_case([], "a", "b", False), (True, [case(1, "a", "b", False)]))

    def test_add_to_one_case_gets_id_2(self):
        ok, result = add_test_case([case(1)], "x", "y")
        self.assertEqual([c["id"] for c in result], [1, 2])

    def test_add_to_many_cases_gets_next_id(self):
        ok, result = add_test_case([case(1), case(2), case(3)], "x", "y")
        self.assertEqual(result[-1]["id"], 4)

    def test_add_after_gap_in_ids(self):
        ok, result = add_test_case([case(1), case(5)], "x", "y")
        self.assertEqual(result[-1]["id"], 6)

    def test_add_when_ids_are_unordered(self):
        ok, result = add_test_case([case(7), case(2)], "x", "y")
        self.assertEqual(result[-1]["id"], 8)

    def test_existing_cases_kept_unchanged(self):
        old = [case(1, "a", "b", True), case(2, "c", "d", False)]
        ok, result = add_test_case(old, "e", "f")
        self.assertEqual(result[:2], old)

    def test_original_list_not_modified(self):
        old = [case(1)]
        add_test_case(old, "x", "y")
        self.assertEqual(old, [case(1)])

    def test_empty_input_allowed(self):
        self.assertEqual(add_test_case([], "", "out"), (True, [case(1, "", "out", False)]))

    def test_multiline_input_allowed(self):
        self.assertTrue(add_test_case([], "1\n2\n3", "6")[0])

    def test_unicode_text_allowed(self):
        self.assertTrue(add_test_case([], "é", "ü")[0])

    def test_input_not_a_string(self):
        for value in (None, 5, 1.5, [], {}, True):
            with self.subTest(value=value):
                self.assertEqual(add_test_case([], value, "x"), (False, "Invalid input"))

    def test_expected_blank(self):
        for value in ("", " ", "   ", "\n", "\t"):
            with self.subTest(value=value):
                self.assertEqual(add_test_case([], "1", value), (False, "Invalid expected output"))

    def test_expected_not_a_string(self):
        for value in (None, 5, [], {}, False):
            with self.subTest(value=value):
                self.assertEqual(add_test_case([], "1", value), (False, "Invalid expected output"))

    def test_hidden_not_a_bool(self):
        for value in (1, 0, "yes", None, [], 1.0):
            with self.subTest(value=value):
                self.assertEqual(add_test_case([], "1", "2", value), (False, "Invalid hidden flag"))

    def test_add_with_invalid_cases(self):
        for value in BAD_CASES:
            with self.subTest(value=value):
                self.assertEqual(add_test_case(value, "1", "2"), (False, "Invalid cases"))


class TestRemoveCategories(unittest.TestCase):
    def setUp(self):
        self.cases = [case(1), case(2, "a", "b", True), case(3)]

    def test_remove_first(self):
        self.assertEqual(remove_test_case(self.cases, 1)[1], [case(2, "a", "b", True), case(3)])

    def test_remove_middle(self):
        self.assertEqual(remove_test_case(self.cases, 2)[1], [case(1), case(3)])

    def test_remove_last(self):
        self.assertEqual(remove_test_case(self.cases, 3)[1], [case(1), case(2, "a", "b", True)])

    def test_remove_only_case(self):
        self.assertEqual(remove_test_case([case(1)], 1), (True, []))

    def test_remove_missing_id(self):
        self.assertEqual(remove_test_case(self.cases, 9), (False, "Test case not found"))

    def test_remove_from_empty_list(self):
        self.assertEqual(remove_test_case([], 1), (False, "Test case not found"))

    def test_remove_id_not_an_int(self):
        for value in ("1", None, 1.0, [], True, False):
            with self.subTest(value=value):
                self.assertEqual(remove_test_case(self.cases, value), (False, "Invalid id"))

    def test_remove_id_not_positive(self):
        for value in (0, -1, -100):
            with self.subTest(value=value):
                self.assertEqual(remove_test_case(self.cases, value), (False, "Invalid id"))

    def test_original_not_modified(self):
        remove_test_case(self.cases, 2)
        self.assertEqual(len(self.cases), 3)

    def test_ids_are_not_renumbered(self):
        ok, result = remove_test_case(self.cases, 1)
        self.assertEqual([c["id"] for c in result], [2, 3])

    def test_remove_with_invalid_cases(self):
        for value in BAD_CASES:
            with self.subTest(value=value):
                self.assertEqual(remove_test_case(value, 1), (False, "Invalid cases"))


class TestGetCategories(unittest.TestCase):
    def setUp(self):
        self.cases = [case(1), case(2, "a", "b", True), case(3), case(4, "c", "d", True)]

    def test_admin_sees_all(self):
        self.assertEqual(get_test_cases(self.cases, "admin"), (True, self.cases))

    def test_participant_sees_only_samples(self):
        self.assertEqual(get_test_cases(self.cases, "participant"), (True, [case(1), case(3)]))

    def test_participant_with_only_hidden_cases(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True)], "participant"), (True, []))

    def test_participant_with_only_samples(self):
        self.assertEqual(get_test_cases([case(1), case(2)], "participant"), (True, [case(1), case(2)]))

    def test_admin_on_empty_list(self):
        self.assertEqual(get_test_cases([], "admin"), (True, []))

    def test_participant_on_empty_list(self):
        self.assertEqual(get_test_cases([], "participant"), (True, []))

    def test_invalid_role(self):
        for value in ("Admin", "ADMIN", "", " admin", "judge", None, 5, ["admin"]):
            with self.subTest(value=value):
                self.assertEqual(get_test_cases(self.cases, value), (False, "Invalid role"))

    def test_invalid_cases(self):
        for value in BAD_CASES:
            with self.subTest(value=value):
                self.assertEqual(get_test_cases(value, "admin"), (False, "Invalid cases"))

    def test_result_is_a_copy(self):
        ok, result = get_test_cases(self.cases, "admin")
        result[0]["input"] = "changed"
        self.assertEqual(self.cases[0]["input"], "1")

    def test_order_is_kept(self):
        ok, result = get_test_cases(self.cases, "admin")
        self.assertEqual([c["id"] for c in result], [1, 2, 3, 4])


if __name__ == "__main__":
    unittest.main()
