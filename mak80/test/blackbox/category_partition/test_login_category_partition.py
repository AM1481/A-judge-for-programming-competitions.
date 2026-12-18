# Black-box testing, technique: category partition
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.test.helper import AppTestCase, unique, make_email, PASSWORD


class RegisterCategoryTests(AppTestCase):
    def test_valid_registration(self):
        name = unique()
        resp = self.register(name)
        self.assertIn(b"Account created", resp.data)
        self.assertEqual(self.user_count(name), 1)

    def test_password_too_short(self):
        name = unique()
        resp = self.register(name, password="short")
        self.assertIn(b"at least 8 characters", resp.data)
        self.assertEqual(self.user_count(name), 0)

    def test_username_already_taken(self):
        name = unique()
        self.register(name)
        resp = self.register(name, email=make_email(unique()))
        self.assertIn(b"username is already taken", resp.data)

    def test_email_already_registered(self):
        name = unique()
        self.register(name)
        other = unique()
        resp = self.register(other, email=make_email(name))
        self.assertIn(b"email is already registered", resp.data)
        self.assertEqual(self.user_count(other), 0)


class LoginCategoryTests(AppTestCase):
    def test_login_with_correct_password(self):
        name = unique()
        self.register(name)
        resp = self.login(name)
        self.assertIn(b"Welcome", resp.data)

    def test_login_with_wrong_password(self):
        name = unique()
        self.register(name)
        resp = self.login(name, password="wrongpass99")
        self.assertIn(b"Wrong username or password", resp.data)

    def test_login_unknown_user(self):
        resp = self.login(unique())
        self.assertIn(b"Wrong username or password", resp.data)


class HomeCategoryTests(AppTestCase):
    def test_home_requires_login(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login", resp.headers["Location"])

    def test_home_when_logged_in(self):
        name = unique()
        self.register(name)
        self.login(name)
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(name.encode(), resp.data)


if __name__ == "__main__":
    unittest.main()
