# Black-box testing, technique: boundary value analysis
# Tool: unittest (coverage.py for coverage). Functions under test: register, login, logout, home, User in app.py
# Each test states its input and expected result; run to see the actual result.

import unittest

from mak80.test.helper import AppTestCase, unique


class PasswordLengthBoundaryTests(AppTestCase):
    def _try(self, length):
        name = unique()
        resp = self.register(name, password="a" * length, follow=True)
        return name, resp

    def test_length_0_rejected(self):
        name, resp = self._try(0)
        self.assertEqual(self.user_count(name), 0)

    def test_length_1_rejected(self):
        name, resp = self._try(1)
        self.assertIn(b"at least 8 characters", resp.data)
        self.assertEqual(self.user_count(name), 0)

    def test_length_7_rejected(self):
        name, resp = self._try(7)
        self.assertIn(b"at least 8 characters", resp.data)
        self.assertEqual(self.user_count(name), 0)

    def test_length_8_accepted(self):
        name, resp = self._try(8)
        self.assertIn(b"Account created", resp.data)
        self.assertEqual(self.user_count(name), 1)

    def test_length_9_accepted(self):
        name, resp = self._try(9)
        self.assertIn(b"Account created", resp.data)
        self.assertEqual(self.user_count(name), 1)


if __name__ == "__main__":
    unittest.main()
