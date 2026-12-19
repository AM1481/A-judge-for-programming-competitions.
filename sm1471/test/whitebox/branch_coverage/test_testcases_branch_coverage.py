# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


class TestValidCasesBranches(unittest.TestCase):
    def test_list_check_true(self):
        self.assertEqual(get_test_cases(None, "admin"), (False, "Invalid cases"))

    def test_list_check_false_and_empty_loop(self):
        self.assertEqual(get_test_cases([], "admin"), (True, []))

    def test_loop_runs_once(self):
        self.assertEqual(get_test_cases([case(1)], "admin"), (True, [case(1)]))

    def test_loop_runs_many_times(self):
        self.assertEqual(len(get_test_cases([case(1), case(2), case(3)], "admin")[1]), 3)

    def test_dict_check_true(self):
        self.assertEqual(get_test_cases([None], "admin"), (False, "Invalid cases"))

    def test_key_check_true(self):
        self.assertEqual(get_test_cases([{"id": 1, "input": "a"}], "admin"), (False, "Invalid cases"))

    def test_dict_and_key_check_false(self):
        self.assertTrue(get_test_cases([case(1)], "admin")[0])

    def test_id_check_true(self):
        self.assertEqual(get_test_cases([case("1")], "admin"), (False, "Invalid cases"))

    def test_id_check_false(self):
        self.assertTrue(get_test_cases([case(5)], "admin")[0])

    def test_field_check_true(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", "no")], "admin"), (False, "Invalid cases"))

    def test_field_check_false(self):
        self.assertTrue(get_test_cases([case(1, "a", "b", True)], "admin")[0])

    def test_duplicate_id_branch(self):
        self.assertEqual(get_test_cases([case(2), case(2)], "admin"), (False, "Invalid cases"))


class TestAddBranches(unittest.TestCase):
    def test_cases_invalid_true(self):
        self.assertEqual(add_test_case(7, "a", "b"), (False, "Invalid cases"))

    def test_cases_invalid_false(self):
        self.assertTrue(add_test_case([], "a", "b")[0])

    def test_input_check_true(self):
        self.assertEqual(add_test_case([], None, "b"), (False, "Invalid input"))

    def test_input_check_false(self):
        self.assertTrue(add_test_case([], "", "b")[0])

    def test_expected_check_true_not_string(self):
        self.assertEqual(add_test_case([], "a", None), (False, "Invalid expected output"))

    def test_expected_check_true_blank(self):
        self.assertEqual(add_test_case([], "a", "  "), (False, "Invalid expected output"))

    def test_expected_check_false(self):
        self.assertTrue(add_test_case([], "a", "b")[0])

    def test_hidden_check_true(self):
        self.assertEqual(add_test_case([], "a", "b", 1), (False, "Invalid hidden flag"))

    def test_hidden_check_false(self):
        self.assertTrue(add_test_case([], "a", "b", True)[0])

    def test_max_default_for_empty(self):
        self.assertEqual(add_test_case([], "a", "b")[1][0]["id"], 1)

    def test_max_of_existing(self):
        self.assertEqual(add_test_case([case(3), case(1)], "a", "b")[1][-1]["id"], 4)


class TestRemoveBranches(unittest.TestCase):
    def test_invalid_cases_true(self):
        self.assertEqual(remove_test_case("x", 1), (False, "Invalid cases"))

    def test_invalid_cases_false(self):
        self.assertTrue(remove_test_case([case(1)], 1)[0])

    def test_id_check_true_not_int(self):
        self.assertEqual(remove_test_case([case(1)], "1"), (False, "Invalid id"))

    def test_id_check_true_bool(self):
        self.assertEqual(remove_test_case([case(1)], True), (False, "Invalid id"))

    def test_id_check_true_not_positive(self):
        self.assertEqual(remove_test_case([case(1)], 0), (False, "Invalid id"))

    def test_id_check_false(self):
        self.assertTrue(remove_test_case([case(1)], 1)[0])

    def test_not_found_true(self):
        self.assertEqual(remove_test_case([case(1)], 9), (False, "Test case not found"))

    def test_not_found_false(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 2), (True, [case(1)]))

    def test_filter_keeps_other_cases(self):
        self.assertEqual(remove_test_case([case(1), case(2), case(3)], 2)[1], [case(1), case(3)])


class TestGetBranches(unittest.TestCase):
    def test_role_invalid_true(self):
        self.assertEqual(get_test_cases([], "x"), (False, "Invalid role"))

    def test_role_invalid_false(self):
        self.assertTrue(get_test_cases([], "participant")[0])

    def test_admin_true(self):
        self.assertEqual(len(get_test_cases([case(1), case(2, "a", "b", True)], "admin")[1]), 2)

    def test_admin_false_participant_path(self):
        self.assertEqual(len(get_test_cases([case(1), case(2, "a", "b", True)], "participant")[1]), 1)

    def test_participant_filter_keeps_sample(self):
        self.assertEqual(get_test_cases([case(1)], "participant"), (True, [case(1)]))

    def test_participant_filter_drops_hidden(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True)], "participant"), (True, []))


if __name__ == "__main__":
    unittest.main()
