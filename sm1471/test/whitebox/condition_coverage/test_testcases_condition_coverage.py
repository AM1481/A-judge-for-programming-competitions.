# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


class TestValidCasesConditions(unittest.TestCase):
    def check(self, cases, expected_ok):
        self.assertEqual(get_test_cases(cases, "admin")[0], expected_ok)

    def test_c1_cases_is_a_list_true(self):
        self.check([], True)

    def test_c1_cases_is_a_list_false(self):
        self.check("x", False)

    def test_c2_element_is_a_dict_true(self):
        self.check([case(1)], True)

    def test_c2_element_is_a_dict_false(self):
        self.check([1], False)

    def test_c3_all_keys_present_true(self):
        self.check([case(1)], True)

    def test_c3_missing_id_key(self):
        self.check([{"input": "a", "expected": "b", "hidden": False}], False)

    def test_c3_missing_input_key(self):
        self.check([{"id": 1, "expected": "b", "hidden": False}], False)

    def test_c3_missing_expected_key(self):
        self.check([{"id": 1, "input": "a", "hidden": False}], False)

    def test_c3_missing_hidden_key(self):
        self.check([{"id": 1, "input": "a", "expected": "b"}], False)

    def test_c4_id_is_int_true(self):
        self.check([case(1)], True)

    def test_c4_id_is_int_false(self):
        self.check([case("1")], False)

    def test_c5_id_is_bool_false_means_ok(self):
        self.check([case(2)], True)

    def test_c5_id_is_bool_true(self):
        self.check([case(True)], False)

    def test_c6_id_positive_true(self):
        self.check([case(3)], True)

    def test_c6_id_not_positive(self):
        self.check([case(0)], False)

    def test_c7_id_new_true(self):
        self.check([case(1), case(2)], True)

    def test_c7_id_repeated(self):
        self.check([case(1), case(1)], False)

    def test_c8_input_is_str_true(self):
        self.check([case(1, "a")], True)

    def test_c8_input_is_str_false(self):
        self.check([case(1, None)], False)

    def test_c9_expected_is_str_true(self):
        self.check([case(1, "a", "b")], True)

    def test_c9_expected_is_str_false(self):
        self.check([case(1, "a", None)], False)

    def test_c10_hidden_is_bool_true(self):
        self.check([case(1, "a", "b", True)], True)

    def test_c10_hidden_is_bool_false(self):
        self.check([case(1, "a", "b", 0)], False)


class TestAddConditions(unittest.TestCase):
    def test_input_is_str_true(self):
        self.assertTrue(add_test_case([], "a", "b")[0])

    def test_input_is_str_false(self):
        self.assertEqual(add_test_case([], 1, "b"), (False, "Invalid input"))

    def test_expected_is_str_true(self):
        self.assertTrue(add_test_case([], "a", "b")[0])

    def test_expected_is_str_false(self):
        self.assertEqual(add_test_case([], "a", 1), (False, "Invalid expected output"))

    def test_expected_blank_true(self):
        self.assertEqual(add_test_case([], "a", " \n"), (False, "Invalid expected output"))

    def test_expected_blank_false(self):
        self.assertTrue(add_test_case([], "a", " b ")[0])

    def test_hidden_is_bool_true(self):
        self.assertTrue(add_test_case([], "a", "b", False)[0])

    def test_hidden_is_bool_false(self):
        self.assertEqual(add_test_case([], "a", "b", "x"), (False, "Invalid hidden flag"))


class TestRemoveConditions(unittest.TestCase):
    def test_id_is_int_true(self):
        self.assertTrue(remove_test_case([case(1)], 1)[0])

    def test_id_is_int_false(self):
        self.assertEqual(remove_test_case([case(1)], "1"), (False, "Invalid id"))

    def test_id_is_bool_false_means_ok(self):
        self.assertTrue(remove_test_case([case(2)], 2)[0])

    def test_id_is_bool_true(self):
        self.assertEqual(remove_test_case([case(1)], True), (False, "Invalid id"))

    def test_id_not_positive_false_means_ok(self):
        self.assertTrue(remove_test_case([case(1)], 1)[0])

    def test_id_not_positive_true(self):
        self.assertEqual(remove_test_case([case(1)], -4), (False, "Invalid id"))

    def test_length_equal_true(self):
        self.assertEqual(remove_test_case([case(1)], 5), (False, "Test case not found"))

    def test_length_equal_false(self):
        self.assertTrue(remove_test_case([case(1)], 1)[0])


class TestInvalidCasesInOtherFunctions(unittest.TestCase):
    def test_remove_with_invalid_cases(self):
        self.assertEqual(remove_test_case([case(0)], 1), (False, "Invalid cases"))

    def test_get_with_invalid_cases(self):
        self.assertEqual(get_test_cases([case(1), 5], "participant"), (False, "Invalid cases"))


class TestGetConditions(unittest.TestCase):
    def test_role_in_roles_true_admin(self):
        self.assertTrue(get_test_cases([], "admin")[0])

    def test_role_in_roles_true_participant(self):
        self.assertTrue(get_test_cases([], "participant")[0])

    def test_role_in_roles_false(self):
        self.assertEqual(get_test_cases([], "guest"), (False, "Invalid role"))

    def test_role_is_admin_true(self):
        self.assertEqual(len(get_test_cases([case(1, "a", "b", True)], "admin")[1]), 1)

    def test_role_is_admin_false(self):
        self.assertEqual(len(get_test_cases([case(1, "a", "b", True)], "participant")[1]), 0)

    def test_case_hidden_true(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True)], "participant"), (True, []))

    def test_case_hidden_false(self):
        self.assertEqual(get_test_cases([case(1)], "participant"), (True, [case(1)]))


if __name__ == "__main__":
    unittest.main()
