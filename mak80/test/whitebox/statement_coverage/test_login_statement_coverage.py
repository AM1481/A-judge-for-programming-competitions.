# White-box testing, technique: statement coverage
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from app import app, db, User, load_user
from mak80.test.helper import AppTestCase, unique, make_email


class StatementCoverageTests(AppTestCase):
    def test_user_password_methods(self):
        user = User(username="t_stmt", email="t_stmt@example.com")
        user.set_password("goodpass1")
        self.assertNotEqual(user.password_hash, "goodpass1")
        self.assertTrue(user.check_password("goodpass1"))
        self.assertFalse(user.check_password("other"))

    def test_get_register_and_login_pages(self):
        self.assertEqual(self.client.get("/register").status_code, 200)
        self.assertEqual(self.client.get("/login").status_code, 200)

    def test_register_every_path(self):
        name = unique()
        self.register(name, password="short")
        self.register(name)
        self.register(name, email=make_email(unique()))
        self.register(unique(), email=make_email(name))

    def test_login_logout_home_and_load_user(self):
        name = unique()
        self.register(name)
        self.login(name, password="wrongpass99")
        self.login(name)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.client.get("/logout")

    def test_load_user_directly(self):
        name = unique()
        self.register(name)
        with app.app_context():
            user = User.query.filter_by(username=name).first()
            self.assertEqual(load_user(str(user.id)).username, name)


if __name__ == "__main__":
    unittest.main()
