# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


class TestListSizeBoundaries(unittest.TestCase):
    def test_add_to_0_cases(self):
        self.assertEqual(add_test_case([], "a", "b")[1][0]["id"], 1)

    def test_add_to_1_case(self):
        self.assertEqual(len(add_test_case([case(1)], "a", "b")[1]), 2)

    def test_add_to_2_cases(self):
        self.assertEqual(len(add_test_case([case(1), case(2)], "a", "b")[1]), 3)

    def test_remove_from_0_cases(self):
        self.assertEqual(remove_test_case([], 1), (False, "Test case not found"))

    def test_remove_from_1_case(self):
        self.assertEqual(remove_test_case([case(1)], 1), (True, []))

    def test_remove_from_2_cases(self):
        self.assertEqual(len(remove_test_case([case(1), case(2)], 1)[1]), 1)

    def test_get_from_0_cases(self):
        self.assertEqual(get_test_cases([], "participant"), (True, []))

    def test_get_from_1_hidden_case(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True)], "participant"), (True, []))

    def test_get_from_1_sample_case(self):
        self.assertEqual(len(get_test_cases([case(1)], "participant")[1]), 1)


class TestInvalidCasesBoundaries(unittest.TestCase):
    def test_empty_tuple_is_not_a_list(self):
        self.assertEqual(get_test_cases((), "admin"), (False, "Invalid cases"))

    def test_none_is_not_a_list(self):
        self.assertEqual(remove_test_case(None, 1), (False, "Invalid cases"))

    def test_add_to_none(self):
        self.assertEqual(add_test_case(None, "a", "b"), (False, "Invalid cases"))

    def test_element_is_empty_dict(self):
        self.assertEqual(get_test_cases([{}], "admin"), (False, "Invalid cases"))

    def test_element_has_3_of_4_keys(self):
        self.assertEqual(get_test_cases([{"id": 1, "input": "a", "expected": "b"}], "admin"), (False, "Invalid cases"))

    def test_element_has_all_4_keys(self):
        self.assertTrue(get_test_cases([case(1)], "admin")[0])

    def test_element_is_not_a_dict(self):
        self.assertEqual(get_test_cases([0], "admin"), (False, "Invalid cases"))

    def test_input_field_wrong_type(self):
        self.assertEqual(get_test_cases([case(1, 0)], "admin"), (False, "Invalid cases"))

    def test_expected_field_wrong_type(self):
        self.assertEqual(get_test_cases([case(1, "a", 0)], "admin"), (False, "Invalid cases"))

    def test_hidden_field_wrong_type(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", 0)], "admin"), (False, "Invalid cases"))

    def test_add_input_none(self):
        self.assertEqual(add_test_case([], None, "b"), (False, "Invalid input"))


class TestIdBoundaries(unittest.TestCase):
    def test_id_minus_1_in_list_is_invalid(self):
        self.assertEqual(add_test_case([case(-1)], "a", "b"), (False, "Invalid cases"))

    def test_id_0_in_list_is_invalid(self):
        self.assertEqual(add_test_case([case(0)], "a", "b"), (False, "Invalid cases"))

    def test_id_1_in_list_is_valid(self):
        self.assertTrue(add_test_case([case(1)], "a", "b")[0])

    def test_id_2_in_list_gives_next_3(self):
        self.assertEqual(add_test_case([case(2)], "a", "b")[1][-1]["id"], 3)

    def test_large_id_gives_next(self):
        self.assertEqual(add_test_case([case(10 ** 9)], "a", "b")[1][-1]["id"], 10 ** 9 + 1)

    def test_remove_id_minus_1(self):
        self.assertEqual(remove_test_case([case(1)], -1), (False, "Invalid id"))

    def test_remove_id_0(self):
        self.assertEqual(remove_test_case([case(1)], 0), (False, "Invalid id"))

    def test_remove_id_1(self):
        self.assertEqual(remove_test_case([case(1)], 1), (True, []))

    def test_remove_id_just_above_max(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 3), (False, "Test case not found"))

    def test_remove_id_equal_to_max(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 2), (True, [case(1)]))

    def test_remove_id_just_below_max(self):
        self.assertEqual(remove_test_case([case(1), case(3)], 2), (False, "Test case not found"))

    def test_remove_large_id(self):
        self.assertEqual(remove_test_case([case(10 ** 9)], 10 ** 9), (True, []))

    def test_duplicate_ids_adjacent(self):
        self.assertEqual(remove_test_case([case(1), case(1)], 1), (False, "Invalid cases"))

    def test_two_different_ids_valid(self):
        self.assertTrue(remove_test_case([case(1), case(2)], 1)[0])


class TestStringBoundaries(unittest.TestCase):
    def test_input_length_0(self):
        self.assertTrue(add_test_case([], "", "x")[0])

    def test_input_length_1(self):
        self.assertTrue(add_test_case([], "a", "x")[0])

    def test_input_whitespace_only_is_allowed(self):
        self.assertTrue(add_test_case([], "  ", "x")[0])

    def test_expected_length_0(self):
        self.assertEqual(add_test_case([], "a", ""), (False, "Invalid expected output"))

    def test_expected_length_1(self):
        self.assertTrue(add_test_case([], "a", "x")[0])

    def test_expected_one_space(self):
        self.assertEqual(add_test_case([], "a", " "), (False, "Invalid expected output"))

    def test_expected_space_then_char(self):
        self.assertTrue(add_test_case([], "a", " x")[0])

    def test_very_long_text(self):
        self.assertTrue(add_test_case([], "a" * 100000, "b" * 100000)[0])

    def test_hidden_true(self):
        self.assertTrue(add_test_case([], "a", "b", True)[1][0]["hidden"])

    def test_hidden_false(self):
        self.assertFalse(add_test_case([], "a", "b", False)[1][0]["hidden"])

    def test_hidden_integer_1_rejected(self):
        self.assertEqual(add_test_case([], "a", "b", 1), (False, "Invalid hidden flag"))

    def test_hidden_integer_0_rejected(self):
        self.assertEqual(add_test_case([], "a", "b", 0), (False, "Invalid hidden flag"))


class TestRoleBoundaries(unittest.TestCase):
    def test_admin_exact(self):
        self.assertTrue(get_test_cases([], "admin")[0])

    def test_participant_exact(self):
        self.assertTrue(get_test_cases([], "participant")[0])

    def test_empty_role(self):
        self.assertEqual(get_test_cases([], ""), (False, "Invalid role"))

    def test_role_with_trailing_space(self):
        self.assertEqual(get_test_cases([], "admin "), (False, "Invalid role"))

    def test_role_wrong_case(self):
        self.assertEqual(get_test_cases([], "Admin"), (False, "Invalid role"))

    def test_role_none(self):
        self.assertEqual(get_test_cases([], None), (False, "Invalid role"))

    def test_one_hidden_one_sample(self):
        cases = [case(1), case(2, "a", "b", True)]
        self.assertEqual(len(get_test_cases(cases, "admin")[1]), 2)
        self.assertEqual(len(get_test_cases(cases, "participant")[1]), 1)


if __name__ == "__main__":
    unittest.main()
