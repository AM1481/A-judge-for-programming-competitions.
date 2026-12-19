# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Function under test: add_test_case, remove_test_case and get_test_cases in testcases.py
# Each test states its input and expected result; run to see the actual result.

import unittest
from sm1471.testcases import add_test_case, remove_test_case, get_test_cases


def case(i, inp="1", exp="1", hidden=False):
    return {"id": i, "input": inp, "expected": exp, "hidden": hidden}


class TestEveryStatement(unittest.TestCase):
    def test_cases_not_a_list(self):
        self.assertEqual(add_test_case("x", "1", "2"), (False, "Invalid cases"))

    def test_element_not_a_dict(self):
        self.assertEqual(add_test_case([5], "1", "2"), (False, "Invalid cases"))

    def test_element_missing_key(self):
        self.assertEqual(add_test_case([{"id": 1}], "1", "2"), (False, "Invalid cases"))

    def test_element_bad_id(self):
        self.assertEqual(add_test_case([case(0)], "1", "2"), (False, "Invalid cases"))

    def test_element_bad_field_type(self):
        self.assertEqual(add_test_case([case(1, 5)], "1", "2"), (False, "Invalid cases"))

    def test_valid_cases_loop_completes(self):
        self.assertTrue(add_test_case([case(1), case(2)], "1", "2")[0])

    def test_add_invalid_input(self):
        self.assertEqual(add_test_case([], 5, "2"), (False, "Invalid input"))

    def test_add_invalid_expected(self):
        self.assertEqual(add_test_case([], "1", " "), (False, "Invalid expected output"))

    def test_add_invalid_hidden(self):
        self.assertEqual(add_test_case([], "1", "2", "yes"), (False, "Invalid hidden flag"))

    def test_add_success(self):
        self.assertEqual(add_test_case([case(1)], "a", "b", True), (True, [case(1), case(2, "a", "b", True)]))

    def test_remove_invalid_cases(self):
        self.assertEqual(remove_test_case(None, 1), (False, "Invalid cases"))

    def test_remove_invalid_id(self):
        self.assertEqual(remove_test_case([case(1)], "1"), (False, "Invalid id"))

    def test_remove_not_found(self):
        self.assertEqual(remove_test_case([case(1)], 2), (False, "Test case not found"))

    def test_remove_success(self):
        self.assertEqual(remove_test_case([case(1), case(2)], 1), (True, [case(2)]))

    def test_get_invalid_cases(self):
        self.assertEqual(get_test_cases(None, "admin"), (False, "Invalid cases"))

    def test_get_invalid_role(self):
        self.assertEqual(get_test_cases([], "judge"), (False, "Invalid role"))

    def test_get_admin(self):
        self.assertEqual(get_test_cases([case(1, "a", "b", True)], "admin"), (True, [case(1, "a", "b", True)]))

    def test_get_participant(self):
        self.assertEqual(get_test_cases([case(1), case(2, "a", "b", True)], "participant"), (True, [case(1)]))


if __name__ == "__main__":
    unittest.main()
