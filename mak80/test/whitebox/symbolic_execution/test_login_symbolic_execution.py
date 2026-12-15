# White-box testing, technique: symbolic execution and concolic testing
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.test.helper import AppTestCase, unique, make_email


class RegisterPathTests(AppTestCase):
    def test_path1_p_less_than_8(self):
        name = unique()
        resp = self.register(name, password="a" * 7)
        self.assertIn(b"at least 8 characters", resp.data)

    def test_path2_p_ge_8_and_U(self):
        name = unique()
        self.register(name)
        resp = self.register(name, email=make_email(unique()), password="a" * 8)
        self.assertIn(b"username is already taken", resp.data)

    def test_path3_p_ge_8_and_not_U_and_E(self):
        name = unique()
        self.register(name)
        resp = self.register(unique(), email=make_email(name), password="a" * 8)
        self.assertIn(b"email is already registered", resp.data)

    def test_path4_p_ge_8_and_not_U_and_not_E(self):
        name = unique()
        resp = self.register(name, password="a" * 8)
        self.assertIn(b"Account created", resp.data)
        self.assertEqual(self.user_count(name), 1)


if __name__ == "__main__":
    unittest.main()
