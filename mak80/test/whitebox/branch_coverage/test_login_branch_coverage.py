# White-box testing, technique: branch coverage
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.test.helper import AppTestCase, unique, make_email


class RegisterBranchTests(AppTestCase):
    def test_b1_false_get_shows_form(self):
        resp = self.client.get("/register")
        self.assertIn(b"Create account", resp.data)

    def test_b2_true_short_password(self):
        resp = self.register(unique(), password="1234567")
        self.assertIn(b"at least 8 characters", resp.data)

    def test_b3_true_username_taken(self):
        name = unique()
        self.register(name)
        resp = self.register(name, email=make_email(unique()))
        self.assertIn(b"username is already taken", resp.data)

    def test_b4_true_email_taken(self):
        name = unique()
        self.register(name)
        resp = self.register(unique(), email=make_email(name))
        self.assertIn(b"email is already registered", resp.data)

    def test_all_false_creates_account(self):
        name = unique()
        resp = self.register(name)
        self.assertIn(b"Account created", resp.data)

    def test_email_is_lower_cased_before_check(self):
        name = unique()
        self.register(name, email=make_email(name).upper())
        resp = self.register(unique(), email=make_email(name))
        self.assertIn(b"email is already registered", resp.data)


class LoginBranchTests(AppTestCase):
    def test_b5_false_get_shows_form(self):
        resp = self.client.get("/login")
        self.assertIn(b"Log in", resp.data)

    def test_b6_true_correct_credentials(self):
        name = unique()
        self.register(name)
        resp = self.login(name)
        self.assertIn(b"Welcome", resp.data)

    def test_b6_false_wrong_password(self):
        name = unique()
        self.register(name)
        resp = self.login(name, password="nottherightone")
        self.assertIn(b"Wrong username or password", resp.data)

    def test_b6_false_unknown_user(self):
        resp = self.login(unique())
        self.assertIn(b"Wrong username or password", resp.data)


if __name__ == "__main__":
    unittest.main()
