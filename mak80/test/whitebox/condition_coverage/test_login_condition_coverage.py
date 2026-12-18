# White-box testing, technique: condition coverage
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.test.helper import AppTestCase, unique, make_email


class LoginConditionTests(AppTestCase):
    def test_c1_false_user_missing(self):
        resp = self.login(unique())
        self.assertIn(b"Wrong username or password", resp.data)

    def test_c1_true_c2_false_wrong_password(self):
        name = unique()
        self.register(name)
        resp = self.login(name, password="wrongpass99")
        self.assertIn(b"Wrong username or password", resp.data)

    def test_c1_true_c2_true_correct_password(self):
        name = unique()
        self.register(name)
        resp = self.login(name)
        self.assertIn(b"Welcome", resp.data)


class RegisterConditionTests(AppTestCase):
    def test_short_password_true_and_false(self):
        short = self.register(unique(), password="abc")
        self.assertIn(b"at least 8 characters", short.data)
        ok = self.register(unique(), password="abcdefgh")
        self.assertIn(b"Account created", ok.data)

    def test_username_taken_true_and_false(self):
        name = unique()
        self.register(name)
        taken = self.register(name, email=make_email(unique()))
        self.assertIn(b"username is already taken", taken.data)
        free = self.register(unique())
        self.assertIn(b"Account created", free.data)

    def test_email_taken_true_and_false(self):
        name = unique()
        self.register(name)
        taken = self.register(unique(), email=make_email(name))
        self.assertIn(b"email is already registered", taken.data)
        free = self.register(unique())
        self.assertIn(b"Account created", free.data)


if __name__ == "__main__":
    unittest.main()
