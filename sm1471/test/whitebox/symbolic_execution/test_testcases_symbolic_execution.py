# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


class TestValidCasesPaths(unittest.TestCase):
    def test_V1_cases_not_a_list(self):
        self.assertEqual(get_test_cases(("x",), "admin"), (False, "Invalid cases"))

    def test_V2_cases_is_empty_list(self):
        self.assertEqual(get_test_cases([], "admin"), (True, []))

    def test_V3_element_not_a_dict(self):
        self.assertEqual(get_test_cases([[1, 2]], "admin"), (False, "Invalid cases"))

    def test_V4_element_missing_a_key(self):
        self.assertEqual(get_test_cases([{"id": 1, "input": "a", "expected": "b"}], "admin"), (False, "Invalid cases"))

    def test_V5_id_not_an_int(self):
        self.assertEqual(get_test_cases([case(1.5)], "admin"), (False, "Invalid cases"))

    def test_V6_id_is_a_bool(self):
        self.assertEqual(get_test_cases([case(True)], "admin"), (False, "Invalid cases"))

    def test_V7_id_not_positive(self):
        self.assertEqual(get_test_cases([case(0)], "admin"), (False, "Invalid cases"))

    def test_V8_id_repeated(self):
        self.assertEqual(get_test_cases([case(3), case(3)], "admin"), (False, "Invalid cases"))

    def test_V9a_input_not_a_string(self):
        self.assertEqual(get_test_cases([case(1, 0)], "admin"), (False, "Invalid cases"))

    def test_V9b_expected_not_a_string(self):
        self.assertEqual(get_test_cases([case(1, "a", 0)], "admin"), (False, "Invalid cases"))

    def test_V9c_hidden_not_a_bool(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", None)], "admin"), (False, "Invalid cases"))

    def test_V10_all_elements_valid(self):
        self.assertTrue(get_test_cases([case(1), case(2), case(9)], "admin")[0])


class TestAddPaths(unittest.TestCase):
    def test_A1_cases_invalid(self):
        self.assertEqual(add_test_case(None, "a", "b"), (False, "Invalid cases"))

    def test_A2_input_not_a_string(self):
        self.assertEqual(add_test_case([], 3, "b"), (False, "Invalid input"))

    def test_A3_expected_not_a_string(self):
        self.assertEqual(add_test_case([], "a", 3), (False, "Invalid expected output"))

    def test_A4_expected_blank(self):
        self.assertEqual(add_test_case([], "a", "\t"), (False, "Invalid expected output"))

    def test_A5_hidden_not_a_bool(self):
        self.assertEqual(add_test_case([], "a", "b", "no"), (False, "Invalid hidden flag"))

    def test_A6_success_on_empty_list(self):
        self.assertEqual(add_test_case([], "a", "b"), (True, [case(1, "a", "b", False)]))

    def test_A7_success_on_existing_cases(self):
        self.assertEqual(add_test_case([case(4)], "a", "b", True), (True, [case(4), case(5, "a", "b", True)]))


class TestRemovePaths(unittest.TestCase):
    def test_B1_cases_invalid(self):
        self.assertEqual(remove_test_case({}, 1), (False, "Invalid cases"))

    def test_B2_id_not_an_int(self):
        self.assertEqual(remove_test_case([case(1)], "1"), (False, "Invalid id"))

    def test_B3_id_is_a_bool(self):
        self.assertEqual(remove_test_case([case(1)], True), (False, "Invalid id"))

    def test_B4_id_not_positive(self):
        self.assertEqual(remove_test_case([case(1)], 0), (False, "Invalid id"))

    def test_B5_id_not_found(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 5), (False, "Test case not found"))

    def test_B6_success(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 1), (True, [case(2)]))


class TestGetPaths(unittest.TestCase):
    def test_G1_cases_invalid(self):
        self.assertEqual(get_test_cases("x", "admin"), (False, "Invalid cases"))

    def test_G2_role_invalid(self):
        self.assertEqual(get_test_cases([], "root"), (False, "Invalid role"))

    def test_G3_admin_sees_all(self):
        cases = [case(1), case(2, "a", "b", True)]
        self.assertEqual(get_test_cases(cases, "admin"), (True, cases))

    def test_G4_participant_sees_samples_only(self):
        cases = [case(1), case(2, "a", "b", True)]
        self.assertEqual(get_test_cases(cases, "participant"), (True, [case(1)]))


class TestConcolicRuns(unittest.TestCase):
    def test_run_remove_1_not_found(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 7), (False, "Test case not found"))

    def test_run_remove_2_negated_last_condition(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 2), (True, [case(1)]))

    def test_run_remove_3_negated_id_check(self):
        self.assertEqual(remove_test_case([case(1), case(2)], -1), (False, "Invalid id"))

    def test_run_add_1_valid_start(self):
        self.assertEqual(add_test_case([case(2)], "x", "y"), (True, [case(2), case(3, "x", "y", False)]))

    def test_run_add_2_negated_hidden_check(self):
        self.assertEqual(add_test_case([case(2)], "x", "y", 5), (False, "Invalid hidden flag"))

    def test_run_add_3_negated_expected_blank(self):
        self.assertEqual(add_test_case([case(2)], "x", ""), (False, "Invalid expected output"))

    def test_run_get_1_participant(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True), case(2)], "participant"), (True, [case(2)]))

    def test_run_get_2_negated_role_check(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True), case(2)], "admin"),
                         (True, [case(1, "a", "b", True), case(2)]))


if __name__ == "__main__":
    unittest.main()
